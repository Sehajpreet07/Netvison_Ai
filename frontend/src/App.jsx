import React from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Shield } from 'lucide-react';

import Home from './pages/Home';
import Login from './pages/Login';
import Predictor from './pages/Predictor';
import LiveDashboard from './pages/LiveDashboard';
import About from './pages/About';
import Intro from './pages/Intro';

const Navbar = () => {
  const location = useLocation();
  const isActive = (path) => location.pathname === path;

  // Hide Navbar on Intro splash screen
  if (location.pathname === '/') return null;

  return (
    <nav className="bg-white border-b border-slate-200 shadow-sm sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between h-16">
          <div className="flex items-center">
            <Link to="/home" className="flex items-center space-x-2">
              <Shield className="h-8 w-8 text-green-500" />
              <span className="hidden md:inline text-xl font-bold text-blue-600">Intrusion Detection System</span>
            </Link>
          </div>
          
          <div className="flex items-center space-x-3 sm:space-x-6 text-xs sm:text-sm">
            <Link to="/home" className={`${isActive('/home') ? 'bg-[#3b82f6] text-white' : 'text-slate-700 hover:text-blue-600'} px-3 sm:px-5 py-2 rounded-full font-medium`}>Home</Link>
            <Link to="/about" className={`${isActive('/about') ? 'text-blue-600 font-semibold' : 'text-slate-700 hover:text-blue-600'}`}>AboutUs</Link>
            <Link to="/predict" className={`${isActive('/predict') ? 'text-blue-600 font-semibold' : 'text-slate-700 hover:text-blue-600'}`}>Predict</Link>
            <Link to="/dashboard" className={`${isActive('/dashboard') ? 'text-blue-600 font-semibold' : 'text-slate-700 hover:text-blue-600'}`}>Dashboard</Link>
            <Link to="/login" className={`${isActive('/login') ? 'text-blue-600 font-semibold' : 'text-slate-700 hover:text-blue-600'}`}>Login</Link>
          </div>
        </div>
      </div>
    </nav>
  );
};

const Footer = () => {
  const location = useLocation();

  // Hide Footer on Intro splash screen
  if (location.pathname === '/') return null;

  return (
    <footer className="bg-[#111827] text-slate-300 py-12 mt-auto">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div>
            <h3 className="text-white font-semibold mb-4">About Us</h3>
            <p className="text-sm text-slate-400 max-w-sm">
              We are a team of 5 second-year computer engineering students at Amity University Punjab. Led by Sehajpreet Singh, we are driven by a passion to innovate and have combined our skills to build this Intrusion Detection System.
            </p>
          </div>
          <div>
            <h3 className="text-white font-semibold mb-4">Important Links</h3>
            <ul className="space-y-2 text-sm text-slate-400">
              <li><a href="#" className="hover:text-white transition-colors">&gt; Terms & Conditions</a></li>
              <li><a href="#" className="hover:text-white transition-colors">&gt; About Licences</a></li>
              <li><a href="#" className="hover:text-white transition-colors">&gt; Help & Support</a></li>
            </ul>
          </div>
        </div>
        <div className="border-t border-slate-800 mt-8 pt-8 text-center text-sm text-slate-500">
          <p>© All the best | Powered by <span className="text-blue-400 font-semibold">#Quantam Coders</span></p>
        </div>
      </div>
    </footer>
  );
};

function AppContent() {
  const location = useLocation();

  return (
    <div className="flex flex-col min-h-screen bg-slate-50">
      <Navbar />
      <main className="flex-1 flex flex-col">
        <Routes>
          <Route path="/" element={<Intro />} />
          <Route path="/home" element={<Home />} />
          <Route path="/login" element={<Login />} />
          <Route path="/predict" element={<Predictor />} />
          <Route path="/dashboard" element={<LiveDashboard />} />
          <Route path="/about" element={<About />} />
        </Routes>
      </main>
      <Footer />
      
      {/* Floating Team Badge with Pulse Animation (Hidden on Intro Page) */}
      {location.pathname !== '/' && (
        <div className="fixed bottom-6 right-6 z-50 bg-[#111827] border border-slate-800 text-slate-300 px-4 py-2.5 rounded-full shadow-2xl flex items-center space-x-2.5 text-xs font-medium hover:text-white transition-all cursor-default group hover:border-blue-500/50">
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-blue-500"></span>
          </span>
          <span>Made by Team <span className="text-blue-450 font-bold group-hover:text-blue-300">#Quantam Coders</span></span>
        </div>
      )}
    </div>
  );
}

function App() {
  return (
    <Router basename={import.meta.env.BASE_URL}>
      <AppContent />
    </Router>
  );
}
export default App;
