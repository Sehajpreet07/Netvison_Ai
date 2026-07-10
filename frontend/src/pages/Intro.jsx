import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Shield, Cpu, Image as ImageIcon, Binary, ArrowRight, SkipForward } from 'lucide-react';

export default function Intro() {
  const navigate = useNavigate();
  const [phase, setPhase] = useState(0);
  const [mousePos, setMousePos] = useState({ x: 0, y: 0 });

  // Track mouse coordinates for interactive glow follower
  useEffect(() => {
    const handleMouseMove = (e) => {
      setMousePos({ x: e.clientX, y: e.clientY });
    };
    window.addEventListener('mousemove', handleMouseMove);
    return () => window.removeEventListener('mousemove', handleMouseMove);
  }, []);

  // Timer controls for the theatrical sequence (Total 30s)
  useEffect(() => {
    const timers = [
      setTimeout(() => setPhase(1), 7000),   // Phase 1: Project Title (7s)
      setTimeout(() => setPhase(2), 14000),  // Phase 2: Tech Spotlight (14s)
      setTimeout(() => setPhase(3), 22000),  // Phase 3: Team Reveal & Launch (22s)
    ];
    return () => timers.forEach(clearTimeout);
  }, []);

  // Generate bubble list for floating background
  const bubbles = Array.from({ length: 25 }).map((_, i) => ({
    id: i,
    size: Math.random() * 50 + 20,
    left: Math.random() * 100,
    delay: Math.random() * 6,
    duration: Math.random() * 10 + 10,
  }));

  const skipIntro = () => setPhase(3);

  return (
    <div className="relative min-h-screen w-full bg-[#070b14] overflow-hidden flex flex-col items-center justify-center font-sans select-none text-white">
      
      {/* Dynamic Cursor Follower */}
      <div 
        className="pointer-events-none fixed -translate-x-1/2 -translate-y-1/2 rounded-full blur-[130px] bg-gradient-to-r from-blue-500/10 to-indigo-500/10 transition-all duration-300 ease-out z-10 hidden md:block"
        style={{
          left: `${mousePos.x}px`,
          top: `${mousePos.y}px`,
          width: '600px',
          height: '600px',
        }}
      />

      {/* Grid Pattern Overlay */}
      <div className="absolute inset-0 bg-[linear-gradient(rgba(255,255,255,0.01)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.01)_1px,transparent_1px)] bg-[size:40px_40px] pointer-events-none z-0" />

      {/* Floating Bubbles */}
      <div className="absolute inset-0 z-0 overflow-hidden pointer-events-none">
        {bubbles.map((bubble) => (
          <div
            key={bubble.id}
            className="absolute bottom-0 rounded-full bg-gradient-to-t from-blue-500/5 to-emerald-500/5 border border-white/5 animate-rise"
            style={{
              left: `${bubble.left}%`,
              width: `${bubble.size}px`,
              height: `${bubble.size}px`,
              animationDelay: `${bubble.delay}s`,
              animationDuration: `${bubble.duration}s`,
            }}
          />
        ))}
      </div>

      {/* Skip Button */}
      {phase < 3 && (
        <button 
          onClick={skipIntro}
          className="absolute top-6 right-6 z-50 flex items-center space-x-2 text-xs text-slate-500 hover:text-slate-300 border border-slate-800 hover:border-slate-700 bg-slate-900/40 backdrop-blur-sm rounded-full px-4 py-2 transition-all cursor-pointer group"
        >
          <span>Skip Intro</span>
          <SkipForward className="h-3.5 w-3.5 group-hover:translate-x-0.5 transition-transform" />
        </button>
      )}

      {/* Theatrical Phases Content Container */}
      <div className="z-10 text-center px-4 max-w-5xl flex flex-col items-center justify-center w-full min-h-[400px]">
        <AnimatePresence mode="wait">
          
          {/* PHASE 0: Security Scan Initialization (0s - 7s) */}
          {phase === 0 && (
            <motion.div
              key="phase-0"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.8 }}
              className="flex flex-col items-center max-w-md"
            >
              {/* Pulsing Radar Circle */}
              <div className="relative flex items-center justify-center w-32 h-32 mb-8">
                <div className="absolute inset-0 rounded-full border border-emerald-500/30 animate-ping" />
                <div className="absolute w-24 h-24 rounded-full border border-emerald-500/40 animate-pulse" />
                <div className="w-16 h-16 rounded-full bg-emerald-500/10 border border-emerald-500/60 flex items-center justify-center">
                  <Binary className="h-8 w-8 text-emerald-400 animate-spin" style={{ animationDuration: '6s' }} />
                </div>
              </div>
              <h2 className="text-xs font-mono tracking-[0.4em] text-emerald-400 uppercase mb-3">
                System Initializing
              </h2>
              <div className="w-64 h-1.5 bg-slate-900 border border-slate-800 rounded-full overflow-hidden mb-4">
                <div className="h-full bg-emerald-500 rounded-full animate-progress" style={{ animationDuration: '7s' }} />
              </div>
              <p className="text-xs font-mono text-slate-500 animate-pulse">
                Decrypting network features, packing channels, structuring convolution networks...
              </p>
            </motion.div>
          )}

          {/* PHASE 1: Project Title Announcement (7s - 14s) */}
          {phase === 1 && (
            <motion.div
              key="phase-1"
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -30 }}
              transition={{ duration: 0.8 }}
              className="flex flex-col items-center"
            >
              <div className="bg-blue-500/10 border border-blue-500/20 p-4.5 rounded-3xl mb-6 shadow-[0_0_50px_rgba(59,130,246,0.15)]">
                <Shield className="h-16 w-16 text-blue-400 animate-pulse" />
              </div>
              <h2 className="text-xs font-semibold tracking-[0.3em] text-blue-400 uppercase mb-3">
                Department of Computer Engineering
              </h2>
              <h1 className="text-4xl md:text-6xl font-extrabold text-white tracking-tight leading-tight max-w-3xl">
                Network Attack Visualization & Classification Platform
              </h1>
              <p className="text-slate-400 mt-6 text-sm tracking-[0.1em] max-w-xl">
                A Deep Learning methodology mapping multi-dimensional tabular network logs into colored spatial matrices.
              </p>
            </motion.div>
          )}

          {/* PHASE 2: Core Methodology Spotlight (14s - 22s) */}
          {phase === 2 && (
            <motion.div
              key="phase-2"
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 1.05 }}
              transition={{ duration: 0.8 }}
              className="flex flex-col items-center w-full"
            >
              <h2 className="text-xs font-semibold tracking-[0.3em] text-indigo-400 uppercase mb-10">
                Visualizing Security Through AI
              </h2>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-8 w-full max-w-4xl">
                {/* Step 1 */}
                <div className="bg-slate-950/55 border border-slate-800/80 p-6 rounded-2xl flex flex-col items-center">
                  <div className="w-12 h-12 bg-blue-500/10 rounded-xl flex items-center justify-center mb-4 border border-blue-500/20">
                    <Binary className="h-6 w-6 text-blue-400" />
                  </div>
                  <h3 className="font-bold text-sm text-white mb-2">Tabular Logs</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    Extracts 78 statistical network flow characteristics from CICIDS2017.
                  </p>
                </div>

                {/* Step 2 */}
                <div className="bg-slate-950/55 border border-slate-800/80 p-6 rounded-2xl flex flex-col items-center relative">
                  {/* Arrow indicator */}
                  <div className="hidden md:block absolute -right-6 top-1/2 -translate-y-1/2 text-indigo-500/40 text-xl font-bold">&gt;&gt;</div>
                  <div className="hidden md:block absolute -left-6 top-1/2 -translate-y-1/2 text-indigo-500/40 text-xl font-bold">&gt;&gt;</div>
                  
                  <div className="w-12 h-12 bg-indigo-500/10 rounded-xl flex items-center justify-center mb-4 border border-indigo-500/20">
                    <ImageIcon className="h-6 w-6 text-indigo-400" />
                  </div>
                  <h3 className="font-bold text-sm text-white mb-2">2D RGB Stacking</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    Pads, splits into R, G, B grids and scales to 224x224 RGB matrices.
                  </p>
                </div>

                {/* Step 3 */}
                <div className="bg-slate-950/55 border border-slate-800/80 p-6 rounded-2xl flex flex-col items-center">
                  <div className="w-12 h-12 bg-emerald-500/10 rounded-xl flex items-center justify-center mb-4 border border-emerald-500/20">
                    <Cpu className="h-6 w-6 text-emerald-400" />
                  </div>
                  <h3 className="font-bold text-sm text-white mb-2">DenseNet121 CNN</h3>
                  <p className="text-xs text-slate-400 leading-relaxed">
                    Processes visual traffic patterns for multi-class classification.
                  </p>
                </div>
              </div>

              <p className="text-xs text-slate-500 mt-10 font-mono">
                Leverages deep spatial convolutions to catch zero-day exploits.
              </p>
            </motion.div>
          )}

          {/* PHASE 3: Team Reveal & Final Interface Unlock (22s onwards) */}
          {phase === 3 && (
            <motion.div
              key="phase-3"
              initial={{ opacity: 0, y: 40 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ type: 'spring', stiffness: 50, damping: 15 }}
              className="flex flex-col items-center w-full"
            >
              <h2 className="text-xs font-semibold tracking-[0.4em] text-blue-400 uppercase mb-4">
                System Interface Unlocked
              </h2>
              
              <h3 className="text-sm font-medium text-slate-500 tracking-widest uppercase mb-1">
                Developed & Engineered By
              </h3>
              
              <h1 className="text-5xl md:text-8xl font-black tracking-wider text-transparent bg-clip-text bg-gradient-to-r from-blue-400 via-indigo-400 to-emerald-400 drop-shadow-[0_0_35px_rgba(99,102,241,0.3)] animate-pulse mb-3">
                #Quantam Coders
              </h1>
              
              <p className="text-slate-400 text-sm tracking-[0.25em] uppercase font-semibold mb-12">
                Amity University Punjab
              </p>

              {/* Launcher Button */}
              <motion.button
                onClick={() => navigate('/about')}
                whileHover={{ scale: 1.05, boxShadow: '0 0 30px rgba(59, 130, 246, 0.6)' }}
                whileTap={{ scale: 0.95 }}
                className="bg-gradient-to-r from-blue-500 to-indigo-600 text-white px-12 py-5 rounded-full font-bold shadow-lg flex items-center space-x-4 group cursor-pointer text-sm tracking-widest uppercase"
              >
                <span>Initialize Platform</span>
                <ArrowRight className="h-5 w-5 group-hover:translate-x-2 transition-transform" />
              </motion.button>
            </motion.div>
          )}

        </AnimatePresence>
      </div>

      {/* Progress timeline footer for the 30 seconds */}
      {phase < 3 && (
        <div className="absolute bottom-16 left-1/2 -translate-x-1/2 flex flex-col items-center space-y-3 z-20">
          <div className="w-56 h-1 bg-slate-900 border border-slate-800 rounded-full overflow-hidden">
            <div className="h-full bg-gradient-to-r from-blue-500 to-indigo-500 rounded-full animate-progress" style={{ animationDuration: '22s' }} />
          </div>
          <span className="text-[10px] font-mono text-slate-500 uppercase tracking-widest">
            Compiling Project Story ({phase === 0 ? "Securing API" : phase === 1 ? "Plotting Title" : "Structuring Models"})
          </span>
        </div>
      )}
    </div>
  );
}
