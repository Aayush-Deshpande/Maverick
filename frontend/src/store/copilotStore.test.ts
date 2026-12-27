import { afterEach, describe, expect, it, vi } from 'vitest';
import { createCopilotStore } from './copilotStore';

const enc = new TextEncoder();
const line = (e: unknown) => `data: ${JSON.stringify(e)}\n\n`;
const done = { type: 'done', text: '', by: 'gemini', notice: null, incomplete: false, looked_up: [], sources: [] };

/** A reply whose bytes arrive in the given pieces. */
function reply(pieces: string[], signal?: AbortSignal | null, open = false) {
  const body = new ReadableStream<Uint8Array>({
    start(c) {
      for (const p of pieces) c.enqueue(enc.encode(p));
      if (open) signal?.addEventListener('abort', () => c.error(new DOMException('aborted', 'AbortError')));
      else c.close();
    },
  });
  return new Response(body, { status: 200 });
}
const last = (s: ReturnType<typeof createCopilotStore>) => s.getState().messages[s.getState().messages.length - 1];

describe('copilot conversation', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('puts the answer together from pieces cut anywhere, and tells the voice', async () => {
    const all = line({ type: 'text', text: 'Oil is 1.2 bar. ' }) + line({ type: 'text', text: 'Watch it – now.' }) + line({ ...done, sources: [{ document: 'Manual', page: 53 }] });
    const bytes = [all.slice(0, 11), all.slice(11, 60), all.slice(60)];
    vi.stubGlobal('fetch', vi.fn(async () => reply(bytes)));
    const s = createCopilotStore();
    const spoken: string[] = [];
    expect(await s.getState().send('http://h', 'e1', 'how is it?', { spoken: true, onText: (t) => spoken.push(t) })).toBe(true);
    expect(s.getState().messages.map((m) => [m.from, m.text, m.state])).toEqual([['operator', 'how is it?', 'done'], ['copilot', 'Oil is 1.2 bar. Watch it – now.', 'done']]);
    expect(spoken).toEqual(['Oil is 1.2 bar. ', 'Watch it – now.']);
    expect(last(s).sources?.[0].page).toBe(53);
    expect(s.getState().writing).toBe(false);
  });

  it('keeps one conversation id until the chat is cleared', async () => {
    const f = vi.fn(async (_url: string, _init: RequestInit) => reply([line(done)]));
    vi.stubGlobal('fetch', f);
    const s = createCopilotStore();
    for (const q of ['a', 'b']) await s.getState().send('http://h', 'e1', q);
    s.getState().clear();
    expect(s.getState().messages).toEqual([]);
    await s.getState().send('http://h', 'e1', 'c');
    const ids = f.mock.calls.map(([, init]) => (JSON.parse(init.body as string) as { conversation_id: string }).conversation_id);
    expect(ids[0]).toBe(ids[1]);
    expect(ids[2]).not.toBe(ids[0]);
  });

  it('stops the running answer when the operator cuts in', async () => {
    let call = 0;
    vi.stubGlobal('fetch', vi.fn(async (_url: string, init: RequestInit) => (++call === 1
      ? reply([line({ type: 'text', text: 'A long story. ' })], init.signal, true) : reply([line({ type: 'text', text: 'Short.' }), line(done)]))));
    const s = createCopilotStore();
    const first = s.getState().send('http://h', 'e1', 'tell me everything');
    await vi.waitFor(() => expect(last(s).text).toBe('A long story. '));
    expect(await s.getState().send('http://h', 'e1', 'no, shorter')).toBe(true);
    expect(await first).toBe(false);
    expect(s.getState().messages.map((m) => m.state)).toEqual(['done', 'stopped', 'done', 'done']);
  });

  it('explains every kind of failure and is ready for the next message', async () => {
    const answers = [
      async () => new Response(JSON.stringify({ detail: { message: 'Wait a moment.' } }), { status: 429 }),
      async () => new Response('', { status: 503 }),
      async () => { throw new TypeError('no network'); },
      async () => reply([line({ type: 'text', text: 'Half an ans' })]),
      async () => reply([line({ type: 'failed' })]),
    ];
    let n = 0;
    vi.stubGlobal('fetch', vi.fn(() => answers[n++]()));
    const s = createCopilotStore();
    const notices: (string | undefined)[] = [];
    for (let i = 0; i < answers.length; i++) {
      expect(await s.getState().send('http://h', 'e1', 'q')).toBe(false);
      expect(last(s).state).toBe('failed');
      expect(s.getState().writing).toBe(false);
      notices.push(last(s).notice);
    }
    expect(notices[0]).toBe('Wait a moment.');
    expect(notices[1]).toContain('starting');
    expect(notices[2]).toContain('internet connection');
    expect(s.getState().messages.some((m) => m.text === 'Half an ans')).toBe(true);
  });

  it('says who wrote the answer', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => reply([line({ ...done, by: 'data', notice: { code: 'quota', text: 'Free limit reached.', retry_at: null } })])));
    const s = createCopilotStore();
    await s.getState().send('http://h', 'e1', 'q');
    expect([last(s).withoutModel, last(s).notice]).toEqual([true, 'Free limit reached.']);
  });

  it('does an offered action only when it is confirmed', async () => {
    const f = vi.fn(async (url: string, _init: RequestInit) => (url.endsWith('/chat')
      ? reply([line({ type: 'action', action: 'start_recording', label: 'Start recording' }), line(done)]) : new Response('{}')));
    vi.stubGlobal('fetch', f);
    const s = createCopilotStore();
    await s.getState().send('http://h', 'e1', 'record this');
    expect(f).toHaveBeenCalledTimes(1);
    expect(last(s).actions?.[0].state).toBe('offered');
    await s.getState().confirm('http://h', 'e1', last(s).id, 'start_recording');
    expect(f.mock.calls[1][0]).toBe('http://h/api/v1/engines/e1/recording');
    expect(last(s).actions?.[0].state).toBe('done');
  });
});
