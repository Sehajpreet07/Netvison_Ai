import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { UserPlus, Play, ArrowUpRight } from 'lucide-react';
import FlowGrid from '../ui/FlowGrid';
import NetworkMap from '../ui/NetworkMap';
import { CLASSES } from '../ui/classes';
import { getJSON } from '../api';
import CountUp from '../ui/CountUp';

const PIPELINE = [
  { title: '77 flow features', text: 'Packet sizes, timings and flag counts measured by CICFlowMeter.' },
  { title: '9 × 9 × 3 grid', text: 'Features are scaled to 0–255 and laid out across the R, G and B channels.' },
  { title: '224 × 224 image', text: 'OpenCV enlarges the grid to the size DenseNet121 expects.' },
  { title: '8 traffic classes', text: 'The CNN outputs a probability for every category below.' },
];

export default function Home() {
  const [idx, setIdx] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setIdx(i => (i + 1) % CLASSES.length), 2600);
    return () => clearInterval(t);
  }, []);
  const current = CLASSES[idx];
  const [o, setO] = useState(null);
  useEffect(() => { getJSON('/api/analytics/overview').then(setO).catch(() => {}); }, []);

  return (
    <div className="w-full">
      {/* Hero */}
      <section className="relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14 md:py-20 grid grid-cols-1 lg:grid-cols-[1fr_1.05fr] gap-12 items-center">
          <div>
            <p className="inline-flex items-center gap-2 text-sm text-muted mb-6 border border-white rounded-full px-3.5 py-1.5 bg-white/80 shadow-sm">
              <span className="w-2 h-2 rounded-full bg-chan-g" />Built on the CICIDS2017 dataset with DenseNet121
            </p>
            <h1 className="font-display text-4xl md:text-[3.5rem] font-extrabold leading-[1.02] mb-6 max-w-xl">
              What is an Intrusion Detection System?
            </h1>
            <p className="text-muted text-base md:text-lg leading-relaxed max-w-xl mb-9">
              An Intrusion Detection System (IDS) is a monitoring system that detects suspicious activities and generates alerts when they are detected. Based upon these alerts, a security operations center (SOC) analyst or incident responder can investigate the issue and take the appropriate action to remediate the threat.
            </p>
            <div className="flex flex-wrap gap-3">
              <Link to="/demo" className="btn-primary"><Play className="w-4 h-4" />See the live demo</Link>
              <Link to="/login" className="btn-ghost"><UserPlus className="w-4 h-4" />Register</Link>
            </div>
          </div>

          {/* Illustration: a sketched network on graph paper, with a pinned flow image */}
          <div className="relative">
            <div className="rounded-[28px] border border-white bg-white/70 backdrop-blur bg-console-grid shadow-[0_40px_80px_-40px_rgba(19,32,58,0.45)] p-4 md:p-6 pb-44 md:pb-44">
              <NetworkMap className="w-full h-auto" />
              <ul className="absolute right-5 bottom-5 text-xs text-muted space-y-1.5 bg-white/80 border border-line rounded-md px-3 py-2.5">
                <li className="flex items-center gap-2"><span className="w-2.5 h-2.5 rounded-full bg-chan-g border border-fg" />Normal flow passes</li>
                <li className="flex items-center gap-2"><span className="w-2.5 h-2.5 rounded-full bg-chan-r border border-fg" />Attack flow is blocked</li>
              </ul>
            </div>
            <motion.div
              initial={{ opacity: 0, y: 16, rotate: -6 }}
              animate={{ opacity: 1, y: 0, rotate: -3 }}
              transition={{ delay: 0.3, type: 'spring', stiffness: 120, damping: 14 }}
              className="panel-ink absolute -bottom-6 left-4 md:-left-6 p-3 w-[168px] md:w-[180px]"
            >
              <span className="tape" />
              <FlowGrid name={current.name} size={154} gap={2} />
              <div className="flex items-center justify-between mt-2.5">
                <AnimatePresence mode="wait">
                  <motion.span key={current.name} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }} className="font-display font-bold text-sm" style={{ color: current.color }}>
                    {current.name}
                  </motion.span>
                </AnimatePresence>
                <span className="text-[10px] text-dim font-mono">flow image</span>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Results from the trained model */}
      {o?.test_accuracy != null && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-6">
          <div className="panel-ink px-6 md:px-10 py-10 grid grid-cols-2 md:grid-cols-[1.3fr_repeat(3,1fr)] gap-8 items-center">
            <div className="col-span-2 md:col-span-1">
              <p className="font-display text-xl font-bold">Tested on real attacks</p>
              <p className="text-sm text-muted mt-1">{o.images_test.toLocaleString()} CIC-IDS2017 flows the model never saw during training.</p>
              <Link to="/analytics" className="inline-flex items-center gap-1 text-sm font-medium text-chan-b mt-3 hover:underline">Full results<ArrowUpRight className="w-4 h-4" /></Link>
            </div>
            {[
              { v: <CountUp value={o.test_accuracy} decimals={2} suffix="%" />, l: 'test accuracy' },
              { v: <CountUp value={o.macro_f1} decimals={2} suffix="%" />, l: 'macro F1 score' },
              { v: <CountUp value={o.images_total} />, l: 'real flows used' },
            ].map((k, i) => (
              <motion.div key={k.l} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 + i * 0.1 }}>
                <p className="font-display text-4xl md:text-5xl font-extrabold tabular-nums">{k.v}</p>
                <p className="text-sm text-muted mt-1">{k.l}</p>
              </motion.div>
            ))}
          </div>
        </section>
      )}

      {/* Pipeline (a real sequence, so it is numbered) */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-24 pb-16">
        <div className="flex flex-col md:flex-row md:items-end md:justify-between gap-4 mb-10">
          <div>
            <h2 className="font-display text-3xl md:text-4xl font-bold mb-2">How NetVision reads traffic</h2>
            <p className="text-muted max-w-2xl">Each network flow becomes a small image, so a convolutional network can learn what attacks look like.</p>
          </div>
          <div className="flex gap-1.5" aria-label="Pick a class">
            {CLASSES.map((c, i) => (
              <button key={c.name} onClick={() => setIdx(i)} title={c.name} aria-label={`Show ${c.name}`} className="w-5 h-5 rounded-[4px] border-[1.5px] border-fg transition-transform hover:-translate-y-0.5" style={{ background: c.color, opacity: i === idx ? 1 : 0.35 }} />
            ))}
          </div>
        </div>
        <ol className="grid grid-cols-1 md:grid-cols-4 gap-5">
          {PIPELINE.map((p, i) => (
            <li key={p.title} className="relative panel p-6 pt-8">
              <span className="absolute -top-4 left-6 w-9 h-9 rounded-xl nav-active text-white font-display font-bold flex items-center justify-center">{i + 1}</span>
              {i < PIPELINE.length - 1 && <span className="hidden md:block absolute top-1/2 -right-[14px] w-[14px] border-t-[1.5px] border-dashed border-fg/40" aria-hidden="true" />}
              <h3 className="font-display font-bold text-lg mb-2">{p.title}</h3>
              <p className="text-sm text-muted leading-relaxed">{p.text}</p>
            </li>
          ))}
        </ol>
      </section>

      {/* Categories */}
      <section>
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
          <h2 className="font-display text-3xl md:text-4xl font-bold mb-10">Eight traffic categories</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {CLASSES.map((c, i) => (
              <button key={c.name} onClick={() => setIdx(i)} className={`panel text-left flex gap-4 items-start p-5 hover:-translate-y-1 ${i === idx ? 'ring-2 ring-chan-b/40' : ''}`}>
                <span className="mt-1 w-3.5 h-3.5 rounded-[3px] shrink-0 border border-fg/30" style={{ background: c.color }} />
                <span>
                  <span className="block font-semibold">{c.name}</span>
                  <span className="block text-sm text-muted mt-1 leading-relaxed">{c.text}</span>
                </span>
              </button>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
