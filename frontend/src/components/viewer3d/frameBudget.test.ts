import { describe, expect, it } from 'vitest';
import { FrameBudget, MAX_RECOVERIES, MAX_REST_MS, restAfter } from './frameBudget';

const feed = (b: FrameBudget, ms: number, n: number) => {
  const out: string[] = [];
  for (let i = 0; i < n; i++) { const l = b.add(ms); if (l) out.push(l); }
  return out;
};

describe('3D frame budget', () => {
  it('keeps full quality on a normal graphics card, also through one long hitch while a model loads', () => {
    const b = new FrameBudget();
    expect([...feed(b, 16.7, 40), ...feed(b, 2500, 1), ...feed(b, 16.7, 300)]).toEqual([]);
    expect(b.level).toBe('FULL');
  });
  it('lowers the resolution when frames are slow and paces the drawing when they block the page', () => {
    expect(feed(new FrameBudget(), 60, 40)).toEqual(['REDUCED']);
    expect(feed(new FrameBudget(), 4000, 3)).toEqual(['PACED']);
  });
  it('recovers when frames are fast again, but only a limited number of times', () => {
    const b = new FrameBudget('PACED');
    expect(feed(b, 10, 1000)).toEqual(['REDUCED', 'FULL']);
    let ups = MAX_RECOVERIES;
    for (let k = 0; k < 5; k++) { feed(b, 60, 60); ups += feed(b, 10, 1000).length; }
    expect(ups).toBe(MAX_RECOVERIES);
    expect(b.level).toBe('REDUCED');
  });
  it('leaves the page at least three quarters of the time, and never freezes the picture', () => {
    expect(restAfter(200)).toBe(600);
    expect(restAfter(60_000)).toBe(MAX_REST_MS);
  });
});
