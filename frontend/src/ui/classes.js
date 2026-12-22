// The eight traffic categories NetVision classifies, with their UI colour.
export const CLASSES = [
  { name: 'Benign', color: '#1f9d6b', text: 'Normal, legitimate network traffic' },
  { name: 'DoS', color: '#e5484d', text: 'Hulk, GoldenEye, Slowloris, Slowhttptest, Heartbleed' },
  { name: 'DDoS', color: '#e8772e', text: 'Distributed denial of service from many hosts' },
  { name: 'PortScan', color: '#2f5fd0', text: 'Probing a host for open ports and services' },
  { name: 'Brute Force', color: '#8b5cf6', text: 'FTP-Patator and SSH-Patator password guessing' },
  { name: 'Web Attack', color: '#c98a12', text: 'SQL injection, XSS and web login brute force' },
  { name: 'Botnet', color: '#0e9fb8', text: 'Traffic from bot-controlled machines' },
  { name: 'Infiltration', color: '#d6409f', text: 'Stealthy access from inside the network' },
];

export const CLASS_COLOR = Object.fromEntries(CLASSES.map(c => [c.name, c.color]));
export const PALETTE = CLASSES.map(c => c.color);
