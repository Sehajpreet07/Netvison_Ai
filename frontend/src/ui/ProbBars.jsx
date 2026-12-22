import React from 'react';
import { motion } from 'framer-motion';
import { CLASS_COLOR } from './classes';

// Horizontal bars for the model's probability of every class, highest first.
export default function ProbBars({ probabilities, actual, compact = false }) {
  const rows = Object.entries(probabilities || {}).sort((a, b) => b[1] - a[1]);
  return (
    <ul className={compact ? 'space-y-1.5' : 'space-y-2'}>
      {rows.map(([name, p], i) => (
        <li key={name} className="grid grid-cols-[minmax(0,140px)_1fr_52px] items-center gap-2 text-xs">
          <span className="flex items-center gap-1.5 truncate">
            <span className="w-2 h-2 rounded-[2px] shrink-0" style={{ background: CLASS_COLOR[name] }} />
            <span className={i === 0 ? 'font-semibold text-fg' : 'text-muted'}>{name}</span>
            {actual === name && <span className="text-[10px] px-1 rounded bg-chan-g/15 text-chan-g font-semibold shrink-0">true</span>}
          </span>
          <span className="h-2 rounded-full bg-raised overflow-hidden">
            <motion.span
              className="block h-full rounded-full"
              style={{ background: CLASS_COLOR[name] }}
              initial={{ width: 0 }}
              animate={{ width: `${Math.max(p * 100, p > 0 ? 1 : 0)}%` }}
              transition={{ duration: 0.6, delay: i * 0.04 }}
            />
          </span>
          <span className="text-right font-mono tabular-nums">{(p * 100).toFixed(p >= 0.1 ? 1 : 2)}%</span>
        </li>
      ))}
    </ul>
  );
}
