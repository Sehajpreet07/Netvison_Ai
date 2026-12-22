import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip as RechartsTooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Activity, ShieldAlert, Network, Server, Globe2, MapPin } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { ComposableMap, Geographies, Geography, Marker } from "react-simple-maps";
import { CLASS_COLOR, PALETTE } from '../ui/classes';
import { BASE, STATIC, getJSON, useModelProgress } from '../api';

// World map shipped with the app (from world-atlas@2.0.2) so it also works offline.
const geoUrl = `${BASE}/countries-110m.json`;

const TOOLTIP = { backgroundColor: '#ffffff', border: '1.5px solid #13203a', borderRadius: 8, color: '#13203a' };
const SEVERITY = {
  Critical: 'bg-chan-r/15 text-chan-r border-chan-r/30',
  High: 'bg-[#e8772e]/12 text-[#c45f1c] border-[#e8772e]/40',
  Medium: 'bg-amber/15 text-amber border-amber/30',
  Allowed: 'bg-chan-g/12 text-chan-g border-chan-g/30',
};

const StatCard = ({ title, value, icon: Icon, delay, accent, note }) => (
  <motion.div
    initial={{ opacity: 0, y: 16 }}
    animate={{ opacity: 1, y: 0 }}
    transition={{ duration: 0.45, delay }}
    className="panel p-5 relative overflow-hidden hover:-translate-y-1"
  >
    <span className="absolute left-0 top-5 bottom-5 w-[3px] rounded-r" style={{ background: accent }} />
    <div className="flex items-start justify-between">
      <p className="text-muted text-sm">{title}</p>
      <Icon className="w-5 h-5" style={{ color: accent }} />
    </div>
    <h3 className="font-display text-3xl font-bold mt-3 tabular-nums">{value}</h3>
    {note && <p className="text-xs text-dim mt-1">{note}</p>}
  </motion.div>
);

export default function LiveDashboard() {
  const [trafficData, setTrafficData] = useState([]);
  const [distData, setDistData] = useState([]);
  const [stats, setStats] = useState({});
  const [attacks, setAttacks] = useState([]);
  const [online, setOnline] = useState(true);
  const loaded = useModelProgress();
  const [seen, setSeen] = useState({ total: 0, correct: 0, counts: {} });

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [tData, dData, sData, aData] = await Promise.all([
          getJSON('/api/traffic-live'),
          getJSON('/api/attack-distribution'),
          getJSON('/api/stats'),
          getJSON('/api/attacks-live')
        ]);

        setTrafficData(tData);
        setDistData(dData);
        setStats(sData);
        setOnline(true);

        // Append new attacks and keep only the last 10 for the feed
        // We'll use the last 5 for the map markers to avoid clutter
        setAttacks(prev => [...aData, ...prev].slice(0, 12));
        const real = aData.filter(a => a.real);
        if (real.length) {
          setSeen(prev => {
            const counts = { ...prev.counts };
            real.forEach(a => { counts[a.type] = (counts[a.type] || 0) + 1; });
            return { total: prev.total + real.length, correct: prev.correct + real.filter(a => a.correct).length, counts };
          });
        }
      } catch (e) {
        console.error("Failed to fetch data:", e);
        setOnline(false);
      }
    };

    fetchData();
    const interval = setInterval(fetchData, 2000);
    return () => clearInterval(interval);
  }, []);

  const liveDist = Object.entries(seen.counts).map(([name, n]) => ({ name, value: Math.round((n / seen.total) * 1000) / 10 })).sort((a, b) => b.value - a.value);
  const pieData = liveDist.length ? liveDist : distData;

  return (
    <div className="p-4 sm:p-8 max-w-7xl mx-auto w-full">
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mb-8 flex flex-col md:flex-row md:items-end md:justify-between gap-4">
        <div>
          <h1 className="font-display text-4xl font-bold mb-2">Live monitoring</h1>
          <p className="text-muted">Real-time threat monitoring and geographic traffic analysis.</p>
        </div>
        <div className="flex flex-wrap gap-2 text-xs">
          <span className={`flex items-center gap-2 px-3 py-1.5 rounded-full border ${online ? 'border-chan-g/40 text-chan-g bg-chan-g/10' : 'border-chan-r/40 text-chan-r bg-chan-r/10'}`}>
            <span className={`w-2 h-2 rounded-full ${online ? 'bg-chan-g animate-pulse' : 'bg-chan-r'}`} />
            {online ? (!STATIC ? 'Backend connected' : loaded < 100 ? `Loading model ${loaded}%` : 'Model runs in your browser') : 'Backend offline: start the FastAPI server on port 8000'}
          </span>
          <span className="px-3 py-1.5 rounded-full border border-line text-muted">Traffic counters and GeoIP are simulated; feed rows are real test flows classified live</span>
        </div>
      </motion.div>

      {/* Stats Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <StatCard title="Total flows analysed" value={(stats.total_flows || 0).toLocaleString()} icon={Activity} delay={0.05} accent="#2f5fd0" />
        <StatCard title="Threats blocked" value={(stats.threats_blocked || 0).toLocaleString()} icon={ShieldAlert} delay={0.1} accent="#e5484d" />
        <StatCard title="Active connections" value={(stats.active_connections || 0).toLocaleString()} icon={Network} delay={0.15} accent="#1f9d6b" />
        <StatCard title="Model accuracy" value={stats.model_accuracy != null ? `${stats.model_accuracy}%` : '–'} icon={Server} delay={0.2} accent="#c98a12" note={seen.total ? `Live replay: ${seen.correct}/${seen.total} correct` : stats.model_accuracy_note} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Live Traffic Graph */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.5, delay: 0.25 }} className="panel p-6 lg:col-span-2">
          <div className="flex justify-between items-center mb-6">
            <h3 className="font-display text-lg font-bold">Live network traffic</h3>
            <span className="flex items-center text-xs font-medium text-chan-b bg-chan-b/10 px-3 py-1 rounded-full border border-chan-b/30">
              <span className="w-2 h-2 rounded-full bg-chan-b animate-pulse mr-2"></span>Live
            </span>
          </div>
          <div className="h-[330px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trafficData} margin={{ top: 10, right: 10, left: -18, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorPackets" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#2f5fd0" stopOpacity={0.28} />
                    <stop offset="95%" stopColor="#2f5fd0" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#dfe6ef" vertical={false} />
                <XAxis dataKey="time" stroke="#8592a6" fontSize={11} tickMargin={10} />
                <YAxis stroke="#8592a6" fontSize={11} tickFormatter={(val) => `${val / 1000}k`} />
                <RechartsTooltip contentStyle={TOOLTIP} itemStyle={{ color: '#2f5fd0', fontWeight: 600 }} labelStyle={{ color: '#55637a' }} />
                <Area type="monotone" dataKey="packets" stroke="#2f5fd0" strokeWidth={2.5} fillOpacity={1} fill="url(#colorPackets)" isAnimationActive={false} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </motion.div>

        {/* Attack Distribution */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.5, delay: 0.35 }} className="panel p-6 flex flex-col">
          <h3 className="font-display text-lg font-bold mb-1">Threat distribution</h3>
          <p className="text-muted text-xs mb-2">{liveDist.length ? `Model output on the last ${seen.total} replayed flows` : 'Simulated current attack vectors'}</p>
          <div className="h-[200px]">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={pieData} cx="50%" cy="50%" innerRadius={62} outerRadius={90} paddingAngle={2} dataKey="value" stroke="none" isAnimationActive={false}>
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={CLASS_COLOR[entry.name] || PALETTE[index % PALETTE.length]} />
                  ))}
                </Pie>
                <RechartsTooltip contentStyle={TOOLTIP} itemStyle={{ color: '#13203a' }} formatter={(value) => `${value}%`} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <ul className="grid grid-cols-2 gap-x-4 gap-y-2 mt-3 text-xs">
            {pieData.map((d, i) => (
              <li key={d.name} className="flex items-center justify-between gap-2">
                <span className="flex items-center gap-2 text-muted"><span className="w-2 h-2 rounded-[2px]" style={{ background: CLASS_COLOR[d.name] || PALETTE[i % PALETTE.length] }} />{d.name}</span>
                <span className="font-mono text-fg">{d.value}%</span>
              </li>
            ))}
          </ul>
        </motion.div>
      </div>

      {/* Live Threat Feed & Map */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.5, delay: 0.45 }} className="panel overflow-hidden lg:col-span-2">
          <div className="px-6 py-4 border-b border-line flex justify-between items-center">
            <div className="flex items-center gap-2">
              <Globe2 className="w-5 h-5 text-chan-b" />
              <h3 className="font-display text-lg font-bold">Live threat feed</h3>
            </div>
            <span className="flex items-center text-xs font-medium text-chan-r bg-chan-r/10 px-3 py-1 rounded-full border border-chan-r/30">
              <span className="w-2 h-2 rounded-full bg-chan-r animate-pulse mr-2"></span>GeoIP tracking active
            </span>
          </div>

          <div className="overflow-auto h-[400px]">
            <table className="w-full text-left text-sm">
              <thead className="bg-white text-dim sticky top-0 z-10">
                <tr className="border-b border-line">
                  <th className="px-6 py-3 font-medium">Time</th>
                  <th className="px-6 py-3 font-medium">Country</th>
                  <th className="px-6 py-3 font-medium">Source IP</th>
                  <th className="px-6 py-3 font-medium">Detected</th>
                  <th className="px-6 py-3 font-medium">Actual</th>
                  <th className="px-6 py-3 font-medium">Severity</th>
                </tr>
              </thead>
              <tbody>
                <>
                  {attacks.length === 0 ? (
                    <tr>
                      <td colSpan="6" className="px-6 py-10 text-center text-dim">Waiting for attack data from the backend.</td>
                    </tr>
                  ) : (
                    attacks.map((attack) => (
                      <motion.tr
                        key={attack.id}
                        initial={{ opacity: 0, backgroundColor: attack.type === 'Benign' ? 'rgba(31,157,107,0.14)' : 'rgba(229,72,77,0.14)' }}
                        animate={{ opacity: 1, backgroundColor: 'rgba(229,72,77,0)' }}
                        transition={{ duration: 0.8 }}
                        className="border-b border-line/60 hover:bg-raised/50"
                      >
                        <td className="px-6 py-3.5 text-muted font-mono text-xs whitespace-nowrap">{attack.timestamp}</td>
                        <td className="px-6 py-3.5 whitespace-nowrap">
                          <span className="text-base mr-2">{attack.flag}</span>
                          <span>{attack.country}</span>
                        </td>
                        <td className="px-6 py-3.5 font-mono text-xs text-muted">{attack.ip}</td>
                        <td className="px-6 py-3.5">
                          <span className="inline-flex items-center gap-1.5 text-xs font-medium whitespace-nowrap">
                            <span className="w-2 h-2 rounded-[2px]" style={{ background: CLASS_COLOR[attack.type] }} />{attack.type}
                            {attack.confidence != null && <span className="font-mono text-dim font-normal">{attack.confidence}%</span>}
                          </span>
                        </td>
                        <td className="px-6 py-3.5 text-xs whitespace-nowrap">
                          {attack.actual ? (
                            <span className={attack.correct ? 'text-chan-g font-medium' : 'text-chan-r font-medium'}>{attack.actual} {attack.correct ? '✓' : '✗'}</span>
                          ) : <span className="text-dim">–</span>}
                        </td>
                        <td className="px-6 py-3.5">
                          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${SEVERITY[attack.severity] || SEVERITY.Medium}`}>
                            {attack.severity}
                          </span>
                        </td>
                      </motion.tr>
                    ))
                  )}
                </>
              </tbody>
            </table>
          </div>
        </motion.div>

        {/* Global Attack Map */}
        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.5, delay: 0.55 }} className="panel overflow-hidden flex flex-col">
          <div className="px-6 py-4 border-b border-line flex items-center gap-2">
            <MapPin className="w-5 h-5 text-chan-r" />
            <h3 className="font-display text-lg font-bold">Attack map</h3>
          </div>
          <div className="flex-1 bg-ink bg-console-grid flex items-center justify-center p-2 relative overflow-hidden h-[400px]">
            <ComposableMap projection="geoMercator" projectionConfig={{ scale: 120 }}>
              <Geographies geography={geoUrl}>
                {({ geographies }) =>
                  geographies.map((geo) => (
                    <Geography
                      key={geo.rsmKey}
                      geography={geo}
                      fill="#dbe3ee"
                      stroke="#ffffff"
                      strokeWidth={0.5}
                      style={{ default: { outline: "none" }, hover: { fill: "#c9d4e3", outline: "none" }, pressed: { outline: "none" } }}
                    />
                  ))
                }
              </Geographies>

              {/* Markers for the most recent attacks */}
              {attacks.filter(a => a.type !== 'Benign').slice(0, 5).map((attack) => (
                <Marker key={attack.id} coordinates={attack.coordinates}>
                  <motion.circle initial={{ r: 0, opacity: 0.9 }} animate={{ r: 16, opacity: 0 }} transition={{ duration: 1.6, repeat: Infinity }} fill="#e5484d" />
                  <circle r={3.5} fill="#e5484d" stroke="#13203a" strokeWidth={1} />
                </Marker>
              ))}
            </ComposableMap>

            <div className="absolute bottom-4 left-4 bg-white px-3 py-2 rounded-lg border border-line text-xs text-muted">
              <span className="flex items-center"><span className="w-2 h-2 rounded-full bg-chan-r animate-pulse mr-2"></span>Incoming threat</span>
            </div>
          </div>
        </motion.div>
      </div>
    </div>
  );
}
