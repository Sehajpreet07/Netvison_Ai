// Stand-in for the FastAPI backend on GitHub Pages. Predictions come from the
// same trained DenseNet121, exported to ONNX and run here in the browser.
import * as ort from 'onnxruntime-web/wasm';
import wasmUrl from 'onnxruntime-web/ort-wasm-simd-threaded.wasm?url';
import { BASE, setModelProgress } from './api';

ort.env.wasm.numThreads = 1; // GitHub Pages can't send the headers threads need

const GRID = 9;
const SIZE = 224;
const PER_CHANNEL = 27;
const MAX_BATCH = 200;

const rand = (min, max) => min + Math.random() * (max - min);
const randInt = (min, max) => Math.floor(rand(min, max + 1));
const pick = (list) => list[randInt(0, list.length - 1)];
const pause = () => new Promise((resolve) => setTimeout(resolve));

const cache = {};
function file(path) {
  cache[path] ??= fetch(BASE + path)
    .then((r) => {
      if (!r.ok) throw new Error(`Could not load ${path}`);
      return r.json();
    })
    .catch((err) => {
      delete cache[path];
      throw err;
    });
  return cache[path];
}

/* ---------- model ---------- */

const MODEL_URL = `${BASE}/model/model.onnx`;

let downloading = null;
let loading = null;
let engine = null;

const WASM_BYTES = 14.9e6; // about, for the progress figure only

// Files are kept in the browser, so each is downloaded only once
async function download(url, size, onProgress) {
  const store = await caches.open('netvision').catch(() => null);
  const saved = await store?.match(url);
  if (saved) {
    const bytes = await saved.arrayBuffer();
    if (!size || bytes.byteLength === size) return bytes;
  }
  const response = await fetch(url);
  if (!response.ok) throw new Error(`Could not load ${url}`);
  const parts = [];
  let received = 0;
  const reader = response.body.getReader();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    parts.push(value);
    received += value.length;
    onProgress(received);
  }
  const blob = new Blob(parts);
  if (size && blob.size !== size) throw new Error('The model download was cut off');
  await store?.put(url, new Response(blob, { headers: { 'Content-Type': 'application/octet-stream' } })).catch(() => {});
  return blob.arrayBuffer();
}

async function fetchModel() {
  const { model_bytes: size } = await file('/model/scaler.json');
  const received = { model: 0, wasm: 0 };
  const track = (key) => (bytes) => {
    received[key] = bytes;
    setModelProgress(Math.min(99, Math.floor(((received.model + received.wasm) / (size + WASM_BYTES)) * 100)));
  };
  const [model, wasm] = await Promise.all([
    download(MODEL_URL, size, track('model')),
    download(wasmUrl, null, track('wasm')),
  ]);
  ort.env.wasm.wasmBinary = wasm;
  return new Uint8Array(model);
}

function downloadModel() {
  downloading ??= fetchModel().catch((err) => {
    downloading = null;
    throw err;
  });
  return downloading;
}

const warn = (err) => console.error('Model error:', err);

function loadEngine() {
  loading ??= Promise.all([file('/model/scaler.json'), downloadModel().then((bytes) => ort.InferenceSession.create(bytes))])
    .then(([scaler, session]) => {
      setModelProgress(100);
      engine = { ...scaler, session };
      return engine;
    })
    .catch((err) => {
      loading = null;
      throw err;
    });
  return loading;
}

// Bicubic weights with a = -0.75, as in OpenCV's INTER_CUBIC
const CUBIC = Array.from({ length: SIZE }, (_, d) => {
  const pos = ((d + 0.5) * GRID) / SIZE - 0.5;
  const base = Math.floor(pos);
  const t = pos - base;
  const a = -0.75;
  const w0 = ((a * (t + 1) - 5 * a) * (t + 1) + 8 * a) * (t + 1) - 4 * a;
  const w1 = ((a + 2) * t - (a + 3)) * t * t + 1;
  const w2 = ((a + 2) * (1 - t) - (a + 3)) * (1 - t) * (1 - t) + 1;
  return {
    index: [-1, 0, 1, 2].map((o) => Math.min(GRID - 1, Math.max(0, base + o))),
    weight: [w0, w1, w2, 1 - w0 - w1 - w2],
  };
});

// Same layout as flow_to_image in src/image_converter.py
function flowToImage(scaled) {
  const image = new Uint8ClampedArray(SIZE * SIZE * 3);
  const rows = new Float32Array(GRID * SIZE);
  for (let c = 0; c < 3; c++) {
    const grid = new Float32Array(GRID * GRID);
    for (let i = 0; i < PER_CHANNEL; i++) grid[i] = scaled[c * PER_CHANNEL + i] || 0;
    for (let y = 0; y < GRID; y++) {
      for (let x = 0; x < SIZE; x++) {
        const { index, weight } = CUBIC[x];
        let sum = 0;
        for (let k = 0; k < 4; k++) sum += grid[y * GRID + index[k]] * weight[k];
        rows[y * SIZE + x] = sum;
      }
    }
    for (let y = 0; y < SIZE; y++) {
      const { index, weight } = CUBIC[y];
      for (let x = 0; x < SIZE; x++) {
        let sum = 0;
        for (let k = 0; k < 4; k++) sum += rows[index[k] * SIZE + x] * weight[k];
        image[(y * SIZE + x) * 3 + c] = sum;
      }
    }
  }
  return image;
}

function toPng(image) {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIZE;
  const ctx = canvas.getContext('2d');
  const out = ctx.createImageData(SIZE, SIZE);
  for (let i = 0; i < SIZE * SIZE; i++) {
    for (let c = 0; c < 3; c++) out.data[i * 4 + c] = image[i * 3 + c];
    out.data[i * 4 + 3] = 255;
  }
  ctx.putImageData(out, 0, 0);
  return canvas.toDataURL();
}

const rawGrid = (scaled) =>
  Array.from({ length: GRID }, (_, y) =>
    Array.from({ length: GRID }, (_, x) => {
      const i = y * GRID + x;
      return [0, 1, 2].map((c) => (i < PER_CHANNEL ? scaled[c * PER_CHANNEL + i] || 0 : 0));
    }));

const number = (value) => {
  const n = Number(value);
  return Number.isFinite(n) ? n : 0;
};

let queue = Promise.resolve();

async function runModel(features, withImages) {
  const { features: names, classes, scale, min, session } = await loadEngine();
  const scaled = names.map((n, i) => Math.floor(Math.min(255, Math.max(0, number(features[n]) * scale[i] + min[i]))));
  const image = flowToImage(scaled);
  const input = new ort.Tensor('float32', Float32Array.from(image, (v) => v / 255), [1, SIZE, SIZE, 3]);
  const output = await session.run({ [session.inputNames[0]]: input });
  const probs = Array.from(output[session.outputNames[0]].data);
  const best = probs.indexOf(Math.max(...probs));
  return {
    predicted_class: classes[best],
    confidence: probs[best],
    probabilities: Object.fromEntries(classes.map((c, i) => [c, probs[i]])),
    ...(withImages && { image: toPng(image), grid: rawGrid(scaled), scaled }),
  };
}

// The session handles one flow at a time
function predict(features, withImages = false) {
  const job = queue.then(() => runModel(features, withImages));
  queue = job.catch(() => {});
  return job;
}

/* ---------- simulated traffic, as in backend/mock_data.py ---------- */

const COUNTRIES = [
  ['China', '🇨🇳', [104.1954, 35.8617]],
  ['Russia', '🇷🇺', [105.3188, 61.524]],
  ['United States', '🇺🇸', [-95.7129, 37.0902]],
  ['Brazil', '🇧🇷', [-51.9253, -14.235]],
  ['Germany', '🇩🇪', [10.4515, 51.1657]],
  ['India', '🇮🇳', [78.9629, 20.5937]],
  ['North Korea', '🇰🇵', [127.5101, 40.3399]],
  ['Iran', '🇮🇷', [53.688, 32.4279]],
  ['South Korea', '🇰🇷', [127.7669, 35.9078]],
];
const SHARES = { Benign: 80, DoS: 8, PortScan: 5, DDoS: 4, 'Brute Force': 1, 'Web Attack': 1, Botnet: 0.5, Infiltration: 0.5 };
const SEVERITY = {
  Benign: 'Allowed', DoS: 'Critical', DDoS: 'Critical', Infiltration: 'Critical',
  'Brute Force': 'High', 'Web Attack': 'High', Botnet: 'Medium', PortScan: 'Medium',
};
const clock = (ms) => new Date(ms).toLocaleTimeString('en-GB');
let nextId = 1;

function trafficLive() {
  const now = Date.now();
  return Array.from({ length: 20 }, (_, i) => {
    const t = now - (20 - i) * 2000;
    const spike = Math.random() < 0.05 ? rand(300, 800) : 0;
    const packets = Math.max(0, Math.round(500 + Math.sin(t / 10000) * 200 + rand(-50, 50) + spike));
    return { time: clock(t), packets, bytes_kb: +((packets * rand(64, 1500)) / 1024).toFixed(2) };
  });
}

const attackDistribution = () =>
  Object.entries(SHARES)
    .map(([name, value]) => ({ name, value: Math.max(0.1, +(value * rand(0.9, 1.1)).toFixed(1)) }))
    .sort((a, b) => b.value - a.value);

async function stats() {
  const ev = await file('/api/analytics/evaluation.json');
  return {
    total_flows: randInt(2800000, 2900000),
    threats_blocked: randInt(450000, 500000),
    active_connections: randInt(1200, 3500),
    model_accuracy: ev.test_accuracy,
    model_accuracy_note: `Real test accuracy on ${ev.split.test.toLocaleString()} unseen flows`,
  };
}

let feedBusy = false;

// Country and IP are simulated; every row is a real test flow classified now
async function attacksLive() {
  if (!engine) {
    loadEngine().catch(warn);
    return [];
  }
  if (feedBusy) return [];
  feedBusy = true;
  try {
    const pool = await file('/api/replay-flows.json');
    const rows = [];
    for (let i = randInt(1, 2); i > 0; i--) {
      const flow = pick(pool);
      const [country, flag, coordinates] = pick(COUNTRIES);
      const { predicted_class: type, confidence } = await predict(flow.features);
      rows.push({
        id: nextId++, timestamp: clock(Date.now()), country, flag, coordinates,
        ip: [randInt(1, 223), randInt(0, 255), randInt(0, 255), randInt(0, 255)].join('.'),
        type, actual: flow.label, confidence: +(confidence * 100).toFixed(1),
        correct: type === flow.label, severity: SEVERITY[type], real: true,
      });
    }
    return rows;
  } finally {
    feedBusy = false;
  }
}

/* ---------- CSV upload ---------- */

const LABELS = { bot: 'Botnet', bruteforce: 'Brute Force', 'ftp-patator': 'Brute Force', 'ssh-patator': 'Brute Force', heartbleed: 'DoS' };

function toClass(value, classes) {
  const key = String(value ?? '').trim().toLowerCase();
  if (LABELS[key]) return LABELS[key];
  if (key.startsWith('web attack')) return 'Web Attack';
  if (key.startsWith('dos')) return 'DoS';
  return classes.find((c) => c.toLowerCase() === key) ?? null;
}

export async function upload(csv) {
  try {
    const { features, classes } = await loadEngine();
    const lines = (await csv.text()).split(/\r?\n/).filter((line) => line.trim());
    const header = (lines[0] ?? '').split(',').map((h) => h.trim());
    const missing = features.filter((n) => !header.includes(n));
    if (missing.length === features.length) {
      return { status: 'error', message: 'None of the CIC-IDS2017 feature columns were found in this CSV.' };
    }
    const flows = lines.slice(1, MAX_BATCH + 1).map((line) => {
      const cells = line.split(',');
      return Object.fromEntries(header.map((name, i) => [name, cells[i]]));
    });
    if (!flows.length) return { status: 'error', message: 'This CSV has no data rows.' };

    const rows = [];
    const counts = {};
    for (const [i, flow] of flows.entries()) {
      const { predicted_class: predicted, confidence } = await predict(flow);
      counts[predicted] = (counts[predicted] || 0) + 1;
      rows.push({ row: i + 1, predicted, confidence: +(confidence * 100).toFixed(1) });
      await pause(); // keep the page responsive
    }
    const { Benign: benign = 0, ...threats } = counts;
    const result = {
      status: 'success',
      filename: csv.name,
      total_rows: lines.length - 1,
      total_flows: flows.length,
      benign_flows: benign,
      malicious_flows: flows.length - benign,
      threat_distribution: Object.fromEntries(Object.entries(threats).sort((a, b) => b[1] - a[1])),
      missing_features: missing.length,
      rows,
    };
    if (header.includes('Label')) {
      rows.forEach((r, i) => { r.actual = toClass(flows[i].Label, classes); });
      const known = rows.filter((r) => r.actual);
      if (known.length) {
        result.labelled = known.length;
        result.accuracy = +((100 * known.filter((r) => r.actual === r.predicted).length) / known.length).toFixed(2);
      }
    }
    return result;
  } catch (err) {
    return { status: 'error', message: err.message };
  }
}

/* ---------- same paths as the backend ---------- */

export function get(path) {
  if (path === '/api/traffic-live') return trafficLive();
  if (path === '/api/attack-distribution') return attackDistribution();
  if (path === '/api/stats') return stats();
  if (path === '/api/attacks-live') return attacksLive();
  // Get the model early: download it on the home page, start it on Demo and Predict
  if (path === '/api/analytics/overview') downloadModel().catch(warn);
  if (path === '/api/demo-flows') loadEngine().catch(warn);
  return file(`${path}.json`);
}

export async function post(path, { features = {} }) {
  try {
    const result = { ...(await predict(features, true)), status: 'success' };
    if (path !== '/api/explain') return result;
    const names = engine.features;
    return { ...result, features: names, raw: names.map((n) => number(features[n])) };
  } catch (err) {
    return { status: 'error', message: `The model could not run: ${err.message}` };
  }
}
