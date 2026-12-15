/* Which backend this page talks to: the saved choice (ConnectionModal), else the build's VITE_API_URL, else the
   page's own host. One place for every workspace (the Tactical GCS used to keep its own copy). */
import { useState } from 'react';

const STORAGE_KEY = 'rotax_backend_url';

export function normalizeBackendUrl(url: string): string {
  let clean = url.trim().replace(/\/+$/, '');
  if (!clean.startsWith('http://') && !clean.startsWith('https://')) clean = 'http://' + clean;
  // HTTPS cloud hosts (Render, Railway) do not expose port 8000
  if (clean.startsWith('https://') && clean.endsWith(':8000')) clean = clean.slice(0, -5);
  return clean;
}

function initialUrl(): string {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) return normalizeBackendUrl(saved);
  } catch { /* storage blocked: fall through */ }
  const envUrl = import.meta.env.VITE_API_URL as string | undefined;
  if (envUrl) return normalizeBackendUrl(envUrl);
  const { hostname, protocol, origin } = window.location;
  if (['localhost', '127.0.0.1', '0.0.0.0'].includes(hostname)) return `http://${hostname}:8000`;
  // served by the backend itself (Docker, nginx, a tunnel): same origin
  return protocol === 'https:' || protocol === 'http:' ? origin : 'http://127.0.0.1:8000';
}

export function useServerUrl() {
  const [serverUrl, setState] = useState<string>(initialUrl);
  const setServerUrl = (url: string) => {
    const clean = normalizeBackendUrl(url);
    try { localStorage.setItem(STORAGE_KEY, clean); } catch { /* not persisted */ }
    setState(clean);
  };
  return { serverUrl, setServerUrl };
}
