import { describe, expect, it, vi } from 'vitest';
import { SESSION_HEADER, installSessionFetch, sessionId, withSession } from './session';

describe('session id (Phase 4)', () => {
  it('is stable for this browser and goes into the socket URL', () => {
    const id = sessionId();
    expect(id).toMatch(/^[\w-]{8,64}$/);
    expect(sessionId()).toBe(id);
    expect(withSession('wss://h/ws/v1')).toBe(`wss://h/ws/v1?session=${encodeURIComponent(id)}`);
  });

  it('adds the header to /api/v1 calls only', async () => {
    const seen: Array<{ url: string; header: string | null }> = [];
    const fake = vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      seen.push({ url: String(input), header: new Headers(init?.headers).get(SESSION_HEADER) });
      return new Response('{}');
    });
    vi.stubGlobal('window', { fetch: fake, location: { search: '' } });
    installSessionFetch();
    await window.fetch('http://srv/api/v1/engines', { headers: { Accept: 'application/json' } });
    await window.fetch('http://srv/health');
    expect(seen[0].header).toBe(sessionId());
    expect(seen[1].header).toBeNull();
    vi.unstubAllGlobals();
  });
});
