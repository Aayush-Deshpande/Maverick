import { describe, expect, it } from 'vitest';
import { efficiencyHistory, MAX_POINTS, recordEfficiency, SAMPLE_S } from './efficiencyTrend';

const msg = (engine_id: string, sim_time_s: number, eff: number | null, engine_state: 'RUNNING' | 'FAILED' = 'RUNNING') =>
  ({ engine_id, sim_time_s, engine_state, derived: { thermal_eff_ind_est: eff, bsfc_ind_g_kwh_est: eff == null ? null : 240 } });

describe('efficiency trend', () => {
  it('keeps one point per sample interval and drops the oldest', () => {
    for (let t = 0; t <= SAMPLE_S * (MAX_POINTS + 5); t += 1) recordEfficiency(msg('a', t, 0.33));
    const h = efficiencyHistory('a');
    expect(h).toHaveLength(MAX_POINTS);
    expect(h[1].t - h[0].t).toBe(SAMPLE_S);
  });
  it('keeps a missing value and a stopped engine as gaps, never as zero', () => {
    recordEfficiency(msg('b', 0, 0.3)); recordEfficiency(msg('b', 20, null)); recordEfficiency(msg('b', 40, 0.3, 'FAILED'));
    expect(efficiencyHistory('b').map((p) => p.eff)).toEqual([0.3, null, null]);
  });
  it('starts over when the engine clock goes back, and keeps engines apart', () => {
    recordEfficiency(msg('c', 500, 0.3)); recordEfficiency(msg('c', 3, 0.31));
    expect(efficiencyHistory('c').map((p) => p.t)).toEqual([3]);
    expect(efficiencyHistory('nobody')).toEqual([]);
  });
});
