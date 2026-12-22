// Simulated traffic for the dashboard, the same idea as backend/mock_data.py.
const rand = (min, max) => min + Math.random() * (max - min);
const pick = (list) => list[Math.floor(Math.random() * list.length)];
const clock = (ms) => new Date(ms).toLocaleTimeString('en-GB');

const COUNTRIES = [
  ['China', '🇨🇳', [104.2, 35.9]],
  ['Russia', '🇷🇺', [105.3, 61.5]],
  ['United States', '🇺🇸', [-95.7, 37.1]],
  ['Brazil', '🇧🇷', [-51.9, -14.2]],
  ['Germany', '🇩🇪', [10.5, 51.2]],
  ['India', '🇮🇳', [79, 20.6]],
  ['South Korea', '🇰🇷', [127.8, 35.9]],
];
const ATTACKS = ['DoS', 'PortScan', 'Brute Force', 'Web Attack', 'Botnet'];
const SHARES = { Benign: 80, DoS: 10, PortScan: 6, 'Brute Force': 2, 'Web Attack': 1, Botnet: 1 };

let nextId = 1;
let totals = { total_flows: 12480, threats_blocked: 2310 };

export function trafficPoint(time = Date.now()) {
  const spike = Math.random() < 0.05 ? rand(300, 800) : 0;
  return { time: clock(time), packets: Math.round(500 + Math.sin(time / 10000) * 200 + rand(-50, 50) + spike) };
}

export const trafficHistory = (count = 20) =>
  Array.from({ length: count }, (_, i) => trafficPoint(Date.now() - (count - i) * 2000));

export const attackShares = () =>
  Object.entries(SHARES).map(([name, value]) => ({ name, value: +(value * rand(0.9, 1.1)).toFixed(1) }));

export function nextStats(newThreats) {
  totals = {
    total_flows: totals.total_flows + Math.round(rand(20, 80)),
    threats_blocked: totals.threats_blocked + newThreats,
  };
  return { ...totals, active_connections: Math.round(rand(120, 350)) };
}

export function newAttack() {
  const [country, flag, coordinates] = pick(COUNTRIES);
  return {
    id: nextId++,
    timestamp: clock(Date.now()),
    country,
    flag,
    coordinates,
    ip: `203.0.113.${Math.floor(rand(1, 255))}`, // range reserved for examples
    type: pick(ATTACKS),
    severity: pick(['Medium', 'High', 'Critical']),
  };
}
