import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { CHECK_MS, RETRY_MS, watchBackend } from './backendFailover';

const MAIN = 'https://main.test';
const SPARE = 'https://spare.test';

describe('backend fallback', () => {
  let up: Record<string, boolean>;
  let asked: string[];
  const onMove = vi.fn();
  const probe = async (url: string) => { asked.push(url); return up[url]; };
  beforeEach(() => { vi.useFakeTimers(); up = { [MAIN]: true, [SPARE]: true }; asked = []; onMove.mockReset(); });
  afterEach(() => { vi.useRealTimers(); });

  it('stays on the main server and leaves the spare alone while it answers', async () => {
    const stop = watchBackend({ current: MAIN, other: SPARE, onMove, probe });
    await vi.advanceTimersByTimeAsync(10 * CHECK_MS);
    expect(onMove).not.toHaveBeenCalled();
    expect(asked).not.toContain(SPARE);
    stop();
  });

  it('survives a short restart', async () => {
    up[MAIN] = false;
    const stop = watchBackend({ current: MAIN, other: SPARE, onMove, probe });
    await vi.advanceTimersByTimeAsync(RETRY_MS + 100);                 // two misses
    up[MAIN] = true;
    await vi.advanceTimersByTimeAsync(5 * CHECK_MS);
    expect(onMove).not.toHaveBeenCalled();
    stop();
  });

  it('moves once when the main server is gone', async () => {
    up[MAIN] = false;
    watchBackend({ current: MAIN, other: SPARE, onMove, probe });
    await vi.advanceTimersByTimeAsync(10 * CHECK_MS);
    expect(onMove.mock.calls).toEqual([[SPARE]]);
  });

  it('does not move when neither answers, and moves when the spare is back', async () => {
    up = { [MAIN]: false, [SPARE]: false };
    watchBackend({ current: MAIN, other: SPARE, onMove, probe });
    await vi.advanceTimersByTimeAsync(10 * CHECK_MS);
    expect(onMove).not.toHaveBeenCalled();
    up[SPARE] = true;
    await vi.advanceTimersByTimeAsync(CHECK_MS);
    expect(onMove).toHaveBeenCalledTimes(1);
  });

  it('does nothing in a hidden tab or after it was stopped', async () => {
    up[MAIN] = false;
    const hidden = watchBackend({ current: MAIN, other: SPARE, onMove, probe, active: () => false });
    const stopped = watchBackend({ current: MAIN, other: SPARE, onMove, probe });
    stopped();
    await vi.advanceTimersByTimeAsync(10 * CHECK_MS);
    expect(onMove).not.toHaveBeenCalled();
    hidden();
  });
});
