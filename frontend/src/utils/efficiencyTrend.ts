import type { StateMessage } from '../api/state';

/* Efficiency over simulated time, per engine, kept while the page is open so that changing tabs does not lose it. A missing value
   is kept as a gap (null) and never bridged. */
export interface EfficiencyPoint { t: number; bsfc: number | null; eff: number | null }

export const SAMPLE_S = 10;              // one point per 10 simulated seconds
export const MAX_POINTS = 360;           // one simulated hour

const store = new Map<string, EfficiencyPoint[]>();

export function recordEfficiency(msg: Pick<StateMessage, 'engine_id' | 'sim_time_s' | 'derived' | 'engine_state'>): void {
  const pts = store.get(msg.engine_id) ?? [];
  const last = pts[pts.length - 1];
  if (last && msg.sim_time_s < last.t) pts.length = 0;             // the clock went back: a restarted server or engine
  else if (last && msg.sim_time_s - last.t < SAMPLE_S) return;
  const running = msg.engine_state == null || msg.engine_state === 'RUNNING';
  pts.push({ t: msg.sim_time_s, bsfc: (running ? msg.derived?.bsfc_ind_g_kwh_est : null) ?? null,
    eff: (running ? msg.derived?.thermal_eff_ind_est : null) ?? null });
  if (pts.length > MAX_POINTS) pts.shift();
  store.set(msg.engine_id, pts);
}

export const efficiencyHistory = (engineId: string): readonly EfficiencyPoint[] => store.get(engineId) ?? [];
