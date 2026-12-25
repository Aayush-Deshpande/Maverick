/* How much of the page's time the 3D view may take. A computer without a usable graphics card needs seconds per frame,
   and drawing without a pause then blocks every click on the page. The view measures its own frame time and steps down:
   FULL (screen resolution) -> REDUCED (one pixel per CSS pixel) -> PACED (low resolution, and after each frame the page
   rests for REST_SHARE times what the frame cost). It steps back up when frames are fast again, a limited number of
   times, so it never flickers between two levels. */
export type DrawLevel = 'FULL' | 'REDUCED' | 'PACED';

export const REDUCE_ABOVE_MS = 50;                       // under 20 frames per second
export const PACE_ABOVE_MS = 100;                        // under 10 frames per second: clicks start to lag
export const RECOVER_BELOW_MS = 25;                      // over 40 frames per second
export const REST_SHARE = 3;                             // the page keeps at least three quarters of the time
export const MAX_REST_MS = 6000;
export const MAX_RECOVERIES = 2;
const MIN_FRAMES = 3;
const MIN_SPAN_MS = 1000;
const RECOVER_SPAN_MS = 4000;

export const DPR: Record<DrawLevel, number | [number, number]> = { FULL: [1, 2], REDUCED: 1, PACED: 0.6 };

export function median(xs: number[]): number {
  const s = [...xs].sort((a, b) => a - b);
  return s[Math.floor(s.length / 2)];
}

/** Collects frame times and says when the level should change; the median ignores a single hitch (model load). */
export class FrameBudget {
  private times: number[] = [];
  private recoveries = 0;
  constructor(public level: DrawLevel = 'FULL') {}

  reset(): void { this.times = []; }

  /** Adds one frame time (ms). Returns the new level when it changes, otherwise null. */
  add(ms: number): DrawLevel | null {
    this.times.push(ms);
    const span = this.times.reduce((a, b) => a + b, 0);
    if (this.times.length < MIN_FRAMES || span < MIN_SPAN_MS) return null;
    const typical = median(this.times);
    if (this.level !== 'PACED' && typical > PACE_ABOVE_MS) return this.go('PACED');
    if (this.level === 'FULL' && typical > REDUCE_ABOVE_MS) return this.go('REDUCED');
    if (this.level !== 'FULL' && typical < RECOVER_BELOW_MS) {
      if (this.recoveries >= MAX_RECOVERIES) { this.reset(); return null; }
      if (span < RECOVER_SPAN_MS && this.times.length < RECOVER_SPAN_MS / RECOVER_BELOW_MS) return null;
      this.recoveries += 1;
      return this.go(this.level === 'PACED' ? 'REDUCED' : 'FULL');
    }
    this.reset();
    return null;
  }

  private go(level: DrawLevel): DrawLevel {
    this.level = level;
    this.reset();
    return level;
  }
}

export function restAfter(frameMs: number): number {
  return Math.min(MAX_REST_MS, Math.max(0, frameMs * REST_SHARE));
}
