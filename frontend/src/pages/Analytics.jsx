import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { BarChart, Bar, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine, Legend, Cell } from 'recharts';
import { BarChart3, Server, Code2, Images, Layers, LineChart as LineIcon, Info, RefreshCw, Grid3x3, Target, CheckCircle2 } from 'lucide-react';
import { CLASS_COLOR } from '../ui/classes';
import { API, endpointUrl, getJSON } from '../api';
import CountUp from '../ui/CountUp';
const TOOLTIP = { backgroundColor: '#ffffff', border: '1.5px solid #13203a', borderRadius: 8, color: '#13203a', fontSize: 12 };
const AXIS = { stroke: '#8592a6', fontSize: 11 };

// Source excerpts shown in the "Backend" and "Frontend" tabs of each card.
const CODE = {
  distPy: `@router.get("/class-distribution")
async def class_distribution():
    ev = _eval()          # models/evaluation.json
    c = ev["per_class_counts"]
    return [{"name": n,
             "train": c[n]["train"] + c[n]["val"],
             "test": c[n]["test"]}
            for n in CLASS_NAMES]`,
  evalPy: `@router.get("/evaluation")
async def evaluation():
    return _eval()   # written by scripts/train_real.py:
                     # accuracy, macro F1, per-class precision,
                     # recall, F1 and the confusion matrix

# in train_real.py
pred = head.predict(feats["test"]).argmax(1)
cm = confusion_matrix(y["test"], pred)
rep = classification_report(y["test"], pred, output_dict=True)`,
  cmJsx: `<table>
  {cm.map((row, i) => (
    <tr>{row.map((n, j) => (
      <td style={{ background: shade(n / rowTotal(i)) }}>{n}</td>
    ))}</tr>
  ))}
</table>`,
  f1Jsx: `<BarChart data={perClass}>
  <XAxis dataKey="name" />
  <YAxis domain={[0, 100]} unit="%" />
  <Bar dataKey="precision" fill="#2f5fd0" />
  <Bar dataKey="recall" fill="#1f9d6b" />
  <Bar dataKey="f1" fill="#13203a" />
</BarChart>`,
  distJsx: `<BarChart data={dist} layout="vertical">
  <XAxis type="number" />
  <YAxis type="category" dataKey="name" width={92} />
  <Bar dataKey="train" name="Train">
    {dist.map(d => <Cell fill={CLASS_COLOR[d.name]} />)}
  </Bar>
  <Bar dataKey="test" name="Test" fill="#c9d4e3" />
</BarChart>`,
  histPy: `@router.get("/training-history")
async def training_history():
    h = _history()   # pickle.load(models/training_history.pkl)
    return [{"epoch": i + 1,
             "accuracy": round(h["accuracy"][i] * 100, 2),
             "val_accuracy": round(h["val_accuracy"][i] * 100, 2),
             "loss": round(h["loss"][i], 4),
             "val_loss": round(h["val_loss"][i], 4)}
            for i in range(len(h["accuracy"]))]`,
  histJsx: `<LineChart data={history}>
  <XAxis dataKey="epoch" />
  <YAxis unit="%" />
  <YAxis domain={[0, 100]} />
  <Line dataKey="accuracy" name="Training" stroke="#13203a" />
  <Line dataKey="val_accuracy" name="Validation" stroke="#e5484d" />
</LineChart>`,
  samplePy: `@router.get("/samples")
async def samples():
    return [{"name": n, "url": f"/api/analytics/sample/{n}"}
            for n in CLASS_NAMES if has_images(n)]

@router.get("/sample/{name}")
async def sample_image(name: str):
    return FileResponse(first_png(name), media_type="image/png")`,
  sampleJsx: `{samples.map(s => (
  <figure key={s.name}>
    <img src={API + s.url} alt={s.name + ' flow image'} />
    <figcaption>{s.name}</figcaption>
  </figure>
))}`,
  modelPy: `@router.get("/model")
async def model_summary():
    layers = [
      {"layer": "DenseNet121 (ImageNet, frozen)",
       "output": "7 × 7 × 1024", "params": 7037504},
      {"layer": "Dense 256, ReLU", "output": "256", "params": 262400},
      ...
    ]
    return {"layers": layers, "total_params": sum(...),
            "hyperparameters": {...}}`,
  modelJsx: `{model.layers.map(l => (
  <div className="row">
    <span>{l.layer}</span>
    <span className="bar" style={{ width: logScale(l.params) }} />
    <span>{l.params.toLocaleString()}</span>
  </div>
))}`,
};

function useApi(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState(false);
  const load = () => {
    setError(false);
    getJSON(path).then(setData).catch(() => setError(true));
  };
  useEffect(load, [path]);
  return { data, error, reload: load };
}

const TABS = [
  { id: 'graph', label: 'Graph', icon: BarChart3 },
  { id: 'backend', label: 'Backend', icon: Server },
  { id: 'frontend', label: 'Frontend', icon: Code2 },
];

function CodeBlock({ children }) {
  return (
    <pre className="bg-fg text-[#dbe3ee] rounded-md p-4 text-[12px] leading-relaxed font-mono overflow-auto max-h-[320px]"><code>{children}</code></pre>
  );
}

function ChartCard({ id, icon: Icon, title, desc, endpoint, data, python, jsx, children, className = '' }) {
  const [tab, setTab] = useState('graph');
  return (
    <section className={`panel flex flex-col ${className}`} aria-labelledby={`${id}-title`}>
      <header className="flex flex-wrap items-start justify-between gap-3 px-5 pt-5 pb-4 border-b border-line">
        <div className="flex gap-3">
          <span className="mt-0.5 w-8 h-8 rounded-md bg-ink border border-line flex items-center justify-center shrink-0"><Icon className="w-4 h-4 text-chan-b" /></span>
          <div>
            <h2 id={`${id}-title`} className="font-display text-lg font-bold leading-tight">{title}</h2>
            <p className="text-sm text-muted mt-0.5">{desc}</p>
          </div>
        </div>
        <div className="relative flex bg-ink border border-line rounded-md p-0.5" role="tablist" aria-label={`${title} view`}>
          {TABS.map(t => (
            <button key={t.id} role="tab" aria-selected={tab === t.id} onClick={() => setTab(t.id)}
              className={`relative px-3 py-1.5 rounded text-xs font-medium flex items-center gap-1.5 transition-colors ${tab === t.id ? 'text-white' : 'text-muted hover:text-fg'}`}>
              {tab === t.id && <motion.span layoutId={`tab-${id}`} className="absolute inset-0 rounded bg-fg" transition={{ type: 'spring', stiffness: 450, damping: 35 }} />}
              <t.icon className="relative w-3.5 h-3.5" /><span className="relative">{t.label}</span>
            </button>
          ))}
        </div>
      </header>
      <div className="p-5 flex-1">
        <AnimatePresence mode="wait">
          <motion.div key={tab} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -6 }} transition={{ duration: 0.18 }}>
            {tab === 'graph' && children}
            {tab === 'backend' && (
              <div className="space-y-4">
                <div className="flex items-center gap-2 text-sm">
                  <span className="font-mono text-xs font-semibold px-2 py-0.5 rounded bg-chan-g/15 text-chan-g border border-chan-g/30">GET</span>
                  <a href={endpointUrl(endpoint)} target="_blank" rel="noreferrer" className="font-mono text-chan-b hover:underline break-all">{endpoint}</a>
                </div>
                <div>
                  <p className="text-xs text-dim mb-1.5">Python (backend/analytics_routes.py)</p>
                  <CodeBlock>{python}</CodeBlock>
                </div>
                <div>
                  <p className="text-xs text-dim mb-1.5">Live JSON response</p>
                  <CodeBlock>{data ? JSON.stringify(data, null, 2) : 'Loading…'}</CodeBlock>
                </div>
              </div>
            )}
            {tab === 'frontend' && (
              <div>
                <p className="text-xs text-dim mb-1.5">React + Recharts (frontend/src/pages/Analytics.jsx)</p>
                <CodeBlock>{jsx}</CodeBlock>
              </div>
            )}
          </motion.div>
        </AnimatePresence>
      </div>
    </section>
  );
}

function ConfusionMatrix({ ev }) {
  const short = { Benign: 'Ben', DoS: 'DoS', DDoS: 'DDoS', PortScan: 'Scan', 'Brute Force': 'Brute', 'Web Attack': 'Web', Botnet: 'Bot', Infiltration: 'Infil' };
  return (
    <div className="overflow-x-auto">
      <table className="text-xs font-mono border-separate" style={{ borderSpacing: 3 }}>
        <thead>
          <tr>
            <th className="text-left font-sans font-medium text-dim pr-2">true \ predicted</th>
            {ev.classes.map(c => <th key={c} className="font-sans font-medium text-muted px-1" title={c}>{short[c]}</th>)}
          </tr>
        </thead>
        <tbody>
          {ev.confusion_matrix.map((row, i) => {
            const total = row.reduce((a, b) => a + b, 0) || 1;
            return (
              <tr key={ev.classes[i]}>
                <th className="text-left font-sans font-medium pr-2 whitespace-nowrap">
                  <span className="inline-block w-2 h-2 rounded-[2px] mr-1.5" style={{ background: CLASS_COLOR[ev.classes[i]] }} />{ev.classes[i]}
                </th>
                {row.map((n, j) => {
                  const share = n / total;
                  const diag = i === j;
                  const bg = n === 0 ? '#f4f6f9' : diag ? `rgba(31,157,107,${0.15 + share * 0.85})` : `rgba(229,72,77,${0.12 + share * 0.88})`;
                  return (
                    <motion.td key={j} initial={{ opacity: 0, scale: 0.6 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: (i * 8 + j) * 0.008 }}
                      className="w-11 h-9 text-center rounded" style={{ background: bg, color: share > 0.55 ? '#fff' : '#13203a' }}
                      title={`${ev.classes[i]} predicted as ${ev.classes[j]}: ${n} (${(share * 100).toFixed(1)}%)`}>
                      {n}
                    </motion.td>
                  );
                })}
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="text-xs text-dim mt-3">Green diagonal = correct. Red cells = mistakes. Hover a cell for the percentage of that row.</p>
    </div>
  );
}

const Kpi = ({ label, value, sub, color }) => (
  <div className="panel p-5 relative overflow-hidden hover:-translate-y-1">
    <span className="absolute -right-8 -top-8 w-24 h-24 rounded-full opacity-15 blur-xl" style={{ background: color }} />
    <p className="text-sm text-muted">{label}</p>
    <p className="font-display text-3xl font-extrabold mt-2 tabular-nums" style={{ color }}>{value}</p>
    {sub && <p className="text-xs text-dim mt-1">{sub}</p>}
  </div>
);

export default function Analytics() {
  const overview = useApi('/api/analytics/overview');
  const dist = useApi('/api/analytics/class-distribution');
  const history = useApi('/api/analytics/training-history');
  const samples = useApi('/api/analytics/samples');
  const model = useApi('/api/analytics/model');
  const evalr = useApi('/api/analytics/evaluation');
  const o = overview.data;
  const ev = evalr.data && evalr.data.classes ? evalr.data : null;
  const perClass = ev ? ev.classes.map(n => ({ name: n, ...ev.per_class[n] })) : [];
  const offline = overview.error;

  const maxParams = model.data ? Math.max(...model.data.layers.map(l => l.params)) : 1;
  const logW = (p) => (p ? Math.max(4, (Math.log10(p) / Math.log10(maxParams)) * 100) : 0);

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 w-full">
      <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-4 mb-8">
        <div>
          <h1 className="font-display text-4xl md:text-5xl font-extrabold mb-2">Project analytics</h1>
          <p className="text-muted max-w-2xl">Graphs built from the project's real files: the trained model's test results, its training history and the dataset split. Switch any card to Backend or Frontend to see the code and data behind it.</p>
        </div>
        <button onClick={() => [overview, dist, history, samples, model, evalr].forEach(x => x.reload())} className="btn-ghost self-start"><RefreshCw className="w-4 h-4" />Refresh data</button>
      </div>

      {offline && (
        <div className="mb-6 panel p-4 border-chan-r/40 bg-chan-r/5 text-sm text-chan-r">
          Backend offline: start the FastAPI server on port 8000 to load the analytics.
        </div>
      )}

      {o && (
        <div className={`mb-6 flex gap-3 items-start rounded-lg border-[1.5px] p-4 text-sm ${o.test_accuracy != null ? 'border-chan-g/50 bg-chan-g/10' : 'border-amber/60 bg-amber/10'}`}>
          {o.test_accuracy != null ? <CheckCircle2 className="w-5 h-5 text-chan-g shrink-0 mt-0.5" /> : <Info className="w-5 h-5 text-amber shrink-0 mt-0.5" />}
          <p><span className="font-semibold">About the data: </span>{o.data_source_note}</p>
        </div>
      )}

      {/* KPI strip */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <Kpi label="Test accuracy" value={o?.test_accuracy != null ? <CountUp value={o.test_accuracy} decimals={2} suffix="%" /> : '–'} sub={o && `on ${o.images_test.toLocaleString()} unseen flows`} color="#1f9d6b" />
        <Kpi label="Macro F1 score" value={o?.macro_f1 != null ? <CountUp value={o.macro_f1} decimals={2} suffix="%" /> : '–'} sub="average over the 8 classes" color="#2f5fd0" />
        <Kpi label="Flows (images)" value={o ? <CountUp value={o.images_total} /> : '–'} sub={o && `${o.images_train.toLocaleString()} train, ${o.images_test.toLocaleString()} test`} color="#8b5cf6" />
        <Kpi label="Input features" value={o ? o.features : '–'} sub={o && `${o.epochs_trained} epochs, best val. ${o.best_val_accuracy}%`} color="#e5484d" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard id="cm" icon={Grid3x3} title="Confusion matrix" desc="Rows are the true class, columns what the model predicted (test set)." endpoint="/api/analytics/evaluation" data={evalr.data} python={CODE.evalPy} jsx={CODE.cmJsx}>
          {ev ? <ConfusionMatrix ev={ev} /> : <p className="text-sm text-dim">No evaluation yet. Train the model first.</p>}
        </ChartCard>

        <ChartCard id="f1" icon={Target} title="Scores per class" desc="Precision, recall and F1 on the test set for every traffic class." endpoint="/api/analytics/evaluation" data={evalr.data} python={CODE.evalPy} jsx={CODE.f1Jsx}>
          <div className="h-[340px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={perClass} margin={{ left: -12, right: 8, bottom: 20 }} barGap={1}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e3e9f1" vertical={false} />
                <XAxis dataKey="name" {...AXIS} interval={0} angle={-30} textAnchor="end" height={50} tick={{ fill: '#13203a', fontSize: 11 }} />
                <YAxis unit="%" domain={[0, 100]} {...AXIS} />
                <Tooltip contentStyle={TOOLTIP} formatter={(v) => `${v}%`} cursor={{ fill: '#eaeff5' }} />
                <Legend wrapperStyle={{ fontSize: 12 }} verticalAlign="top" />
                <Bar dataKey="precision" name="Precision" fill="#2f5fd0" radius={[3, 3, 0, 0]} animationDuration={900} />
                <Bar dataKey="recall" name="Recall" fill="#1f9d6b" radius={[3, 3, 0, 0]} animationDuration={900} />
                <Bar dataKey="f1" name="F1" fill="#13203a" radius={[3, 3, 0, 0]} animationDuration={900} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          {ev && ev.per_class.Infiltration && ev.per_class.Infiltration.support < 20 && (
            <p className="text-xs text-dim mt-2">Infiltration has only {ev.per_class.Infiltration.support} test flows (36 in the whole dataset), so its score moves a lot with one mistake.</p>
          )}
        </ChartCard>

        <ChartCard id="dist" icon={BarChart3} title="Flows per class" desc="Real CIC-IDS2017 flows used for training and for testing." endpoint="/api/analytics/class-distribution" data={dist.data} python={CODE.distPy} jsx={CODE.distJsx}>
          <div className="h-[320px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dist.data || []} layout="vertical" margin={{ left: 8, right: 24 }} barGap={2}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e3e9f1" horizontal={false} />
                <XAxis type="number" {...AXIS} />
                <YAxis type="category" dataKey="name" width={92} {...AXIS} tick={{ fill: '#13203a', fontSize: 12 }} />
                <Tooltip contentStyle={TOOLTIP} cursor={{ fill: '#eaeff5' }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Bar dataKey="train" name="Train" radius={[0, 4, 4, 0]} animationDuration={900}>
                  {(dist.data || []).map(d => <Cell key={d.name} fill={CLASS_COLOR[d.name]} stroke="#13203a" strokeWidth={1} />)}
                </Bar>
                <Bar dataKey="test" name="Test" fill="#c9d4e3" radius={[0, 4, 4, 0]} animationDuration={900} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard id="hist" icon={LineIcon} title="Training history" desc="Accuracy and loss per epoch for the trained classifier." endpoint="/api/analytics/training-history" data={history.data} python={CODE.histPy} jsx={CODE.histJsx}>
          <div className="h-[210px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={history.data || []} margin={{ right: 16, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e3e9f1" />
                <XAxis dataKey="epoch" {...AXIS} />
                <YAxis unit="%" domain={[0, 100]} ticks={[0, 25, 50, 75, 100]} {...AXIS} />
                <Tooltip contentStyle={TOOLTIP} formatter={(v) => `${v}%`} labelFormatter={(l) => `Epoch ${l}`} />
                <ReferenceLine y={12.5} stroke="#8592a6" strokeDasharray="4 4" label={{ value: 'Chance level 12.5%', fill: '#8592a6', fontSize: 11, position: 'insideBottomLeft' }} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line dataKey="accuracy" name="Training accuracy" stroke="#13203a" strokeWidth={2.2} dot={{ r: 3 }} animationDuration={1100} />
                <Line dataKey="val_accuracy" name="Validation accuracy" stroke="#e5484d" strokeWidth={2.2} dot={{ r: 3 }} animationDuration={1100} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <div className="h-[140px] mt-2">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={history.data || []} margin={{ right: 16, left: -12 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e3e9f1" />
                <XAxis dataKey="epoch" {...AXIS} />
                <YAxis domain={[0, 'auto']} {...AXIS} />
                <Tooltip contentStyle={TOOLTIP} labelFormatter={(l) => `Epoch ${l}`} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <Line dataKey="loss" name="Training loss" stroke="#2f5fd0" strokeWidth={2} dot={false} animationDuration={1100} />
                <Line dataKey="val_loss" name="Validation loss" stroke="#c98a12" strokeWidth={2} dot={false} animationDuration={1100} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </ChartCard>

        <ChartCard id="samples" icon={Images} title="Flow images by class" desc="One real test flow per class, turned into its 224 × 224 image." endpoint="/api/analytics/samples" data={samples.data} python={CODE.samplePy} jsx={CODE.sampleJsx}>
          <div className="grid grid-cols-3 sm:grid-cols-4 gap-3">
            {(samples.data || []).map((s, i) => (
              <motion.figure key={s.name} initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: i * 0.06 }} className="rounded-md border border-line overflow-hidden bg-white">
                <img src={API + s.url} alt={`${s.name} flow image`} className="w-full aspect-square object-cover [image-rendering:pixelated]" loading="lazy" />
                <figcaption className="px-2 py-1.5 text-xs font-medium flex items-center gap-1.5 border-t border-line">
                  <span className="w-2 h-2 rounded-[2px]" style={{ background: CLASS_COLOR[s.name] }} />{s.name}
                </figcaption>
              </motion.figure>
            ))}
          </div>
          <p className="text-xs text-dim mt-3">The 77 features fill the top three rows of each channel; the rest of the 9 × 9 grid is zero padding, which is why the lower part is dark.</p>
        </ChartCard>

        <ChartCard id="model" icon={Layers} title="Model architecture" desc="Layers of the classifier with parameter counts (log scale)." endpoint="/api/analytics/model" data={model.data} python={CODE.modelPy} jsx={CODE.modelJsx}>
          {model.data && (
            <div>
              <ol className="space-y-1.5">
                {model.data.layers.map((l, i) => (
                  <li key={l.layer} className="grid grid-cols-[1fr_96px] sm:grid-cols-[minmax(0,210px)_1fr_96px] items-center gap-3 text-sm">
                    <span className="truncate"><span className="text-dim font-mono text-xs mr-2">{i + 1}</span>{l.layer}</span>
                    <span className="hidden sm:block h-3 rounded-sm bg-ink border border-line overflow-hidden">
                      <motion.span initial={{ width: 0 }} animate={{ width: `${logW(l.params)}%` }} transition={{ duration: 0.8, delay: i * 0.05 }} className="block h-full" style={{ background: l.trainable ? '#2f5fd0' : '#8592a6' }} />
                    </span>
                    <span className="text-right font-mono text-xs">{l.params.toLocaleString()}</span>
                  </li>
                ))}
              </ol>
              <div className="flex flex-wrap items-center justify-between gap-3 mt-5 pt-4 border-t border-line text-sm">
                <span className="flex items-center gap-4 text-xs text-muted">
                  <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-sm bg-chan-b" />Trainable</span>
                  <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded-sm bg-dim" />Frozen or no weights</span>
                </span>
                <span>Total parameters: <span className="font-mono font-semibold">{model.data.total_params.toLocaleString()}</span></span>
              </div>
              <dl className="grid grid-cols-2 sm:grid-cols-3 gap-2 mt-4">
                {Object.entries(model.data.hyperparameters).map(([k, v]) => (
                  <div key={k} className="rounded-md bg-ink border border-line px-3 py-2">
                    <dt className="text-[11px] text-dim">{k.replace(/_/g, ' ')}</dt>
                    <dd className="font-mono text-xs mt-0.5">{String(v)}</dd>
                  </div>
                ))}
              </dl>
            </div>
          )}
        </ChartCard>
      </div>
    </div>
  );
}
