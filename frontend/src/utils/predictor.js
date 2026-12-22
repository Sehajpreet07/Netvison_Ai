import * as ort from 'onnxruntime-web/wasm';
import wasmUrl from 'onnxruntime-web/ort-wasm-simd-threaded.wasm?url';

ort.env.wasm.wasmPaths = { wasm: wasmUrl };
ort.env.wasm.numThreads = 1; // GitHub Pages can't send the headers threads need

const MODEL_DIR = `${import.meta.env.BASE_URL}model/`;
const GRID = 9;
const SIZE = 224;
const CHANNEL_LENGTH = 27;

let loading = null;

const getJson = async (name) => {
  const res = await fetch(MODEL_DIR + name);
  if (!res.ok) throw new Error(`Could not load ${name}`);
  return res.json();
};

export function loadPredictor() {
  if (!loading) {
    loading = Promise.all([
      getJson('scaler.json'),
      getJson('samples.json'),
      ort.InferenceSession.create(`${MODEL_DIR}model.onnx`),
    ])
      .then(([scaler, samples, session]) => ({ scaler, samples, session }))
      .catch((err) => {
        loading = null;
        throw err;
      });
  }
  return loading;
}

// Same rules as numpy.interp, which the Python scaler uses.
function interp(x, xs, ys) {
  const last = xs.length - 1;
  if (x >= xs[last]) return ys[last];
  if (x < xs[0]) return ys[0];
  let lo = 0;
  let hi = last;
  while (hi - lo > 1) {
    const mid = (lo + hi) >> 1;
    if (xs[mid] <= x) lo = mid;
    else hi = mid;
  }
  return ys[lo] + ((ys[hi] - ys[lo]) / (xs[hi] - xs[lo])) * (x - xs[lo]);
}

const flip = (values) => values.map((v) => -v).reverse();

function scaleFeature(x, i, scaler) {
  const q = scaler.quantiles[i];
  const refs = scaler.references;
  let u;
  if (x - 1e-7 < q[0]) u = 0;
  else if (x + 1e-7 > q[q.length - 1]) u = 1;
  else u = 0.5 * (interp(x, q, refs) - interp(-x, flip(q), flip(refs)));
  const scaled = u * scaler.scale[i] + scaler.min[i];
  return Math.floor(Math.min(255, Math.max(0, scaled)));
}

// Bicubic weights with a = -0.75, as in OpenCV's INTER_CUBIC.
const cubicTable = Array.from({ length: SIZE }, (_, d) => {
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

// 69 scaled features -> 9x9 RGB grid -> 224x224 image
function flowToImage(scaled) {
  const image = new Float32Array(SIZE * SIZE * 3);
  for (let c = 0; c < 3; c++) {
    const grid = new Float32Array(GRID * GRID);
    for (let i = 0; i < CHANNEL_LENGTH; i++) grid[i] = scaled[c * CHANNEL_LENGTH + i] || 0;

    const rows = new Float32Array(GRID * SIZE);
    for (let y = 0; y < GRID; y++) {
      for (let x = 0; x < SIZE; x++) {
        const { index, weight } = cubicTable[x];
        let sum = 0;
        for (let k = 0; k < 4; k++) sum += grid[y * GRID + index[k]] * weight[k];
        rows[y * SIZE + x] = sum;
      }
    }
    for (let y = 0; y < SIZE; y++) {
      const { index, weight } = cubicTable[y];
      for (let x = 0; x < SIZE; x++) {
        let sum = 0;
        for (let k = 0; k < 4; k++) sum += rows[index[k] * SIZE + x] * weight[k];
        image[(y * SIZE + x) * 3 + c] = Math.min(255, Math.max(0, Math.round(sum))) / 255;
      }
    }
  }
  return image;
}

export async function predictFlow(flow) {
  const { scaler, session } = await loadPredictor();
  const scaled = scaler.features.map((name, i) => scaleFeature(Number(flow[name]) || 0, i, scaler));
  const input = new ort.Tensor('float32', flowToImage(scaled), [1, SIZE, SIZE, 3]);
  const output = await session.run({ [session.inputNames[0]]: input });
  const probabilities = Array.from(output[session.outputNames[0]].data);
  const best = probabilities.indexOf(Math.max(...probabilities));
  return { label: scaler.classes[best], confidence: probabilities[best] };
}

export async function randomSample(label) {
  const { samples } = await loadPredictor();
  const matches = samples.filter((s) => s.Label === label);
  return matches[Math.floor(Math.random() * matches.length)];
}

export const MAX_ROWS = 100;

export async function predictCsv(file, onProgress) {
  const { scaler } = await loadPredictor();
  // Read only the start of the file; the full CICIDS2017 files are several hundred MB.
  const text = await file.slice(0, 2 * 1024 * 1024).text();
  const lines = text.split(/\r?\n/).filter((line) => line.trim());
  const header = lines[0].split(',').map((h) => h.trim());
  if (!scaler.features.some((name) => header.includes(name))) {
    throw new Error('This file has no CICIDS2017 feature columns.');
  }
  const rows = lines.slice(1, MAX_ROWS + 1);
  if (!rows.length) throw new Error('This file has no data rows.');

  const counts = {};
  for (let i = 0; i < rows.length; i++) {
    const cells = rows[i].split(',');
    const flow = Object.fromEntries(header.map((name, j) => [name, cells[j]]));
    const { label } = await predictFlow(flow);
    counts[label] = (counts[label] || 0) + 1;
    onProgress(i + 1, rows.length);
    await new Promise((resolve) => setTimeout(resolve)); // let the page redraw
  }
  const { Benign: benign = 0, ...threats } = counts;
  return {
    filename: file.name,
    total_flows: rows.length,
    benign_flows: benign,
    malicious_flows: rows.length - benign,
    threat_distribution: threats,
  };
}
