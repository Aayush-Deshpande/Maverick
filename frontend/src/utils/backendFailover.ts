/* Two backends: the main one, and a fallback that takes over when the main one stops answering (D114).
   The page moves at most once per direction of failure and never goes back by itself: each server runs its own simulation,
   so a move restarts what the operator sees. A reload starts on the main server again. */

export const CHECK_MS = 10_000;                 // while all is well
export const RETRY_MS = 4_000;                  // after a missed answer
export const MISSES = 3;                        // a deploy restarts the server in about 7 s: that must not move anyone
export const PROBE_TIMEOUT_MS = 5_000;
export const WAKE_TIMEOUT_MS = 60_000;          // the fallback may be asleep; asking wakes it

export type Probe = (url: string, timeoutMs: number) => Promise<boolean>;

export const probeHealth: Probe = async (url, timeoutMs) => {
  try {
    return (await fetch(`${url}/health`, { cache: 'no-store', signal: AbortSignal.timeout(timeoutMs) })).ok;
  } catch {
    return false;
  }
};

interface Watch {
  current: string;
  other: string;
  onMove: (to: string) => void;
  probe?: Probe;
  /** false while the tab is hidden: browsers slow its timers down, and nobody is looking */
  active?: () => boolean;
}

/** Watches the backend in use; calls onMove once when it is gone and the other one answers. Returns the stop function. */
export function watchBackend({ current, other, onMove, probe = probeHealth, active = () => true }: Watch): () => void {
  let stopped = false;
  let misses = 0;
  let timer: ReturnType<typeof setTimeout>;
  const next = (ms: number) => { if (!stopped) timer = setTimeout(() => { void check(); }, ms); };
  const check = async () => {
    if (!active()) return next(CHECK_MS);
    misses = (await probe(current, PROBE_TIMEOUT_MS)) ? 0 : misses + 1;
    if (stopped) return;
    if (misses >= MISSES && await probe(other, WAKE_TIMEOUT_MS)) {     // both gone: most likely the visitor is offline
      if (!stopped) { stopped = true; onMove(other); }
      return;
    }
    next(misses ? RETRY_MS : CHECK_MS);
  };
  void check();
  return () => { stopped = true; clearTimeout(timer); };
}
