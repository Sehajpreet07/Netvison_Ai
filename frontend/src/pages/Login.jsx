import React from 'react';
import { Mail, Lock } from 'lucide-react';
import { Link, useNavigate } from 'react-router-dom';

export default function Login() {
  const navigate = useNavigate();

  const handleLogin = (e) => {
    e.preventDefault();
    // Simulate login and go to dashboard
    navigate('/dashboard');
  };

  return (
    <div className="flex-1 flex items-center justify-end max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-20 relative">
      {/* Spacer for layout matching */}
      <div className="hidden md:block w-1/2"></div>
      
      <div className="w-full max-w-md bg-white p-8">
        <h2 className="text-2xl font-bold text-blue-600 mb-8">Login</h2>
        
        <form onSubmit={handleLogin} className="space-y-6">
          <div className="relative border border-slate-300 rounded flex items-center overflow-hidden">
            <div className="px-4 py-3 bg-slate-50 border-r border-slate-300">
              <Mail className="h-5 w-5 text-slate-500" />
            </div>
            <input 
              type="email" 
              placeholder="Email Address" 
              className="flex-1 px-4 py-3 outline-none focus:bg-slate-50"
              required 
            />
          </div>
          
          <div className="relative border border-slate-300 rounded flex items-center overflow-hidden">
            <div className="px-4 py-3 bg-slate-50 border-r border-slate-300">
              <Lock className="h-5 w-5 text-slate-500" />
            </div>
            <input 
              type="password" 
              placeholder="Enter password" 
              className="flex-1 px-4 py-3 outline-none focus:bg-slate-50"
              required 
            />
          </div>
          
          <button 
            type="submit" 
            className="w-full bg-[#007bff] hover:bg-blue-600 text-white font-medium py-3 rounded transition-colors"
          >
            Login
          </button>
        </form>

        <div className="mt-8">
          <p className="text-slate-500 text-sm">
            <span className="text-slate-400">—</span> Don't have an account?
          </p>
          <Link to="/register" className="text-[#17a2b8] hover:text-blue-500 font-medium">
            Register
          </Link>
        </div>
      </div>
    </div>
  );
}
