import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';
import { Activity, ShieldAlert, Network, Server, Globe2, MapPin } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { ComposableMap, Geographies, Geography, Marker } from "react-simple-maps";

const geoUrl = "https://unpkg.com/world-atlas@2.0.2/countries-110m.json";

const COLORS = ['#007bff', '#dc3545', '#ffc107', '#17a2b8', '#6610f2', '#e83e8c', '#28a745'];

const StatCard = ({ title, value, icon: Icon, delay }) => (
  <motion.div 
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.5, delay }}
    className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm flex items-center justify-between"
  >
    <div>
      <p className="text-slate-500 text-sm font-semibold mb-1">{title}</p>
      <h3 className="text-3xl font-bold text-slate-800 tracking-tight">{value}</h3>
    </div>
    <div className="p-4 bg-blue-50/50 rounded-xl border border-blue-100">
      <Icon className="w-8 h-8 text-blue-600" />
    </div>
  </motion.div>
);

export default function LiveDashboard() {
  const [trafficData, setTrafficData] = useState([]);
  const [distData, setDistData] = useState([]);
  const [stats, setStats] = useState({});
  const [attacks, setAttacks] = useState([]);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [trafficRes, distRes, statsRes, attacksRes] = await Promise.all([
          fetch(`http://${window.location.hostname}:8000/api/traffic-live`),
          fetch(`http://${window.location.hostname}:8000/api/attack-distribution`),
          fetch(`http://${window.location.hostname}:8000/api/stats`),
          fetch(`http://${window.location.hostname}:8000/api/attacks-live`)
        ]);
        
        const tData = await trafficRes.json();
        const dData = await distRes.json();
        const sData = await statsRes.json();
        const aData = await attacksRes.json();
        
        setTrafficData(tData);
        setDistData(dData);
        setStats(sData);
        
        // Append new attacks and keep only the last 10 for the feed
        // We'll use the last 5 for the map markers to avoid clutter
        setAttacks(prev => {
          const newAttacks = [...aData, ...prev];
          return newAttacks.slice(0, 10);
        });
      } catch (e) {
        console.error("Failed to fetch data:", e);
      }
    };
    
    fetchData();
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-8 max-w-7xl mx-auto w-full">
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="mb-8"
      >
        <h1 className="text-3xl font-bold mb-2 text-slate-800">Live <span className="text-blue-600">Monitoring System</span></h1>
        <p className="text-slate-500">Real-time threat monitoring and geographic traffic analysis.</p>
      </motion.div>

      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Flows Analysed" value={(stats.total_flows || 0).toLocaleString()} icon={Activity} delay={0.1} />
        <StatCard title="Threats Blocked" value={(stats.threats_blocked || 0).toLocaleString()} icon={ShieldAlert} delay={0.2} />
        <StatCard title="Active Connections" value={(stats.active_connections || 0).toLocaleString()} icon={Network} delay={0.3} />
        <StatCard title="Model Accuracy" value={`${stats.model_accuracy || 0}%`} icon={Server} delay={0.4} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Live Traffic Graph */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm lg:col-span-2"
        >
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-lg font-bold text-slate-700">Live Network Traffic</h3>
            <span className="flex items-center text-xs font-semibold text-blue-600 bg-blue-50 px-3 py-1 rounded-full border border-blue-100">
              <span className="w-2 h-2 rounded-full bg-blue-500 animate-pulse mr-2"></span>
              LIVE
            </span>
          </div>
          <div className="h-[350px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trafficData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorPackets" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#007bff" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#007bff" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" vertical={false} />
                <XAxis dataKey="time" stroke="#64748b" fontSize={12} tickMargin={10} />
                <YAxis stroke="#64748b" fontSize={12} tickFormatter={(val) => `${val/1000}k`} />
                <RechartsTooltip 
                  contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', color: '#1e293b' }}
                  itemStyle={{ color: '#007bff', fontWeight: 'bold' }}
                />
                <Area type="monotone" dataKey="packets" stroke="#007bff" strokeWidth={3} fillOpacity={1} fill="url(#colorPackets)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Attack Distribution */}
        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.5 }}
          className="bg-white rounded-lg p-6 border border-slate-200 shadow-sm"
        >
          <h3 className="text-lg font-bold text-slate-700 mb-2">Threat Distribution</h3>
          <p className="text-slate-500 text-xs mb-6">Simulated current attack vectors</p>
          <div className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={distData}
                  cx="50%"
                  cy="50%"
                  innerRadius={80}
                  outerRadius={110}
                  paddingAngle={5}
                  dataKey="value"
                  stroke="none"
                >
                  {distData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <RechartsTooltip 
                  contentStyle={{ backgroundColor: '#ffffff', borderColor: '#e2e8f0', borderRadius: '8px', color: '#1e293b' }}
                  formatter={(value) => <span className="font-semibold">{value}%</span>}
                />
                <Legend verticalAlign="bottom" height={36} iconType="circle" wrapperStyle={{ fontSize: '12px', color: '#475569' }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
      </div>

      {/* Row 3: Live Threat Feed & Map */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Threat Feed */}
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.7 }}
          className="bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden lg:col-span-2"
        >
          <div className="p-6 border-b border-slate-100 flex justify-between items-center bg-slate-50">
            <div className="flex items-center space-x-2">
              <Globe2 className="w-5 h-5 text-blue-500" />
              <h3 className="text-lg font-bold text-slate-700">Live Global Threat Feed</h3>
            </div>
            <span className="flex items-center text-xs font-semibold text-red-600 bg-red-50 px-3 py-1 rounded-full border border-red-100">
              <span className="w-2 h-2 rounded-full bg-red-500 animate-pulse mr-2"></span>
              GeoIP Tracking Active
            </span>
          </div>
          
          <div className="overflow-x-auto h-[400px]">
            <table className="w-full text-left text-sm relative">
              <thead className="bg-white text-slate-500 border-b border-slate-200 sticky top-0 z-10 shadow-sm">
                <tr>
                  <th className="px-6 py-4 font-semibold">Time</th>
                  <th className="px-6 py-4 font-semibold">Country</th>
                  <th className="px-6 py-4 font-semibold">Source IP</th>
                  <th className="px-6 py-4 font-semibold">Attack Type</th>
                  <th className="px-6 py-4 font-semibold">Severity</th>
                </tr>
              </thead>
              <tbody>
                <AnimatePresence>
                  {attacks.length === 0 ? (
                    <tr>
                      <td colSpan="5" className="px-6 py-8 text-center text-slate-400">Waiting for attack data...</td>
                    </tr>
                  ) : (
                    attacks.map((attack) => (
                      <motion.tr 
                        key={attack.id}
                        initial={{ opacity: 0, backgroundColor: '#fef2f2' }}
                        animate={{ opacity: 1, backgroundColor: '#ffffff' }}
                        exit={{ opacity: 0 }}
                        transition={{ duration: 0.5 }}
                        className="border-b border-slate-100 hover:bg-slate-50"
                      >
                        <td className="px-6 py-4 text-slate-500 whitespace-nowrap">{attack.timestamp}</td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className="text-lg mr-2">{attack.flag}</span>
                          <span className="font-medium text-slate-700">{attack.country}</span>
                        </td>
                        <td className="px-6 py-4 font-mono text-xs text-slate-500">{attack.ip}</td>
                        <td className="px-6 py-4">
                          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                            {attack.type}
                          </span>
                        </td>
                        <td className="px-6 py-4">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                            attack.severity === 'Critical' ? 'bg-red-100 text-red-800' :
                            attack.severity === 'High' ? 'bg-orange-100 text-orange-800' :
                            'bg-yellow-100 text-yellow-800'
                          }`}>
                            {attack.severity}
                          </span>
                        </td>
                      </motion.tr>
                    ))
                  )}
                </AnimatePresence>
              </tbody>
            </table>
          </div>
        </motion.div>

        {/* Global Attack Map */}
        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.8 }}
          className="bg-white rounded-lg border border-slate-200 shadow-sm overflow-hidden flex flex-col"
        >
          <div className="p-6 border-b border-slate-100 flex items-center space-x-2 bg-slate-50">
            <MapPin className="w-5 h-5 text-red-500" />
            <h3 className="text-lg font-bold text-slate-700">Attack Map</h3>
          </div>
          <div className="flex-1 bg-[#e0f2fe] flex items-center justify-center p-4 relative overflow-hidden h-[400px]">
            <ComposableMap projection="geoMercator" projectionConfig={{ scale: 120 }}>
              <Geographies geography={geoUrl}>
                {({ geographies }) =>
                  geographies.map((geo) => (
                    <Geography 
                      key={geo.rsmKey} 
                      geography={geo} 
                      fill="#ffffff" 
                      stroke="#cbd5e1"
                      strokeWidth={0.5}
                      style={{
                        default: { outline: "none" },
                        hover: { fill: "#f1f5f9", outline: "none" },
                        pressed: { outline: "none" },
                      }}
                    />
                  ))
                }
              </Geographies>
              
              {/* Render markers for recent attacks */}
              {attacks.slice(0, 5).map((attack) => (
                <Marker key={attack.id} coordinates={attack.coordinates}>
                  <motion.circle
                    initial={{ r: 0, opacity: 1 }}
                    animate={{ r: 15, opacity: 0 }}
                    transition={{ duration: 1.5, repeat: Infinity }}
                    fill="#ef4444"
                  />
                  <circle r={3} fill="#dc2626" />
                </Marker>
              ))}
            </ComposableMap>
            
            <div className="absolute bottom-4 left-4 bg-white/90 backdrop-blur px-3 py-2 rounded-lg shadow-sm border border-slate-200 text-xs font-semibold text-slate-600 flex flex-col gap-1">
               <span className="flex items-center"><span className="w-2 h-2 rounded-full bg-red-500 animate-pulse mr-2"></span> Incoming Threat</span>
            </div>
          </div>
        </motion.div>
      </div>

    </div>
  );
}
