import React, { useEffect, useState } from 'react';
import { animate } from 'framer-motion';

// Counts up to `value` once when it first appears (or when the value changes).
export default function CountUp({ value, decimals = 0, suffix = '', duration = 1.4 }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    const controls = animate(0, Number(value) || 0, { duration, ease: [0.16, 1, 0.3, 1], onUpdate: setShown });
    return () => controls.stop();
  }, [value, duration]);
  return <>{shown.toLocaleString(undefined, { minimumFractionDigits: decimals, maximumFractionDigits: decimals })}{suffix}</>;
}
