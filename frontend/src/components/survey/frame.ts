/* Frame shape the landing survey was written against (main's legacy EngineFrame), and the adapter that maps the v1
   state message (GET /api/v1/engines/{id}/state, the same message every screen reads) onto it at this one boundary,
   so the landing components stay as on main. */
import type { StateMessage } from '../../api/state';

export interface EngineFrame {
  engine_id: string;
  t: number;
  source: string;
  evidence_class: string;
  channels: Record<string, number>;
  cht: number[];
  egt: number[];
  detection: null | { scores: Record<string, number>; ratios: Record<string, number>; raw_alarm: boolean; confirmed: boolean; top_channels: Array<string | [string, number]> };
  heavy: null | { label: string; classes: string[]; scores: number[] };
  diagnosis?: null | { fault_name: string; ata_chapter: string; manual_reference?: string; subsystem?: string; severity: string; root_cause_explanation?: string; causal_chain?: string[]; prescriptive_action?: string; maintenance_order?: string; confidence?: number; cylinder?: number | null };
  prognostics?: null | { damage?: { damage_total: number; life_remaining_fraction: number; component?: string }; rul?: { rul_p_lower?: number; rul_point?: number; rul_p_upper?: number; nominal_coverage?: number } };
  reliability?: null | { mission_reliability: number; limiting_component?: string; mission_hours?: number };
  glide?: null | { altitude_ft?: number; ld_ratio?: number; glide_range_nm?: number; time_aloft_min?: number; sink_rate_fpm?: number; reachable_count?: number; recommended_diversion?: null | string | { name?: string; airfield_id?: string }; airfields: Array<{ airfield_id: string; name: string; distance_nm: number; alt_required_ft?: number; alt_margin_ft: number; is_reachable: boolean; status: string }> };
}

const KM_PER_NM = 1.852;                                  // nautical mile in km (definition)
const NO_ACTION_ATA = 'ATA 00-00';                        // the survey's own "no action required" marker

// The schema leaves these subtrees open; these are the fields the survey reads (backend/server/state_builder.py).
type Det = { scores?: Record<string, number>; ratios?: Record<string, number>; raw_alarm?: boolean; confirmed?: boolean;
  top_channels?: string[]; candidate?: unknown };
type Rul = { status?: string; rul_h?: number; rul_lower_h?: number; rul_upper_h?: number; coverage_target?: number };
type Prog = { damage?: { damage_total: number; life_remaining_fraction: number; component?: string }; rul?: Rul };
type Rel = { mission_reliability?: number; limiting_component?: string; mission_hours?: number };
type GlideField = { airfield_id: string; name: string; lat: number; lon: number; distance_km: number; alt_required_ft: number;
  alt_margin_ft: number; glide_time_min: number; terrain_checked: boolean; min_terrain_clearance_ft: number | null;
  is_reachable: boolean; status: string };                 // backend/mission/glide.py AirfieldReachability.as_dict
type GlideIn = { altitude_ft?: number; glide_ratio?: number; sink_rate_fpm?: number; time_aloft_min?: number;
  still_air_range_km?: number | null; reachable_count?: number; recommended_diversion?: null | string | { name?: string; airfield_id?: string }; reachable_airfields?: GlideField[] };
type WorkOrder = { title?: string; fault_id?: string; ata_chapter?: string };

/** v1 state message -> survey frame. Missing values stay undefined/null (the survey shows a dash). */
export function toSurveyFrame(m: StateMessage): EngineFrame {
  const readings = m.readings ?? {};
  const channels: Record<string, number> = {};
  const cht: number[] = [];
  const egt: number[] = [];
  for (const [k, r] of Object.entries(readings)) {
    if (r.value == null) continue;
    const cyl = /^(cht|egt)\[(\d+)\]$/.exec(k);
    if (cyl) (cyl[1] === 'cht' ? cht : egt)[Number(cyl[2]) - 1] = r.value;
    else channels[k] = r.value;
  }
  const det = (m.detections ?? null) as Det | null;
  const prog = (m.prognostics ?? null) as Prog | null;
  const rul = prog?.rul;
  const rel = (m.reliability ?? null) as Rel | null;
  const g = (m.glide ?? null) as GlideIn | null;
  // the maintenance directive is the open work order the twin raised from its own evidence (never the injected fault)
  const wo = (m.maintenance ?? []).filter((w) => w.fault_id && w.status !== 'SIGNED_OFF').slice(-1)[0] as WorkOrder | undefined;
  const diagnosis = wo
    ? { fault_name: String(wo.title ?? wo.fault_id), ata_chapter: String(wo.ata_chapter ?? '-'), severity: m.status.level }
    : m.status.level === 'GO' ? { fault_name: '', ata_chapter: NO_ACTION_ATA, severity: 'GO' } : null;
  return {
    engine_id: m.engine_id, t: m.sim_time_s, source: m.source ?? 'SIM', evidence_class: m.evidence_class ?? 'SIMULATION',
    channels, cht, egt,
    detection: det ? { scores: det.scores ?? {}, ratios: det.ratios ?? {}, raw_alarm: !!det.raw_alarm, confirmed: !!det.confirmed,
      top_channels: det.top_channels ?? [] } : null,
    heavy: (det?.candidate as EngineFrame['heavy']) ?? null,
    diagnosis,
    prognostics: prog ? {
      damage: prog.damage,
      rul: rul && rul.status === 'OK' ? { rul_point: rul.rul_h, rul_p_lower: rul.rul_lower_h, rul_p_upper: rul.rul_upper_h,
        nominal_coverage: rul.coverage_target } : undefined,
    } : null,
    reliability: rel && typeof rel.mission_reliability === 'number'
      ? { mission_reliability: rel.mission_reliability, limiting_component: rel.limiting_component, mission_hours: rel.mission_hours } : null,
    glide: g ? {
      altitude_ft: g.altitude_ft, ld_ratio: g.glide_ratio, sink_rate_fpm: g.sink_rate_fpm, time_aloft_min: g.time_aloft_min,
      glide_range_nm: g.still_air_range_km == null ? undefined : g.still_air_range_km / KM_PER_NM,
      reachable_count: g.reachable_count, recommended_diversion: g.recommended_diversion,
      airfields: (g.reachable_airfields ?? []).map((a) => ({ ...a, distance_nm: a.distance_km / KM_PER_NM })),
    } : null,
  };
}
