import React from 'react';
import { Mail, Lock, LogIn } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import FlowGrid from '../ui/FlowGrid';

export default function Login() {
  const navigate = useNavigate();

  const handleLogin = (e) => {
    e.preventDefault();
    // Simulate login and go to dashboard
    navigate('/dashboard');
  };

  return (
    <div className="flex-1 flex items-center max-w-6xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-16">
      <div className="panel-ink w-full grid grid-cols-1 md:grid-cols-2 overflow-hidden">
        {/* Left: visual */}
        <div className="hidden md:flex flex-col justify-between p-10 bg-ink bg-console-grid border-r-[1.5px] border-fg relative overflow-hidden">
          <div className="relative">
            <h2 className="font-display text-3xl font-bold leading-tight mb-3">Welcome back</h2>
            <p className="text-muted max-w-xs">Sign in to open the live monitoring dashboard.</p>
          </div>
          <div className="relative flex justify-center py-8">
            <div className="relative panel-ink p-3 -rotate-2">
              <span className="tape" />
              <FlowGrid name="PortScan" size={200} gap={3} />
            </div>
          </div>
          <p className="relative text-xs text-dim">NetVision, Amity University Punjab</p>
        </div>

        {/* Right: form */}
        <div className="p-8 md:p-12">
          <h1 className="font-display text-2xl font-bold mb-1">Login</h1>
          <p className="text-sm text-muted mb-8">Demo login: any email and password will open the dashboard.</p>

          <form onSubmit={handleLogin} className="space-y-5">
            <label className="block">
              <span className="text-sm text-muted">Email address</span>
              <div className="relative mt-2">
                <Mail className="w-4 h-4 text-dim absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input type="email" placeholder="you@example.com" className="field pl-10" required />
              </div>
            </label>

            <label className="block">
              <span className="text-sm text-muted">Password</span>
              <div className="relative mt-2">
                <Lock className="w-4 h-4 text-dim absolute left-3.5 top-1/2 -translate-y-1/2" />
                <input type="password" placeholder="Enter password" className="field pl-10" required />
              </div>
            </label>

            <button type="submit" className="btn-primary w-full py-3">
              <LogIn className="w-4 h-4" />Login
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
