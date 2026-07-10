import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Zap, ShieldCheck, AlertTriangle } from 'lucide-react';

export default function Predictor() {
  const [preset, setPreset] = useState('random');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handlePredict = async () => {
    setLoading(true);
    setResult(null);
    try {
      const res = await fetch(`http://${window.location.hostname}:8000/api/predict`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ preset })
      });
      const data = await res.json();
      // Add a slight delay for dramatic effect
      setTimeout(() => {
        setResult(data);
        setLoading(false);
      }, 1200);
    } catch (e) {
      console.error(e);
      setLoading(false);
    }
  };

  const isThreat = result && result.predicted_class !== 'Benign';

  return (
    <div className="p-8 max-w-6xl mx-auto">
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mb-8">
        <h1 className="text-4xl font-bold mb-2">Threat <span className="text-gradient">Predictor</span></h1>
        <p className="text-slate-400">Simulate DenseNet121 flow classification.</p>
      </motion.div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Input Panel */}
        <motion.div 
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.5 }}
          className="glass-card p-8"
        >
          <h3 className="text-xl font-bold mb-6 flex items-center">
            <Zap className="mr-2 text-brand-secondary" /> 
            Simulation Controls
          </h3>
          
          <div className="space-y-4 mb-8">
            <p className="text-sm text-slate-400 mb-4">Select a traffic profile to simulate classification:</p>
            
            <div className="grid grid-cols-2 gap-4">
              {['benign', 'dos', 'portscan', 'bruteforce'].map((p) => (
                <button
                  key={p}
                  onClick={() => setPreset(p)}
                  className={`py-3 px-4 rounded-xl border text-left font-medium transition-all ${
                    preset === p 
                      ? 'bg-brand-secondary/20 border-brand-secondary text-white' 
                      : 'bg-slate-800/50 border-slate-700 text-slate-400 hover:bg-slate-800 hover:text-slate-200'
                  }`}
                >
                  <div className="capitalize">{p.replace('bruteforce', 'Brute Force')}</div>
                </button>
              ))}
            </div>
          </div>

          <button 
            onClick={handlePredict}
            disabled={loading}
            className="w-full btn-primary text-lg py-3 flex justify-center items-center"
          >
            {loading ? (
              <span className="flex items-center">
                <span className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin mr-3"></span>
                Analyzing Flow...
              </span>
            ) : "Classify Network Flow"}
          </button>
        </motion.div>

        {/* Results Panel */}
        <div className="relative">
          <AnimatePresence mode="wait">
            {!result && !loading && (
              <motion.div 
                key="empty"
                initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="absolute inset-0 glass-card flex flex-col items-center justify-center text-slate-500"
              >
                <ShieldCheck className="w-16 h-16 mb-4 opacity-50" />
                <p>Run a prediction to see results here</p>
              </motion.div>
            )}

            {loading && (
              <motion.div 
                key="loading"
                initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
                className="absolute inset-0 glass-card flex flex-col items-center justify-center"
              >
                <div className="w-32 h-32 relative">
                  <div className="absolute inset-0 border-4 border-slate-700 rounded-full"></div>
                  <div className="absolute inset-0 border-4 border-brand-primary border-t-transparent rounded-full animate-spin"></div>
                  <div className="absolute inset-4 border-4 border-brand-secondary border-b-transparent rounded-full animate-spin animate-reverse"></div>
                </div>
                <p className="mt-6 text-brand-primary animate-pulse font-medium">Extracting Features & Converting to Image...</p>
              </motion.div>
            )}

            {result && !loading && (
              <motion.div 
                key="result"
                initial={{ opacity: 0, scale: 0.9 }} 
                animate={{ opacity: 1, scale: 1 }}
                className={`glass-card p-8 h-full flex flex-col ${
                  isThreat ? 'border-red-500/50 shadow-[0_0_30px_rgba(239,68,68,0.15)]' : 'border-emerald-500/50 shadow-[0_0_30px_rgba(16,185,129,0.15)]'
                }`}
              >
                <div className="text-center mb-8">
                  <div className={`inline-flex p-4 rounded-full mb-4 ${
                    isThreat ? 'bg-red-500/20 text-red-400' : 'bg-emerald-500/20 text-emerald-400'
                  }`}>
                    {isThreat ? <AlertTriangle className="w-10 h-10" /> : <ShieldCheck className="w-10 h-10" />}
                  </div>
                  <p className="text-slate-400 uppercase tracking-wider text-sm font-semibold mb-1">Predicted Class</p>
                  <h2 className={`text-4xl font-black ${
                    isThreat ? 'text-red-400' : 'text-emerald-400'
                  }`}>
                    {result.predicted_class}
                  </h2>
                </div>

                <div className="bg-slate-800/50 rounded-xl p-6 mb-6">
                  <div className="flex justify-between items-end mb-2">
                    <span className="text-sm text-slate-400">Confidence Score</span>
                    <span className="text-2xl font-bold text-white">{(result.confidence * 100).toFixed(1)}%</span>
                  </div>
                  <div className="h-3 w-full bg-slate-700 rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: `${result.confidence * 100}%` }}
                      transition={{ duration: 1, delay: 0.5, ease: "easeOut" }}
                      className={`h-full rounded-full ${
                        isThreat ? 'bg-red-500' : 'bg-emerald-500'
                      }`}
                    ></motion.div>
                  </div>
                </div>

                <div className="mt-auto">
                  <p className="text-sm text-slate-400 mb-3 font-medium">Class Probabilities</p>
                  <div className="space-y-3">
                    {Object.entries(result.probabilities)
                      .sort((a, b) => b[1] - a[1])
                      .slice(0, 3)
                      .map(([cls, prob], i) => (
                      <div key={cls} className="flex items-center">
                        <span className="w-24 text-xs font-semibold truncate text-slate-300">{cls}</span>
                        <div className="flex-1 h-2 bg-slate-800 rounded-full mx-3 overflow-hidden">
                          <motion.div 
                            initial={{ width: 0 }}
                            animate={{ width: `${prob * 100}%` }}
                            transition={{ duration: 0.8, delay: 0.8 + (i*0.1) }}
                            className="h-full bg-slate-500 rounded-full"
                          ></motion.div>
                        </div>
                        <span className="text-xs text-slate-400 w-10 text-right">{(prob * 100).toFixed(0)}%</span>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </div>
  );
}
