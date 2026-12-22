// One place for the backend address. In one-server mode (start.bat) the site
// and the API share http://localhost:8000; in dev mode Vite runs on 5173.
// The GitHub Pages build (vite.config.js) has no server: the same calls
// go to browserApi.js, which runs the trained model in the browser.
import { useSyncExternalStore } from 'react';

export const STATIC = import.meta.env.VITE_STATIC === '1';
export const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
export const API = STATIC ? BASE : `http://${window.location.hostname}:8000`;

// Link to the JSON behind an endpoint
export const endpointUrl = (path) => (STATIC ? `${BASE}${path}.json` : API + path);
export const demoCsvUrl = STATIC ? `${BASE}/api/netvision_test_flows.csv` : `${API}/api/demo-csv`;

// How much of the model has been downloaded, in percent (GitHub Pages build only)
let modelProgress = STATIC ? 0 : 100;
const listeners = new Set();
export function setModelProgress(percent) {
  modelProgress = percent;
  listeners.forEach((notify) => notify());
}
export const useModelProgress = () =>
  useSyncExternalStore(
    (notify) => {
      listeners.add(notify);
      return () => listeners.delete(notify);
    },
    () => modelProgress,
  );

const browserApi = () => import('./browserApi');

export async function getJSON(path) {
  if (STATIC) return (await browserApi()).get(path);
  const r = await fetch(API + path);
  if (!r.ok) throw new Error(`${r.status} ${r.statusText}`);
  return r.json();
}

export async function postJSON(path, body) {
  if (STATIC) return (await browserApi()).post(path, body);
  const r = await fetch(API + path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  return r.json();
}

export async function uploadCSV(file) {
  if (STATIC) return (await browserApi()).upload(file);
  const body = new FormData();
  body.append('file', file);
  const r = await fetch(`${API}/api/predict/upload`, { method: 'POST', body });
  return r.json();
}
