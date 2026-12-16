/* Phase 4: which simulation this browser drives. On a server in session mode (ANUMAAN_ISOLATION=session, the deployed
   site) every visitor gets a private simulation; the id lives in this browser, and the phone pairing QR carries it so
   the visitor's own phone joins the same one. On a shared server (laptop, LAN, tunnel) the id is sent and ignored. */
export const SESSION_HEADER = 'X-ANUMAAN-Session';
const KEY = 'anumaan_session_id';

function fresh(): string {
  return typeof crypto !== 'undefined' && 'randomUUID' in crypto
    ? crypto.randomUUID()
    : `s-${Date.now().toString(36)}-${Math.floor(performance.now() * 1000).toString(36)}`;
}

/** One copilot chat: the server keeps its last few exchanges (configs/llm.json memory) under this id. */
export function newConversationId(): string {
  return fresh();
}

let cached: string | null = null;

/** ?session= (a paired phone) wins and is remembered; else the stored id; else a new one. */
export function sessionId(): string {
  if (cached) return cached;
  let id: string | null = null;
  try { id = new URLSearchParams(window.location.search).get('session'); } catch { /* no URL */ }
  try {
    if (id) localStorage.setItem(KEY, id);
    else id = localStorage.getItem(KEY);
    if (!id) { id = fresh(); localStorage.setItem(KEY, id); }
  } catch {
    id = id ?? fresh();                                  // storage blocked: this page load keeps one id
  }
  cached = id;
  return id;
}

/** Every /api/v1 request carries the session header (one place, so no component can forget it). */
export function installSessionFetch(): void {
  if (typeof window === 'undefined' || (window.fetch as { anumaanSession?: boolean }).anumaanSession) return;
  const original = window.fetch.bind(window);
  const wrapped = (input: RequestInfo | URL, init?: RequestInit) => {
    const url = typeof input === 'string' ? input : input instanceof URL ? input.href : input.url;
    if (!url.includes('/api/v1/')) return original(input, init);
    const headers = new Headers(init?.headers ?? (input instanceof Request ? input.headers : undefined));
    headers.set(SESSION_HEADER, sessionId());
    return original(input, { ...init, headers });
  };
  (wrapped as { anumaanSession?: boolean }).anumaanSession = true;
  window.fetch = wrapped as typeof window.fetch;
}

/** The WebSocket cannot carry a custom header from a browser: the id goes in the query string. */
export function withSession(url: string): string {
  return `${url}${url.includes('?') ? '&' : '?'}session=${encodeURIComponent(sessionId())}`;
}
