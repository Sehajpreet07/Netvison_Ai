import React, { useEffect, useState } from 'react';
import { UploadCloud, FileSpreadsheet, Activity, ShieldAlert, ShieldCheck, RotateCcw, Download, Shuffle, Eraser, ChevronDown, AlertTriangle, CheckCircle2, XCircle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';
import { CLASS_COLOR, PALETTE, CLASSES } from '../ui/classes';
import ProbBars from '../ui/ProbBars';
import { STATIC, demoCsvUrl, getJSON, postJSON, uploadCSV, useModelProgress } from '../api';

const FEATURE_NAMES = [
  "Fwd Packet Length Max", "Avg Fwd Segment Size", "Subflow Fwd Bytes",
  "Total Length of Fwd Packets", "Flow IAT Max", "Average Packet Size",
  "Bwd Packet Length Std", "Flow Duration", "Avg Bwd Segment Size",
  "Bwd Packets/s", "Packet Length Mean", "Init_Win_bytes_forward",
  "Init_Win_bytes_backward", "Packet Length Std", "Fwd IAT Max"
];

const COLORS = PALETTE.slice(1);
const TABS = [
  { id: 'manual', label: 'Manual entry', icon: Activity },
  { id: 'batch', label: 'Batch upload (.csv)', icon: FileSpreadsheet },
];

export default function Predictor() {
  const [activeTab, setActiveTab] = useState('manual');

  // Manual Tab State
  const [allFeatures, setAllFeatures] = useState([]);
  const [formData, setFormData] = useState({});
  const [result, setResult] = useState(null);
  const [actual, setActual] = useState(null);
  const [demo, setDemo] = useState([]);
  const [predicting, setPredicting] = useState(false);
  const loaded = useModelProgress();
  const [error, setError] = useState(null);
  const [showAll, setShowAll] = useState(false);
  const [runId, setRunId] = useState(0);

  // Batch Upload Tab State
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [batchResults, setBatchResults] = useState(null);
  const [dragging, setDragging] = useState(false);

  useEffect(() => {
    getJSON('/api/features').then(setAllFeatures).catch(() => setError('Backend offline: start the server with start.bat.'));
    getJSON('/api/demo-flows').then(setDemo).catch(() => {});
  }, []);

  const handleInputChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
    setActual(null);
  };

  const loadFlow = (cls) => {
    const pool = demo.filter(d => !cls || d.label === cls);
    if (!pool.length) return;
    const pick = pool[Math.floor(Math.random() * pool.length)];
    setFormData(Object.fromEntries(Object.entries(pick.features).map(([k, v]) => [k, String(v)])));
    setActual(pick.label);
    setResult(null);
  };

  const clearForm = () => { setFormData({}); setActual(null); setResult(null); };

  const handleManualSubmit = async (e) => {
    e.preventDefault();
    setPredicting(true);
    setError(null);
    try {
      const features = Object.fromEntries(Object.entries(formData).map(([k, v]) => [k, Number(v) || 0]));
      const res = await postJSON('/api/predict', { features });
      if (res.status !== 'success') throw new Error(res.message);
      setResult(res);
      setRunId(r => r + 1);
    } catch (err) {
      setError(err.message || 'Prediction failed.');
    } finally {
      setPredicting(false);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setBatchResults(null);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragging(true);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setBatchResults(null);
    }
  };

  const handleUploadSubmit = async () => {
    if (!file) return;
    setIsUploading(true);
    setBatchResults(null);

    try {
      const data = await uploadCSV(file);
      if (data.status === 'success') {
        setBatchResults(data);
      } else {
        alert('Error processing file: ' + data.message);
      }
    } catch (error) {
      console.error("Upload error:", error);
      alert('Error uploading file to server.');
    } finally {
      setIsUploading(false);
    }
  };

  const filled = Object.values(formData).filter(v => v !== '').length;
  const manualPrediction = result?.predicted_class;
  const benign = manualPrediction === 'Benign';
  const shown = showAll && allFeatures.length ? allFeatures : FEATURE_NAMES;
  const available = new Set(demo.map(d => d.label));

  return (
    <div className="max-w-6xl mx-auto px-4 py-14 w-full">
      <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-6 mb-10">
        <div>
          <h1 className="font-display text-4xl font-bold mb-2">Network threat predictor</h1>
          <p className="text-muted max-w-xl">Every prediction here is made by the trained DenseNet121 model {STATIC ? 'in your browser' : 'on the server'}. Load a real flow from the CIC-IDS2017 test set, or type your own values.</p>
        </div>

        <div className="relative bg-white border-[1.5px] border-fg p-1 rounded-lg inline-flex self-start" role="tablist">
          {TABS.map(t => (
            <button
              key={t.id}
              role="tab"
              aria-selected={activeTab === t.id}
              onClick={() => setActiveTab(t.id)}
              className={`relative px-5 py-2 rounded-md font-medium text-sm flex items-center gap-2 transition-colors ${activeTab === t.id ? 'text-white' : 'text-muted hover:text-fg'}`}
            >
              {activeTab === t.id && <motion.span layoutId="tab-pill" className="absolute inset-0 rounded-md bg-fg" transition={{ type: 'spring', stiffness: 420, damping: 34 }} />}
              <t.icon className="relative w-4 h-4" />
              <span className="relative">{t.label}</span>
            </button>
          ))}
        </div>
      </div>

      <AnimatePresence mode="wait">
        {/* MANUAL TAB */}
        {activeTab === 'manual' && (
          <motion.div key="manual" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.2 }} className="grid grid-cols-1 lg:grid-cols-[1fr_320px] gap-6">
            <form onSubmit={handleManualSubmit} className="panel p-6 md:p-8">
              <div className="flex flex-wrap items-start justify-between gap-3 mb-5">
                <div>
                  <h2 className="font-display text-xl font-bold">Packet details</h2>
                  <p className="text-muted text-sm mt-1">Values of one network flow. Features you leave empty count as 0.</p>
                </div>
                <span className="text-xs text-dim font-mono">{filled}/{allFeatures.length || 77} filled</span>
              </div>

              {/* Real flows from the test split */}
              <div className="rounded-lg border border-line bg-ink p-4 mb-6">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                  <p className="text-sm font-medium">Load a real flow from the test set</p>
                  <div className="flex gap-2">
                    <button type="button" onClick={() => loadFlow(null)} disabled={!demo.length} className="text-xs font-medium inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-fg bg-white hover:bg-raised disabled:opacity-50"><Shuffle className="w-3.5 h-3.5" />Random</button>
                    <button type="button" onClick={clearForm} className="text-xs font-medium inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border border-line bg-white hover:bg-raised"><Eraser className="w-3.5 h-3.5" />Clear</button>
                  </div>
                </div>
                <div className="flex flex-wrap gap-2">
                  {CLASSES.filter(c => available.has(c.name)).map(c => (
                    <button key={c.name} type="button" onClick={() => loadFlow(c.name)}
                      className={`text-xs inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-md border bg-white transition-colors ${actual === c.name ? 'border-fg font-semibold' : 'border-line hover:border-fg'}`}>
                      <span className="w-2 h-2 rounded-[2px]" style={{ background: c.color }} />{c.name}
                    </button>
                  ))}
                  {!demo.length && <span className="text-xs text-dim">Test flows appear here once the model has been trained.</span>}
                </div>
                {actual && <p className="text-xs text-muted mt-3">Loaded a real <span className="font-semibold" style={{ color: CLASS_COLOR[actual] }}>{actual}</span> flow. The model is not told this label.</p>}
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-x-5 gap-y-4">
                {shown.map((feature) => (
                  <label key={feature} className="flex flex-col gap-1.5">
                    <span className="text-xs font-medium text-muted truncate" title={feature}>{feature}</span>
                    <input
                      type="number"
                      step="any"
                      name={feature}
                      value={formData[feature] ?? ''}
                      onChange={handleInputChange}
                      placeholder="0"
                      className="field font-mono"
                    />
                  </label>
                ))}
              </div>

              <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
                <button type="button" onClick={() => setShowAll(v => !v)} disabled={!allFeatures.length} className="text-sm font-medium text-chan-b inline-flex items-center gap-1 hover:underline disabled:opacity-50">
                  <ChevronDown className={`w-4 h-4 transition-transform ${showAll ? 'rotate-180' : ''}`} />
                  {showAll ? `Show the 15 key features only` : `Show all ${allFeatures.length || 77} features`}
                </button>
                <button type="submit" disabled={predicting} className="btn-primary px-9">{!predicting ? 'Predict attack' : loaded < 100 ? `Loading model ${loaded}%` : 'Running DenseNet121…'}</button>
              </div>
            </form>

            {/* Result panel */}
            <div className="panel-ink p-6 flex flex-col lg:sticky lg:top-24 self-start w-full">
              <h2 className="font-display text-lg font-bold mb-1">Prediction result</h2>
              <p className="text-sm text-muted mb-5">The real flow image and the model's output.</p>
              {error && (
                <div className="mb-4 flex gap-2 rounded-md border border-chan-r/40 bg-chan-r/10 p-3 text-xs text-chan-r">
                  <AlertTriangle className="w-4 h-4 shrink-0" /><span>{error}</span>
                </div>
              )}
              <div className="flex-1 flex flex-col items-center justify-center">
                <AnimatePresence mode="wait">
                  {result ? (
                    <motion.div key={runId} initial={{ opacity: 0, scale: 0.94 }} animate={{ opacity: 1, scale: 1 }} transition={{ type: 'spring', stiffness: 260, damping: 22 }} className="flex flex-col items-center w-full">
                      <figure className="p-2 rounded-xl bg-ink border border-line mb-4">
                        <img src={result.image} alt={`Flow image classified as ${manualPrediction}`} className="w-[180px] h-[180px] rounded-md [image-rendering:pixelated]" />
                        <figcaption className="text-[11px] text-dim text-center mt-1.5">224 × 224 image the model saw</figcaption>
                      </figure>
                      <div className={`w-full rounded-xl p-4 text-center border ${benign ? 'bg-chan-g/10 border-chan-g/40' : 'bg-chan-r/10 border-chan-r/40'}`}>
                        <div className="flex items-center justify-center gap-2.5">
                          {benign ? <ShieldCheck className="w-6 h-6 text-chan-g" /> : <ShieldAlert className="w-6 h-6 text-chan-r" />}
                          <p className="font-display text-2xl font-bold" style={{ color: CLASS_COLOR[manualPrediction] }}>{manualPrediction}</p>
                        </div>
                        <p className="text-sm text-muted mt-1">{(result.confidence * 100).toFixed(1)}% confidence</p>
                        {actual && (
                          <p className={`text-xs font-semibold mt-2 inline-flex items-center gap-1 ${actual === manualPrediction ? 'text-chan-g' : 'text-chan-r'}`}>
                            {actual === manualPrediction ? <CheckCircle2 className="w-3.5 h-3.5" /> : <XCircle className="w-3.5 h-3.5" />}
                            True label: {actual}
                          </p>
                        )}
                      </div>
                      <div className="w-full mt-5">
                        <p className="text-xs font-medium text-muted mb-2">Probability for every class</p>
                        <ProbBars probabilities={result.probabilities} actual={actual} compact />
                      </div>
                    </motion.div>
                  ) : (
                    <motion.div key="empty" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="text-center">
                      <div className="grid grid-cols-9 gap-[3px] w-[180px] h-[180px] mx-auto mb-5 opacity-60">
                        {Array.from({ length: 81 }).map((_, i) => <span key={i} className="rounded-[3px] bg-raised" />)}
                      </div>
                      <p className="text-sm text-dim">Load a test flow or fill in the values, then select Predict attack.</p>
                    </motion.div>
                  )}
                </AnimatePresence>
              </div>
            </div>
          </motion.div>
        )}

        {/* BATCH UPLOAD TAB */}
        {activeTab === 'batch' && (
          <motion.div key="batch" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.2 }} className="panel p-8">
            {!batchResults && (
              <div
                className={`border-2 border-dashed rounded-2xl p-14 text-center transition-colors cursor-pointer group ${dragging ? 'border-chan-b bg-chan-b/10' : 'border-line hover:border-chan-b hover:bg-chan-b/5'}`}
                onDragOver={handleDragOver}
                onDragLeave={() => setDragging(false)}
                onDrop={handleDrop}
                onClick={() => document.getElementById('csv-upload').click()}
              >
                <input type="file" id="csv-upload" accept=".csv" className="hidden" onChange={handleFileChange} />

                <motion.div animate={dragging ? { y: -6 } : { y: 0 }} className="flex justify-center mb-5">
                  <div className="p-4 bg-chan-b/10 border border-chan-b/30 rounded-2xl">
                    <UploadCloud className="w-10 h-10 text-chan-b" />
                  </div>
                </motion.div>

                {file ? (
                  <div>
                    <h3 className="font-display text-xl font-bold mb-1">{file.name}</h3>
                    <p className="text-muted font-mono text-sm">{(file.size / 1024 / 1024).toFixed(2)} MB</p>
                    <button
                      onClick={(e) => { e.stopPropagation(); handleUploadSubmit(); }}
                      disabled={isUploading}
                      className="btn-primary mt-6"
                    >
                      {isUploading ? 'Analyzing dataset…' : 'Start batch analysis'}
                    </button>
                  </div>
                ) : (
                  <div>
                    <h3 className="font-display text-xl font-bold mb-2">Upload dataset</h3>
                    <p className="text-muted">Drag and drop a CIC-IDS2017 style <span className="font-semibold text-fg">.csv</span> file here, or click to browse.</p>
                    <p className="text-xs text-dim mt-2">The first {STATIC ? '200' : '1,000'} rows are classified. If the file has a Label column, the model's accuracy on it is shown.</p>
                  </div>
                )}
              </div>
            )}

            {!batchResults && (
              <div className="mt-4 flex flex-wrap items-center justify-between gap-3 text-sm">
                <p className="text-muted">No file to hand? Download 400 random real test flows (with their labels) and upload them here.</p>
                <a href={demoCsvUrl} className="btn-ghost !py-2 !px-4 text-sm"><Download className="w-4 h-4" />Test flows CSV</a>
              </div>
            )}

            {isUploading && (
              <div className="mt-8">
                <div className="h-2 w-full bg-ink border border-line rounded-full overflow-hidden">
                  <motion.div initial={{ width: "0%" }} animate={{ width: "100%" }} transition={{ duration: 25, ease: "easeOut" }} className="h-full bg-gradient-to-r from-chan-r via-chan-g to-chan-b" />
                </div>
                <p className="text-center text-sm text-muted mt-3 animate-pulse">Turning each flow into an image and running DenseNet121…</p>
              </div>
            )}

            {/* BATCH RESULTS */}
            {batchResults && (
              <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-8 border-b border-line pb-5">
                  <div>
                    <h2 className="font-display text-2xl font-bold">Batch analysis report</h2>
                    <p className="text-muted text-sm mt-1">File: <span className="font-mono text-fg">{batchResults.filename}</span>{batchResults.total_rows > batchResults.total_flows && <> · first {batchResults.total_flows.toLocaleString()} of {batchResults.total_rows.toLocaleString()} rows</>}</p>
                  </div>
                  <button onClick={() => { setBatchResults(null); setFile(null); }} className="btn-ghost self-start">
                    <RotateCcw className="w-4 h-4" />Upload new dataset
                  </button>
                </div>

                <div className={`grid grid-cols-1 sm:grid-cols-2 ${batchResults.accuracy != null ? 'lg:grid-cols-4' : 'lg:grid-cols-3'} gap-4 mb-8`}>
                  {[
                    { label: 'Total flows analyzed', value: batchResults.total_flows, cls: 'text-fg', box: 'bg-ink border-line' },
                    { label: 'Benign traffic (safe)', value: batchResults.benign_flows, cls: 'text-chan-g', box: 'bg-chan-g/10 border-chan-g/30' },
                    { label: 'Threats detected', value: batchResults.malicious_flows, cls: 'text-chan-r', box: 'bg-chan-r/10 border-chan-r/30' },
                    ...(batchResults.accuracy != null ? [{ label: `Accuracy vs Label column (${batchResults.labelled} flows)`, value: `${batchResults.accuracy}%`, cls: 'text-chan-b', box: 'bg-chan-b/10 border-chan-b/30' }] : []),
                  ].map((s, i) => (
                    <motion.div key={s.label} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 + i * 0.1 }} className={`p-6 rounded-xl border ${s.box}`}>
                      <p className="text-sm text-muted mb-2">{s.label}</p>
                      <h3 className={`font-display text-3xl font-bold tabular-nums ${s.cls}`}>{s.value.toLocaleString()}</h3>
                    </motion.div>
                  ))}
                </div>

                {batchResults.malicious_flows > 0 && (
                  <div className="rounded-xl border border-line bg-ink p-6 flex flex-col md:flex-row items-center gap-6">
                    <div className="w-full md:w-1/2">
                      <h3 className="font-display text-lg font-bold mb-1">Threat breakdown</h3>
                      <p className="text-sm text-muted mb-6">Distribution of detected attack vectors across the dataset.</p>
                      <div className="space-y-3">
                        {Object.entries(batchResults.threat_distribution).map(([type, count], index) => {
                          const pct = (count / batchResults.malicious_flows) * 100;
                          const col = CLASS_COLOR[type] || COLORS[index % COLORS.length];
                          return (
                            <div key={type}>
                              <div className="flex justify-between items-center text-sm mb-1.5">
                                <span className="flex items-center gap-2.5"><span className="w-2.5 h-2.5 rounded-[3px]" style={{ backgroundColor: col }} />{type}</span>
                                <span className="font-mono">{count.toLocaleString()}</span>
                              </div>
                              <div className="h-1.5 rounded-full bg-raised overflow-hidden">
                                <motion.div initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 0.8, delay: 0.2 + index * 0.08 }} className="h-full rounded-full" style={{ background: col }} />
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    </div>
                    <div className="w-full md:w-1/2 h-[300px]">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie
                            data={Object.entries(batchResults.threat_distribution).map(([name, value]) => ({ name, value }))}
                            cx="50%" cy="50%" innerRadius={70} outerRadius={110} paddingAngle={3}
                            dataKey="value" stroke="none" isAnimationActive={false}
                          >
                            {Object.entries(batchResults.threat_distribution).map(([type], index) => (
                              <Cell key={`cell-${index}`} fill={CLASS_COLOR[type] || COLORS[index % COLORS.length]} />
                            ))}
                          </Pie>
                          <Tooltip contentStyle={{ background: '#ffffff', border: '1.5px solid #13203a', borderRadius: 8, color: '#13203a' }} itemStyle={{ color: '#13203a' }} />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                  </div>
                )}

                {batchResults.rows?.length > 0 && (
                  <div className="mt-8">
                    <h3 className="font-display text-lg font-bold mb-3">Flow by flow{batchResults.rows.length < batchResults.total_flows && <span className="text-sm font-normal text-muted"> (first {batchResults.rows.length})</span>}</h3>
                    <div className="max-h-[360px] overflow-auto rounded-lg border border-line">
                      <table className="w-full text-sm">
                        <thead className="bg-ink text-dim sticky top-0">
                          <tr className="text-left border-b border-line">
                            <th className="px-4 py-2 font-medium">Row</th>
                            <th className="px-4 py-2 font-medium">Predicted</th>
                            <th className="px-4 py-2 font-medium text-right">Confidence</th>
                            {batchResults.accuracy != null && <th className="px-4 py-2 font-medium">Actual</th>}
                          </tr>
                        </thead>
                        <tbody>
                          {batchResults.rows.map(r => (
                            <tr key={r.row} className="border-b border-line/60">
                              <td className="px-4 py-2 font-mono text-xs text-muted">{r.row}</td>
                              <td className="px-4 py-2"><span className="inline-flex items-center gap-1.5"><span className="w-2 h-2 rounded-[2px]" style={{ background: CLASS_COLOR[r.predicted] }} />{r.predicted}</span></td>
                              <td className="px-4 py-2 font-mono text-xs text-right">{r.confidence}%</td>
                              {batchResults.accuracy != null && (
                                <td className={`px-4 py-2 text-xs font-medium ${r.actual === r.predicted ? 'text-chan-g' : 'text-chan-r'}`}>{r.actual || '–'} {r.actual && (r.actual === r.predicted ? '✓' : '✗')}</td>
                              )}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </motion.div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
