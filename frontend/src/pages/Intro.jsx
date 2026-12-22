import React, { useEffect, useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowRight, SkipForward, ShieldAlert, ShieldCheck } from 'lucide-react';
import BrandMark from '../ui/BrandMark';
import CountUp from '../ui/CountUp';
import { CLASS_COLOR } from '../ui/classes';
import { getJSON } from '../api';

// Opening sequence (about 8 seconds):
//   0  raw flow numbers stream in and settle into a 9 x 9 grid
//   1  the grid is scanned and classified, three traffic types in turn
//   2  the NetVision title with the real test results and the enter button
const VERDICTS = ['DDoS', 'PortScan', 'Benign'];
const T_SCAN = 3200;
const T_TITLE = 7600;

// Small deterministic random generator so the animation looks the same every time.
function rng(seed) {
  let s = seed;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

function useSequence() {
  return useMemo(() => {
    const r = rng(11);
    const numbers = Array.from({ length: 34 }, (_, i) => {
      const angle = r() * Math.PI * 2;
      const dist = 320 + r() * 380;
      const kinds = [() => Math.round(r() * 65535), () => (r() * 1200).toFixed(2), () => Math.round(r() * 9), () => (r() * 9.9e6).toExponential(1)];
      return { id: i, x: Math.cos(angle) * dist, y: Math.sin(angle) * dist * 0.62, text: String(kinds[i % 4]()), delay: r() * 1.6 };
    });
    const grids = Object.fromEntries(VERDICTS.map((name, k) => {
      const g = rng(101 + k * 37);
      const base = 0.15 + g() * 0.25;
      return [name, Array.from({ length: 81 }, (_, i) => (i >= 77 ? 0 : Math.min(1, Math.max(0.06, base + g() * 0.75 - 0.2 + Math.sin(i / (3 + k)) * 0.22))))];
    }));
    return { numbers, grids };
  }, []);
}

export default function Intro() {
  const navigate = useNavigate();
  const { numbers, grids } = useSequence();
  const [phase, setPhase] = useState(0);
  const [verdict, setVerdict] = useState(0);
  const [leaving, setLeaving] = useState(false);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getJSON('/api/analytics/overview').then(setStats).catch(() => {});
    const timers = [setTimeout(() => setPhase(p => Math.max(p, 1)), T_SCAN), setTimeout(() => setPhase(2), T_TITLE)];
    return () => timers.forEach(clearTimeout);
  }, []);

  useEffect(() => {
    if (phase !== 1) return undefined;
    const t = setInterval(() => setVerdict(v => Math.min(VERDICTS.length - 1, v + 1)), 1450);
    return () => clearInterval(t);
  }, [phase]);

  const enter = () => {
    if (leaving) return;
    setLeaving(true);
    setTimeout(() => navigate('/home'), 650);
  };

  useEffect(() => {
    const onKey = (e) => { if (e.key === 'Enter') (phase === 2 ? enter() : setPhase(2)); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  const name = VERDICTS[verdict];
  const color = phase === 0 ? '#2f5fd0' : CLASS_COLOR[name];
  const cells = grids[phase === 0 ? 'DDoS' : name];
  const safe = name === 'Benign';

  return (
    <div className="app-bg relative min-h-screen w-full overflow-hidden flex flex-col items-center justify-center select-none text-fg">
      <div className="absolute top-6 left-6 flex items-center gap-3 z-20">
        <BrandMark />
        <span className="font-display font-bold">NetVision</span>
      </div>

      {phase < 2 && (
        <button onClick={() => setPhase(2)} className="absolute top-6 right-6 z-30 flex items-center gap-2 text-sm text-muted nav-glass rounded-full px-4 py-2 hover:text-fg transition-colors">
          Skip intro<SkipForward className="h-3.5 w-3.5" />
        </button>
      )}

      <AnimatePresence mode="wait">
        {phase < 2 ? (
          <motion.div key="stage" exit={{ opacity: 0, scale: 0.9, filter: 'blur(8px)' }} transition={{ duration: 0.5 }} className="relative flex flex-col items-center">
            {/* raw numbers flying into the grid */}
            {phase === 0 && numbers.map(n => (
              <motion.span key={n.id} className="absolute left-1/2 top-[130px] font-mono text-xs text-chan-b pointer-events-none"
                initial={{ x: n.x, y: n.y, opacity: 0 }}
                animate={{ x: 0, y: 0, opacity: [0, 0.9, 0.9, 0], scale: [1, 1, 0.4] }}
                transition={{ duration: 1.5, delay: n.delay, ease: [0.5, 0, 0.2, 1] }}>
                {n.text}
              </motion.span>
            ))}

            {/* the 9 x 9 flow image */}
            <div className="relative p-3 rounded-3xl bg-white border border-white shadow-[0_40px_90px_-35px_rgba(47,95,208,0.55),0_2px_6px_rgba(19,32,58,0.06)]">
              <div className="grid grid-cols-9 gap-[3px] w-[234px] h-[234px]">
                {cells.map((v, i) => (
                  <motion.span key={i} className="rounded-[4px]"
                    initial={{ opacity: 0, scale: 0.2 }}
                    animate={{ opacity: 1, scale: 1, backgroundColor: v ? `color-mix(in srgb, ${color} ${Math.round(v * 100)}%, #eef2f8)` : '#e9eef5' }}
                    transition={{ opacity: { delay: 0.5 + i * 0.03 }, scale: { delay: 0.5 + i * 0.03, type: 'spring', stiffness: 300, damping: 18 }, backgroundColor: { duration: 0.5 } }} />
                ))}
              </div>
              {phase === 1 && (
                <motion.span key={verdict} className="absolute left-2 right-2 h-[3px] rounded-full pointer-events-none" style={{ background: color, boxShadow: `0 0 18px 3px ${color}` }}
                  initial={{ top: 10, opacity: 0 }} animate={{ top: [10, 248, 10], opacity: [0, 1, 0] }} transition={{ duration: 1.3, ease: 'easeInOut' }} />
              )}
            </div>

            <div className="h-24 mt-8 flex flex-col items-center">
              <AnimatePresence mode="wait">
                {phase === 0 ? (
                  <motion.div key="t0" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} className="text-center">
                    <p className="font-display text-2xl font-semibold">77 numbers describe one network flow</p>
                    <p className="text-sm text-muted mt-1.5">NetVision arranges them into a small colour image.</p>
                  </motion.div>
                ) : (
                  <motion.div key={name} initial={{ opacity: 0, scale: 0.85 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, y: -8 }} transition={{ type: 'spring', stiffness: 260, damping: 20 }} className="text-center">
                    <span className="inline-flex items-center gap-2.5 rounded-full px-5 py-2.5 border font-display text-xl font-bold" style={{ color, borderColor: color, background: `color-mix(in srgb, ${color} 10%, white)` }}>
                      {safe ? <ShieldCheck className="w-5 h-5" /> : <ShieldAlert className="w-5 h-5" />}{name}
                    </span>
                    <p className="text-sm text-muted mt-3">{safe ? 'Normal traffic, allowed through.' : 'Attack pattern recognised by DenseNet121.'}</p>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </motion.div>
        ) : (
          <motion.div key="title" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col items-center text-center px-4">
            <h1 className="font-display font-extrabold text-6xl sm:text-8xl md:text-9xl leading-none flex" aria-label="NetVision">
              {'NetVision'.split('').map((ch, i) => (
                <motion.span key={i} initial={{ y: 60, opacity: 0, filter: 'blur(10px)' }} animate={{ y: 0, opacity: 1, filter: 'blur(0px)' }} transition={{ delay: 0.1 + i * 0.06, duration: 0.6, ease: [0.16, 1, 0.3, 1] }}>{ch}</motion.span>
              ))}
            </h1>
            <motion.div className="rgb-line rounded-full mt-6" initial={{ width: 0 }} animate={{ width: 260 }} transition={{ delay: 0.75, duration: 0.7, ease: 'easeOut' }} />
            <motion.p initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 1 }} className="text-lg md:text-xl text-muted mt-6 max-w-xl">
              An intrusion detection system that sees network attacks as images.
            </motion.p>

            <motion.dl initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 1.25 }} className="flex flex-wrap justify-center gap-x-12 gap-y-4 mt-10">
              {[
                stats?.test_accuracy != null && { v: <CountUp value={stats.test_accuracy} decimals={2} suffix="%" />, l: 'test accuracy' },
                { v: <CountUp value={8} />, l: 'traffic classes' },
                { v: <CountUp value={stats?.features || 77} />, l: 'flow features' },
              ].filter(Boolean).map(s => (
                <div key={s.l}>
                  <dd className="font-display text-3xl md:text-4xl font-bold tabular-nums">{s.v}</dd>
                  <dt className="text-xs text-muted mt-1">{s.l}</dt>
                </div>
              ))}
            </motion.dl>

            <motion.button initial={{ opacity: 0, y: 14 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 1.6 }} whileHover={{ scale: 1.04 }} whileTap={{ scale: 0.97 }} onClick={enter}
              className="group mt-12 inline-flex items-center gap-3 rounded-full nav-active text-white font-semibold text-base pl-8 pr-3 py-3 shadow-[0_22px_50px_-18px_rgba(47,95,208,0.9)]">
              Enter platform
              <span className="w-9 h-9 rounded-full bg-white grid place-items-center text-fg transition-transform group-hover:translate-x-1"><ArrowRight className="h-4 w-4" /></span>
            </motion.button>
            <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 2 }} className="text-xs text-dim mt-5">or press Enter</motion.p>
          </motion.div>
        )}
      </AnimatePresence>

      {/* progress of the opening sequence */}
      {phase < 2 && (
        <div className="absolute bottom-10 left-1/2 -translate-x-1/2 w-56 h-1.5 bg-fg/10 rounded-full overflow-hidden">
          <motion.div className="h-full rgb-line" initial={{ width: 0 }} animate={{ width: '100%' }} transition={{ duration: T_TITLE / 1000, ease: 'linear' }} />
        </div>
      )}

      {/* white-out into the light home page */}
      <AnimatePresence>
        {leaving && (
          <motion.div className="fixed left-1/2 top-1/2 w-10 h-10 -ml-5 -mt-5 rounded-full bg-[#f5f7fb] z-50" initial={{ scale: 0 }} animate={{ scale: 90 }} transition={{ duration: 0.65, ease: [0.7, 0, 0.3, 1] }} />
        )}
      </AnimatePresence>
    </div>
  );
}
