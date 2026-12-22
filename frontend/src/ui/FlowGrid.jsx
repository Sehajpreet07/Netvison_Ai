import React, { useMemo } from 'react';
import { motion } from 'framer-motion';
import { CLASS_COLOR } from './classes';

const hex = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const PAPER = [236, 241, 247];

// Deterministic pseudo-random generator so each class always draws the same picture.
function seeded(seed) {
  let s = 0;
  for (const ch of seed) s = (s * 31 + ch.charCodeAt(0)) >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

// Builds an illustrative 81-value "flow" (78 features + 3 padding) for a class name.
function flowVector(name) {
  const rnd = seeded(name);
  const bias = rnd() * 0.6;
  return Array.from({ length: 81 }, (_, i) => (i >= 78 ? 0 : Math.min(1, Math.max(0, bias + rnd() * 0.8 - 0.2 + Math.sin(i / 4 + bias * 9) * 0.25))));
}

/**
 * A 9×9 RGB grid: each pixel's red, green and blue come from three different
 * flow features, the same idea the platform uses to turn traffic into images.
 */
export default function FlowGrid({ name = 'Benign', size = 288, gap = 3, stagger = true, assemble = false, className = '' }) {
  const v = useMemo(() => flowVector(name), [name]);
  // Each pixel blends three feature values (R, G, B channels) and is tinted
  // towards the class colour so different traffic types are easy to tell apart.
  const cells = useMemo(() => {
    const tint = hex(CLASS_COLOR[name] || '#5b8dff');
    return Array.from({ length: 81 }, (_, i) => {
      if (i >= 78) return '#e3e9f1';
      const ch = [v[i], v[(i + 27) % 81], v[(i + 54) % 81]];
      const k = 0.12 + 0.88 * (0.6 * v[i] + 0.4 * ch[(i % 3)]);
      const rgb = tint.map((t, j) => Math.round(PAPER[j] + (t - PAPER[j]) * k + (ch[j] - 0.5) * 30));
      return `rgb(${rgb.map(x => Math.max(0, Math.min(255, x))).join(', ')})`;
    });
  }, [v, name]);

  return (
    <div
      className={`grid grid-cols-9 ${className}`}
      style={{ width: size, maxWidth: '100%', aspectRatio: '1 / 1', gap }}
      role="img"
      aria-label={`Example flow image for ${name} traffic`}
    >
      {cells.map((c, i) => (
        <motion.div
          key={i}
          className="rounded-[3px]"
          initial={assemble ? { opacity: 0, scale: 0.3, backgroundColor: c } : false}
          animate={{ opacity: 1, scale: 1, backgroundColor: c }}
          transition={{ duration: assemble ? 0.4 : 0.55, delay: assemble ? i * 0.045 : stagger ? ((i % 9) + Math.floor(i / 9)) * 0.018 : 0 }}
        />
      ))}
    </div>
  );
}
