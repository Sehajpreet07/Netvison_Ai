import React from 'react';
import { Link } from 'react-router-dom';

export default function Home() {
  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 flex-1 flex items-center bg-white">
      <div className="grid grid-cols-1 md:grid-cols-2 gap-12 items-center w-full">
        {/* Left Image */}
        <div className="flex justify-center md:justify-start">
          <div className="w-full max-w-lg rounded-xl overflow-hidden shadow-lg border-2 border-slate-900 bg-black h-64 flex items-center justify-center relative">
            <div className="absolute inset-0 opacity-40 flex flex-wrap text-green-500 font-mono text-xs p-2 overflow-hidden leading-none break-all" style={{wordBreak: "break-all"}}>
              {Array(40).fill("0110100001100101011011000110110001101111001000000111011101101111011100100110110001100100").join("")}
            </div>
            <div className="relative z-10 w-40 h-40 rounded-full border-8 border-black bg-black/40 backdrop-blur-sm flex items-center justify-center shadow-2xl">
               <span className="text-green-400 font-mono text-3xl font-bold tracking-widest">threat</span>
            </div>
          </div>
        </div>

        {/* Right Content */}
        <div className="flex flex-col">
          <h1 className="text-[2.75rem] font-medium text-[#1e293b] mb-4 leading-tight">What is Intrusion Detection System?</h1>
          <p className="text-slate-600 mb-8 text-sm leading-relaxed max-w-xl">
            An Intrusion Detection System (IDS) is a monitoring system that detects suspicious activities and generates alerts when they are detected. Based upon these alerts, a security operations center (SOC) analyst or incident responder can investigate the issue and take the appropriate action to remediate the threat.
          </p>
          <div className="flex space-x-4">
            <Link to="/login" className="bg-[#007bff] hover:bg-blue-600 text-white px-8 py-2.5 rounded text-sm font-semibold">
              Register
            </Link>
            <Link to="/login" className="bg-[#007bff] hover:bg-blue-600 text-white px-8 py-2.5 rounded text-sm font-semibold">
              Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
