import { describe, expect, it } from 'vitest';
import { linkText } from './LiveLinkBar';

const base = { state: 'LIVE' as const, age_s: 0.1, frames: 900, incomplete: 0, learned_frames: 900, needed_frames: 900, simulated_engine: true, bus_alerts: 0, error: null };

describe('live link text', () => {
  it('says when the engine is lost and for how long', () => {
    expect(linkText({ ...base, state: 'STALE', age_s: 12.4 })).toMatchObject({ head: 'Engine link lost', detail: expect.stringContaining('12 s') });
  });
  it('shows learning progress, and the reason when learning starts again', () => {
    expect(linkText({ ...base, state: 'LEARNING', learned_frames: 300 }).detail).toContain('300 of 900');
    expect(linkText({ ...base, state: 'LEARNING', error: 'no oil pressure' }).detail).toContain('no oil pressure');
  });
  it('counts incomplete message sets only when there are any', () => {
    expect(linkText(base).detail).toBe('900 readings received.');
    expect(linkText({ ...base, incomplete: 3 }).detail).toContain('3 with a missing message');
  });
});
