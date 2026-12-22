import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { motion, AnimatePresence, MotionConfig } from 'framer-motion';
import { Menu, X } from 'lucide-react';

import Home from './pages/Home';
import Login from './pages/Login';
import Predictor from './pages/Predictor';
import LiveDashboard from './pages/LiveDashboard';
import About from './pages/About';
import Intro from './pages/Intro';
import Analytics from './pages/Analytics';
import Demo from './pages/Demo';
import BrandMark from './ui/BrandMark';

const NAV = [
  { to: '/home', label: 'Home' },
  { to: '/about', label: 'About us' },
  { to: '/demo', label: 'Demo' },
  { to: '/predict', label: 'Predict' },
  { to: '/dashboard', label: 'Dashboard' },
  { to: '/analytics', label: 'Analytics' },
  { to: '/login', label: 'Login' },
];

const Navbar = () => {
  const location = useLocation();
  const [open, setOpen] = useState(false);
  useEffect(() => setOpen(false), [location.pathname]);

  // Hide Navbar on Intro splash screen
  if (location.pathname === '/') return null;

  return (
    <nav className="sticky top-3 z-50 mx-3 sm:mx-6 mt-3 rounded-2xl nav-glass">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <Link to="/home" className="flex items-center gap-3">
            <BrandMark />
            <span className="font-display text-lg font-bold text-fg">NetVision</span>
            <span className="hidden sm:inline text-xs text-muted border-l border-line pl-3">Intrusion Detection System</span>
          </Link>

          <div className="hidden md:flex items-center gap-1 text-sm">
            {NAV.map(({ to, label }) => {
              const active = location.pathname === to;
              return (
                <Link key={to} to={to} className={`relative px-3.5 py-2 rounded-xl font-medium transition-colors ${active ? 'text-white' : 'text-muted hover:text-fg'}`}>
                  {active && (
                    <motion.span layoutId="nav-pill" className="absolute inset-0 rounded-xl nav-active" transition={{ type: 'spring', stiffness: 420, damping: 34 }} />
                  )}
                  <span className="relative">{label}</span>
                </Link>
              );
            })}
          </div>

          <button className="md:hidden p-2 text-muted hover:text-fg" onClick={() => setOpen(o => !o)} aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open}>
            {open ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      <AnimatePresence>
        {open && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="md:hidden overflow-hidden border-t border-line">
            <div className="px-4 py-3 flex flex-col">
              {NAV.map(({ to, label }) => (
                <Link key={to} to={to} className={`px-3 py-2.5 rounded-lg text-sm ${location.pathname === to ? 'bg-raised text-fg' : 'text-muted'}`}>{label}</Link>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </nav>
  );
};

const Footer = () => {
  const location = useLocation();

  // Hide Footer on Intro splash screen
  if (location.pathname === '/') return null;

  return (
    <footer className="band-luxe text-[#b7c2d4] pb-16 mt-16">
      <div className="rgb-line mb-12" />
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-10">
          <div className="md:col-span-2">
            <div className="flex items-center gap-3 mb-4">
              <BrandMark size={18} />
              <h3 className="text-white font-semibold">About us</h3>
            </div>
            <p className="text-sm max-w-md leading-relaxed">
              We are a team of 5 second-year computer engineering students at Amity University Punjab. Led by Sehajpreet Singh, we are driven by a passion to innovate and have combined our skills to build this Intrusion Detection System.
            </p>
          </div>
          <div>
            <h3 className="text-white font-semibold mb-4">Important links</h3>
            <ul className="space-y-2 text-sm">
              <li><a href="#" className="hover:text-white transition-colors">Terms & conditions</a></li>
              <li><a href="#" className="hover:text-white transition-colors">About licences</a></li>
              <li><a href="#" className="hover:text-white transition-colors">Help & support</a></li>
            </ul>
          </div>
        </div>
        <div className="border-t border-white/15 mt-10 pt-6 text-sm text-[#8d9ab0] flex flex-col sm:flex-row justify-between gap-2">
          <p>© 2026 NetVision, Amity University Punjab</p>
          <p>Powered by <span className="text-white font-semibold">#Quantam Coders</span></p>
        </div>
      </div>
    </footer>
  );
};

function AppContent() {
  const location = useLocation();
  useEffect(() => { window.scrollTo(0, 0); }, [location.pathname]);

  return (
    <div className="flex flex-col min-h-screen app-bg">
      <Navbar />
      <main className="flex-1 flex flex-col">
        <AnimatePresence mode="wait">
          <motion.div
            key={location.pathname}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.25, ease: 'easeOut' }}
            className="flex-1 flex flex-col"
          >
            <Routes location={location}>
              <Route path="/" element={<Intro />} />
              <Route path="/home" element={<Home />} />
              <Route path="/login" element={<Login />} />
              <Route path="/predict" element={<Predictor />} />
              <Route path="/dashboard" element={<LiveDashboard />} />
              <Route path="/about" element={<About />} />
              <Route path="/analytics" element={<Analytics />} />
              <Route path="/demo" element={<Demo />} />
            </Routes>
          </motion.div>
        </AnimatePresence>
      </main>
      <Footer />

      {/* Floating team badge (hidden on the intro page) */}
      {location.pathname === '/home' && (
        <div className="fixed bottom-5 right-5 z-40 nav-glass text-muted px-4 py-2.5 rounded-full flex items-center gap-2.5 text-xs font-medium backdrop-blur">
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-chan-g opacity-60"></span>
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-chan-g"></span>
          </span>
          <span>Made by Team <span className="text-fg font-bold">#Quantam Coders</span></span>
        </div>
      )}
    </div>
  );
}

function App() {
  return (
    <MotionConfig reducedMotion="user">
      <Router basename={import.meta.env.BASE_URL}>
        <AppContent />
      </Router>
    </MotionConfig>
  );
}
export default App;
