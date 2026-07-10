import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell, Legend } from 'recharts';
import { Activity, ShieldAlert, Network, Server } from 'lucide-react';
import { motion } from 'framer-motion';

const COLORS = ['#00D4AA', '#FF6B6B', '#FBBF24', '#60A5FA', '#A78BFA', '#F472B6', '#34D399'];

const StatCard = ({ title, value, icon: Icon, delay }) => (
  <motion.div 
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.5, delay }}
    className="glass-card p-6 flex items-center justify-between"
  >
    <div>
      <p className="text-slate-400 text-sm font-medium mb-1">{title}</p>
      <h3 className="text-3xl font-bold text-gradient">{value}</h3>
    </div>
    <div className="p-4 bg-slate-800/50 rounded-full border border-slate-700/50">
      <Icon className="w-8 h-8 text-brand-primary" />
    </div>
  </motion.div>
);

export default function Dashboard() {
  const [trafficData, setTrafficData] = useState([]);
  const [distData, setDistData] = useState([]);
  const [stats, setStats] = useState({});

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [trafficRes, distRes, statsRes] = await Promise.all([
          fetch(`http://${window.location.hostname}:8000/api/traffic-live`),
          fetch(`http://${window.location.hostname}:8000/api/attack-distribution`),
          fetch(`http://${window.location.hostname}:8000/api/stats`)
        ]);
        
        const tData = await trafficRes.json();
        const dData = await distRes.json();
        const sData = await statsRes.json();
        
        setTrafficData(tData);
        setDistData(dData);
        setStats(sData);
      } catch (e) {
        console.error("Failed to fetch data:", e);
      }
    };
    
    fetchData();
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-8">
      <motion.div 
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="mb-8"
      >
        <h1 className="text-4xl font-bold mb-2">Network <span className="text-gradient">Intelligence</span></h1>
        <p className="text-slate-400">Real-time threat monitoring and traffic analysis.</p>
      </motion.div>

      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Flows Analysed" value={(stats.total_flows || 0).toLocaleString()} icon={Activity} delay={0.1} />
        <StatCard title="Threats Blocked" value={(stats.threats_blocked || 0).toLocaleString()} icon={ShieldAlert} delay={0.2} />
        <StatCard title="Active Connections" value={(stats.active_connections || 0).toLocaleString()} icon={Network} delay={0.3} />
        <StatCard title="Model Accuracy" value={`${stats.model_accuracy || 0}%`} icon={Server} delay={0.4} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Live Traffic Graph */}
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.6, delay: 0.3 }}
          className="glass-card p-6 lg:col-span-2"
        >
          <div className="flex justify-between items-center mb-6">
            <h3 className="text-xl font-bold">Live Network Traffic</h3>
            <span className="flex items-center text-xs font-semibold text-brand-primary bg-brand-primary/10 px-3 py-1 rounded-full">
              <span className="w-2 h-2 rounded-full bg-brand-primary animate-pulse mr-2"></span>
              LIVE
            </span>
          </div>
          <div className="h-[350px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trafficData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorPackets" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00D4AA" stopOpacity={0.8}/>
                    <stop offset="95%" stopColor="#00D4AA" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
                <XAxis dataKey="time" stroke="#64748b" fontSize={12} tickMargin={10} />
                <YAxis stroke="#64748b" fontSize={12} tickFormatter={(val) => `${val/1000}k`} />
                <Tooltip 
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '8px' }}
                  itemStyle={{ color: '#00D4AA' }}
                />
                <Area type="monotone" dataKey="packets" stroke="#00D4AA" strokeWidth={3} fillOpacity={1} fill="url(#colorPackets)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Attack Distribution */}
        <motion.div 
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.6, delay: 0.5 }}
          className="glass-card p-6"
        >
          <h3 className="text-xl font-bold mb-2">Threat Distribution</h3>
          <p className="text-slate-400 text-sm mb-6">Simulated current attack vectors</p>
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
                <Tooltip 
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#1e293b', borderRadius: '8px', color: '#fff' }}
                  formatter={(value) => `${value}%`}
                />
                <Legend verticalAlign="bottom" height={36} iconType="circle" />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
