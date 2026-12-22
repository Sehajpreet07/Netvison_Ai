import React from 'react';

/**
 * Hand-drawn style network sketch: traffic from the internet passes through
 * the NetVision IDS before it reaches the internal hosts. Green packets are
 * normal flows; the red packet from an unknown host is stopped and flagged.
 */
const INK = '#13203a';
const NODES = [
  { id: 'net', x: 70, y: 70, w: 104, label: 'Internet', sub: 'public traffic' },
  { id: 'bad', x: 70, y: 300, w: 120, label: 'Unknown host', sub: '185.220.x.x', bad: true },
  { id: 'ids', x: 260, y: 185, w: 132, label: 'NetVision IDS', sub: 'DenseNet121', ids: true },
  { id: 'web', x: 455, y: 70, w: 104, label: 'Web server', sub: '10.0.0.12' },
  { id: 'db', x: 455, y: 185, w: 104, label: 'Database', sub: '10.0.0.20' },
  { id: 'pc', x: 455, y: 300, w: 104, label: 'Workstation', sub: '10.0.0.57' },
];
const P = Object.fromEntries(NODES.map(n => [n.id, n]));

const curve = (a, b) => {
  const mx = (a.x + b.x) / 2;
  return `M${a.x},${a.y} C${mx},${a.y} ${mx},${b.y} ${b.x},${b.y}`;
};

const LINKS = [
  { from: 'net', to: 'ids', id: 'l1' },
  { from: 'bad', to: 'ids', id: 'l2', bad: true },
  { from: 'ids', to: 'web', id: 'l3' },
  { from: 'ids', to: 'db', id: 'l4' },
  { from: 'ids', to: 'pc', id: 'l5' },
];

export default function NetworkMap({ className = '' }) {
  return (
    <svg viewBox="0 0 530 370" className={className} role="img" aria-label="Diagram: internet traffic passes through the NetVision IDS, which blocks a packet from an unknown host">
      <defs>
        {LINKS.map(l => <path key={l.id} id={l.id} d={curve(P[l.from], P[l.to])} />)}
      </defs>

      {/* links */}
      {LINKS.map(l => (
        <use key={l.id} href={`#${l.id}`} fill="none" stroke={l.bad ? '#e5484d' : INK} strokeOpacity={l.bad ? 0.7 : 0.35} strokeWidth="1.6" strokeDasharray={l.bad ? '5 5' : '0'} />
      ))}

      {/* normal packets */}
      {[['l1', 0], ['l1', 1.4], ['l3', 0.7], ['l4', 1.8], ['l5', 1.1]].map(([id, delay], i) => (
        <circle key={i} r="4.5" fill="#1f9d6b" stroke={INK} strokeWidth="1">
          <animateMotion dur="2.8s" begin={`${delay}s`} repeatCount="indefinite" rotate="auto">
            <mpath href={`#${id}`} />
          </animateMotion>
        </circle>
      ))}
      {/* malicious packet: travels to the IDS then disappears */}
      <circle r="5" fill="#e5484d" stroke={INK} strokeWidth="1">
        <animateMotion dur="2.4s" repeatCount="indefinite" keyPoints="0;0.92;0.92" keyTimes="0;0.7;1" calcMode="linear">
          <mpath href="#l2" />
        </animateMotion>
        <animate attributeName="opacity" values="1;1;0" keyTimes="0;0.7;0.75" dur="2.4s" repeatCount="indefinite" />
      </circle>

      {/* nodes */}
      {NODES.map(n => {
        const h = n.ids ? 64 : 48;
        return (
          <g key={n.id} transform={`translate(${n.x - n.w / 2}, ${n.y - h / 2})`}>
            {n.ids && (
              <circle cx={n.w / 2} cy={h / 2} r="58" fill="none" stroke="#2f5fd0" strokeOpacity="0.35" strokeWidth="1.5">
                <animate attributeName="r" values="48;66;48" dur="3s" repeatCount="indefinite" />
                <animate attributeName="stroke-opacity" values="0.45;0;0.45" dur="3s" repeatCount="indefinite" />
              </circle>
            )}
            <rect x="3" y="3" width={n.w} height={h} rx="7" fill={INK} />
            <rect width={n.w} height={h} rx="7" fill={n.ids ? '#2f5fd0' : '#fff'} stroke={n.bad ? '#e5484d' : INK} strokeWidth="1.5" />
            <text x={n.w / 2} y={n.ids ? 28 : 21} textAnchor="middle" fontFamily="Bricolage Grotesque, sans-serif" fontWeight="700" fontSize={n.ids ? 14 : 12.5} fill={n.ids ? '#fff' : n.bad ? '#e5484d' : INK}>{n.label}</text>
            <text x={n.w / 2} y={n.ids ? 46 : 36} textAnchor="middle" fontFamily="IBM Plex Mono, monospace" fontSize="10" fill={n.ids ? '#dbe5ff' : '#55637a'}>{n.sub}</text>
          </g>
        );
      })}

      {/* blocked marker near the IDS */}
      <g transform="translate(176, 236)">
        <rect x="-34" y="-11" width="68" height="22" rx="11" fill="#fdeaea" stroke="#e5484d" strokeWidth="1.2" />
        <text x="0" y="4" textAnchor="middle" fontFamily="IBM Plex Sans, sans-serif" fontWeight="600" fontSize="10.5" fill="#c4302f">Blocked</text>
      </g>
    </svg>
  );
}
