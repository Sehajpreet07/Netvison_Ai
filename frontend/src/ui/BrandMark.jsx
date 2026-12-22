import React from 'react';

// Small 3×3 pixel mark in the three channel colours.
export default function BrandMark({ size = 22 }) {
  const c = ['#e5484d', '#1f9d6b', '#2f5fd0', '#1f9d6b', '#2f5fd0', '#e5484d', '#2f5fd0', '#e5484d', '#1f9d6b'];
  return (
    <span className="grid grid-cols-3 shrink-0" style={{ width: size, height: size, gap: 2 }} aria-hidden="true">
      {c.map((col, i) => <span key={i} className="rounded-[2px]" style={{ background: col, opacity: i === 4 ? 1 : 0.85 }} />)}
    </span>
  );
}
