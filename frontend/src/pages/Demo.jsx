import React, { useEffect, useMemo, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, Pause, ChevronLeft, ChevronRight, RotateCcw, Shuffle, ShieldAlert, ShieldCheck, CheckCircle2, XCircle } from 'lucide-react';
import { CLASSES, CLASS_COLOR } from '../ui/classes';
import ProbBars from '../ui/ProbBars';
import { STATIC, getJSON, postJSON, useModelProgress } from '../api';

const STEPS = [
  { title: 'A real network flow', say: 'This is one flow from the CIC-IDS2017 test set. CICFlowMeter measured 77 numbers for it: durations, packet sizes, flag counts. The model never saw this flow while training.' },
  { title: 'Scale to 0–255', say: 'Each feature is min-max scaled with the scaler fitted on the training data, so every value becomes a pixel brightness between 0 and 255.' },
  { title: 'Lay out a 9 × 9 × 3 grid', say: 'The 77 values are padded to 81 and split into three groups of 27, one for each colour channel: red, green and blue. Together they make a tiny RGB image.' },
  { title: 'Resize to 224 × 224', say: 'OpenCV enlarges the 9 × 9 image with bicubic interpolation to 224 × 224, the input size DenseNet121 expects.' },
  { title: 'DenseNet121 classifies it', say: 'DenseNet121 (ImageNet weights) turns the image into 1,024 features and our trained head outputs a probability for each of the 8 classes.' },
];
const KEY_FEATURES = ['Flow Duration', 'Total Fwd Packets', 'Total Backward Packets', 'Total Length of Fwd Packets', 'Fwd Packet Length Max', 'Flow Bytes/s', 'Flow Packets/s', 'Flow IAT Mean', 'SYN Flag Count', 'Init_Win_bytes_forward'];
const STEP_MS = 4200;

const fmt = (v) => (Math.abs(v) >= 1e6 ? v.toExponential(2) : Number.isInteger(v) ? v.toLocaleString() : v.toFixed(2));

function Grid9({ grid, channel = null, size = 216 }) {
  return (
    <div className="grid grid-cols-9 gap-[2px] p-[2px] bg-fg rounded-md" style={{ width: size, height: size }}>
      {grid.flatMap((row, i) => row.map((px, j) => {
        const [r, g, b] = channel === null ? px : px.map((v, k) => (k === channel ? v : 0));
        return (
          <motion.span key={`${i}-${j}`} className="block rounded-[2px]" style={{ background: `rgb(${r},${g},${b})` }}
            initial={{ opacity: 0, scale: 0.4 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: (i * 9 + j) * 0.012 }} />
        );
      }))}
    </div>
  );
}

export default function Demo() {
  const [flows, setFlows] = useState([]);
  const [flow, setFlow] = useState(null);
  const [res, setRes] = useState(null);
  const [step, setStep] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [error, setError] = useState(null);
  const loaded = useModelProgress();
  const timer = useRef(null);

  useEffect(() => {
    getJSON('/api/demo-flows').then(setFlows).catch(() => setError('Backend offline: start the server with start.bat.'));
  }, []);

  const pick = async (cls, autoplay = false) => {
    const pool = flows.filter(f => !cls || f.label === cls);
    if (!pool.length) return;
    const f = pool[Math.floor(Math.random() * pool.length)];
    setFlow(f); setRes(null); setStep(0); setError(null);
    try {
      const r = await postJSON('/api/explain', { features: f.features });
      if (r.status !== 'success') throw new Error(r.message);
      setRes(r);
      setPlaying(autoplay);
    } catch (e) {
      setError(e.message);
    }
  };

  useEffect(() => {
    clearTimeout(timer.current);
    if (playing && res && step < STEPS.length - 1) {
      timer.current = setTimeout(() => setStep(s => s + 1), STEP_MS);
    } else if (step >= STEPS.length - 1) {
      setPlaying(false);
    }
    return () => clearTimeout(timer.current);
  }, [playing, step, res]);

  const available = useMemo(() => new Set(flows.map(f => f.label)), [flows]);
  const scaledIdx = res ? res.features.map((n, i) => i) : [];
  const correct = res && flow && res.predicted_class === flow.label;

  return (
    <div className="max-w-6xl mx-auto px-4 py-12 w-full">
      <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-5 mb-8">
        <div>
          <h1 className="font-display text-4xl md:text-5xl font-extrabold mb-2">Live demo</h1>
          <p className="text-muted max-w-2xl">Follow one real flow through NetVision, step by step, from raw numbers to the model's decision. Every step uses the trained model {STATIC ? 'in your browser' : 'on the server'}.</p>
        </div>
        <button onClick={() => pick(null, true)} disabled={!flows.length} className="btn-primary self-start"><Play className="w-4 h-4" />Start demo</button>
      </div>

      <div className="panel p-4 mb-6 flex flex-wrap items-center gap-2">
        <span className="text-sm text-muted mr-1">Choose a flow:</span>
        {CLASSES.filter(c => available.has(c.name)).map(c => (
          <button key={c.name} onClick={() => pick(c.name, true)}
            className={`text-xs inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border bg-white transition-colors ${flow?.label === c.name ? 'border-fg font-semibold' : 'border-line hover:border-fg'}`}>
            <span className="w-2 h-2 rounded-[2px]" style={{ background: c.color }} />{c.name}
          </button>
        ))}
        <button onClick={() => pick(null, true)} disabled={!flows.length} className="text-xs inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-line bg-white hover:border-fg"><Shuffle className="w-3.5 h-3.5" />Random</button>
      </div>

      {error && <div className="panel p-4 mb-6 border-chan-r/40 bg-chan-r/5 text-sm text-chan-r">{error}</div>}

      {!res ? (
        <div className="panel-ink p-10 text-center">
          <div className="grid grid-cols-5 gap-3 max-w-2xl mx-auto mb-6">
            {STEPS.map((s, i) => (
              <div key={s.title} className="text-left">
                <span className="font-mono text-xs text-dim">{i + 1}</span>
                <p className="text-sm font-semibold leading-tight mt-1">{s.title}</p>
              </div>
            ))}
          </div>
          <p className="text-muted">{flow ? (loaded < 100 ? `Loading the model, ${loaded}%` : 'Running the model…') : 'Select Start demo, or pick a traffic class above.'}</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-[260px_1fr] gap-6">
          {/* Step list */}
          <ol className="panel p-3 h-fit">
            {STEPS.map((s, i) => (
              <li key={s.title}>
                <button onClick={() => { setPlaying(false); setStep(i); }}
                  className={`w-full text-left flex gap-3 items-start rounded-md px-3 py-2.5 transition-colors ${i === step ? 'bg-fg text-white' : i < step ? 'text-fg hover:bg-raised' : 'text-muted hover:bg-raised'}`}>
                  <span className={`font-mono text-xs mt-0.5 w-5 h-5 rounded-full grid place-items-center shrink-0 border ${i === step ? 'border-white' : i < step ? 'bg-chan-g text-white border-chan-g' : 'border-line'}`}>{i + 1}</span>
                  <span className="text-sm font-medium">{s.title}</span>
                </button>
              </li>
            ))}
            <li className="mt-3 pt-3 border-t border-line px-1 flex items-center gap-2">
              <button aria-label="Previous step" onClick={() => { setPlaying(false); setStep(s => Math.max(0, s - 1)); }} className="p-2 rounded-md border border-line hover:border-fg"><ChevronLeft className="w-4 h-4" /></button>
              <button onClick={() => (step >= STEPS.length - 1 ? (setStep(0), setPlaying(true)) : setPlaying(p => !p))} className="flex-1 inline-flex items-center justify-center gap-1.5 py-2 rounded-md border border-fg text-sm font-medium hover:bg-raised">
                {playing ? <><Pause className="w-4 h-4" />Pause</> : step >= STEPS.length - 1 ? <><RotateCcw className="w-4 h-4" />Replay</> : <><Play className="w-4 h-4" />Play</>}
              </button>
              <button aria-label="Next step" onClick={() => { setPlaying(false); setStep(s => Math.min(STEPS.length - 1, s + 1)); }} className="p-2 rounded-md border border-line hover:border-fg"><ChevronRight className="w-4 h-4" /></button>
            </li>
            {playing && (
              <li className="px-1 mt-3">
                <div className="h-1 rounded-full bg-raised overflow-hidden">
                  <motion.div key={step} className="h-full bg-chan-b" initial={{ width: 0 }} animate={{ width: '100%' }} transition={{ duration: STEP_MS / 1000, ease: 'linear' }} />
                </div>
              </li>
            )}
          </ol>

          {/* Stage */}
          <section className="panel-ink p-6 md:p-8 min-h-[460px]" aria-live="polite">
            <div className="flex flex-wrap items-baseline justify-between gap-2 mb-1">
              <h2 className="font-display text-2xl font-bold">{step + 1}. {STEPS[step].title}</h2>
              <span className="text-xs text-muted">True label (hidden from the model): <span className="font-semibold" style={{ color: CLASS_COLOR[flow.label] }}>{flow.label}</span></span>
            </div>
            <p className="text-muted mb-6 max-w-2xl">{STEPS[step].say}</p>

            <AnimatePresence mode="wait">
              <motion.div key={step} initial={{ opacity: 0, x: 16 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -16 }} transition={{ duration: 0.25 }}>
                {step === 0 && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-6">
                    {KEY_FEATURES.map((n, i) => (
                      <motion.div key={n} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.05 }} className="flex justify-between gap-4 py-2 border-b border-line text-sm">
                        <span className="text-muted">{n}</span><span className="font-mono">{fmt(flow.features[n] ?? 0)}</span>
                      </motion.div>
                    ))}
                    <p className="sm:col-span-2 text-xs text-dim mt-3">10 of the {res.features.length} features shown.</p>
                  </div>
                )}

                {step === 1 && (
                  <div>
                    <div className="grid gap-[3px]" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(26px, 1fr))' }}>
                      {scaledIdx.map(i => (
                        <motion.span key={i} title={`${res.features[i]}: ${res.scaled[i]}`}
                          className="aspect-square rounded-[3px] border border-line grid place-items-center font-mono text-[9px]"
                          style={{ background: `rgb(${res.scaled[i]},${res.scaled[i]},${res.scaled[i]})`, color: res.scaled[i] > 140 ? '#13203a' : '#ffffff' }}
                          initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: i * 0.01 }}>
                          {res.scaled[i]}
                        </motion.span>
                      ))}
                    </div>
                    <p className="text-xs text-dim mt-3">Each square is one feature after scaling (hover for its name). Most flows have many features near 0.</p>
                  </div>
                )}

                {step === 2 && (
                  <div className="flex flex-wrap items-end gap-6">
                    <figure>
                      <Grid9 grid={res.grid} />
                      <figcaption className="text-xs text-muted mt-2 text-center">RGB grid</figcaption>
                    </figure>
                    {['Red', 'Green', 'Blue'].map((c, k) => (
                      <figure key={c}>
                        <Grid9 grid={res.grid} channel={k} size={120} />
                        <figcaption className="text-xs text-muted mt-2 text-center">{c}: features {k * 27 + 1}–{Math.min(77, k * 27 + 27)}</figcaption>
                      </figure>
                    ))}
                  </div>
                )}

                {step === 3 && (
                  <div className="flex flex-wrap items-center gap-5">
                    <figure className="text-center">
                      <Grid9 grid={res.grid} size={108} />
                      <figcaption className="text-xs text-muted mt-2">9 × 9</figcaption>
                    </figure>
                    <span className="text-center text-xs text-dim font-mono leading-relaxed">cv2.resize<br />INTER_CUBIC<br /><span className="text-2xl text-fg">→</span></span>
                    <motion.img src={res.image} alt="224 by 224 flow image" className="w-[200px] h-[200px] rounded-md border-[1.5px] border-fg"
                      initial={{ scale: 0.5, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ type: 'spring', stiffness: 160, damping: 18 }} />
                  </div>
                )}

                {step === 4 && (
                  <div className="grid grid-cols-1 md:grid-cols-[1fr_1.2fr] gap-8 items-start">
                    <div className={`rounded-xl p-5 border ${res.predicted_class === 'Benign' ? 'bg-chan-g/10 border-chan-g/40' : 'bg-chan-r/10 border-chan-r/40'}`}>
                      <p className="text-sm text-muted">Model prediction</p>
                      <div className="flex items-center gap-2.5 mt-1">
                        {res.predicted_class === 'Benign' ? <ShieldCheck className="w-7 h-7 text-chan-g" /> : <ShieldAlert className="w-7 h-7 text-chan-r" />}
                        <p className="font-display text-3xl font-bold" style={{ color: CLASS_COLOR[res.predicted_class] }}>{res.predicted_class}</p>
                      </div>
                      <p className="text-sm mt-1">{(res.confidence * 100).toFixed(1)}% confidence</p>
                      <p className={`mt-4 inline-flex items-center gap-1.5 text-sm font-semibold ${correct ? 'text-chan-g' : 'text-chan-r'}`}>
                        {correct ? <CheckCircle2 className="w-4 h-4" /> : <XCircle className="w-4 h-4" />}
                        {correct ? 'Matches the true label' : `True label was ${flow.label}`}
                      </p>
                      <button onClick={() => pick(null, true)} className="btn-ghost mt-6 w-full"><Shuffle className="w-4 h-4" />Try another flow</button>
                    </div>
                    <div>
                      <p className="text-sm font-medium mb-3">Probability for every class</p>
                      <ProbBars probabilities={res.probabilities} actual={flow.label} />
                    </div>
                  </div>
                )}
              </motion.div>
            </AnimatePresence>
          </section>
        </div>
      )}
    </div>
  );
}
