/* Tactical GCS view of the v1 state message (Phase 2). The Tactical tabs keep their layout but read the same /ws/v1
   message as every other screen: one socket, one store, the shared focus engine. Every value comes from the message;
   anything it does not carry is null (the panels show NO DATA), never a default (P Part 0 rules 1, 2, 7). The injected
   fault list is used only for the training display (active_faults, target_parts), never for diagnosis or health. */
import type { StateMessage } from '../api/state';
import type { AnalyticsState, EngineTelemetry, GlideAssessment, MissionOutlook, PartLifeUse, SubsystemHealth, UnifiedTelemetryState } from '../types/telemetry';

/** GET /api/v1/ui/tactical (configs/ui/tactical.json + configs/status.json). */
export interface TacticalConfig {
  subsystems: Record<keyof SubsystemHealth, { channels: string[]; prefixes?: string[] }>;
  health_curve: { points: [number, number][]; floor: number };
  hypothesis_posterior_min: number;
  lever_ranges?: Record<string, [number | null, number | null]>;   // LeverRequest bounds (POST .../levers)
}

type Num = number | null;
const num = (v: unknown): Num => (typeof v === 'number' && Number.isFinite(v) ? v : null);
const str = (v: unknown): string | undefined => (typeof v === 'string' ? v : undefined);

/** Piecewise-linear health from the worst |z| (configs/ui/tactical.json health_curve). */
export function healthFromZ(z: number, curve: TacticalConfig['health_curve']): number {
  const pts = curve.points;
  if (z <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i += 1) {
    const [z0, h0] = pts[i - 1];
    const [z1, h1] = pts[i];
    if (z <= z1) return Math.round((h0 + ((z - z0) / (z1 - z0)) * (h1 - h0)) * 100) / 100;
  }
  return curve.floor;
}

/** Subsystem health from the measured residuals only; a subsystem with no measured channel is null (NO DATA). */
export function subsystemHealth(residuals: Record<string, number>, cfg: TacticalConfig): Record<string, Num> {
  const out: Record<string, Num> = {};
  for (const [name, group] of Object.entries(cfg.subsystems)) {
    const zs = Object.entries(residuals)
      .filter(([k]) => group.channels.includes(k) || (group.prefixes ?? []).some((p) => k.startsWith(p)))
      .map(([, z]) => Math.abs(z));
    out[name] = zs.length ? healthFromZ(Math.max(...zs), cfg.health_curve) : null;
  }
  return out;
}

const reading = (m: StateMessage, key: string): Num => num(m.readings?.[key]?.value);

function missionOutlook(rel: Record<string, unknown> | null): MissionOutlook | undefined {
  if (!rel || num(rel.no_limit_probability) === null) return undefined;
  return {
    no_limit_probability: rel.no_limit_probability as number,
    mission_reliability: num(rel.mission_reliability),
    mission_reliability_low: num(rel.mission_reliability_low),
    mission_reliability_high: num(rel.mission_reliability_high),
    mission_reliability_basis: str(rel.mission_reliability_basis) ?? null,
    limiting_component: str(rel.limiting_component) ?? null,
    stressed_parts: (rel.stressed_parts ?? []) as MissionOutlook['stressed_parts'],
    mission_hours: rel.mission_hours as number,
    ci_lower: num(rel.ci_lower) ?? undefined,
    ci_upper: num(rel.ci_upper) ?? undefined,
    n_trials: num(rel.n_trials) ?? undefined,
    method: str(rel.method),
    mission_profile: str(rel.mission_profile),
  };
}

export function v1ToTactical(m: StateMessage, cfg: TacticalConfig | null): UnifiedTelemetryState {
  const env = m.environment ?? {};
  const derived = m.derived ?? {};
  const mission = (m.mission ?? null) as Record<string, unknown> | null;
  const nCyl = Object.keys(m.readings ?? {}).filter((k) => k.startsWith('cht[')).length;

  const telemetry: EngineTelemetry = {
    ENGINE_RPM: reading(m, 'rpm'), PROP_RPM: reading(m, 'prop_rpm'), TPS: num(m.levers?.throttle),
    CHT_1: null, CHT_2: null, CHT_3: null, CHT_4: null, EGT_1: null, EGT_2: null, EGT_3: null, EGT_4: null,
    OIL_PRESS: reading(m, 'oil_p'), OIL_TEMP: reading(m, 'oil_t'),
    FUEL_FLOW: reading(m, 'fuel_flow'),                       // kg/h (the v1 unit)
    FUEL_RAIL_P: reading(m, 'rail_p'), MAP: reading(m, 'map_kpa'),
    VIB_GEARBOX_RMS: null,                                   // no RMS channel: the orders are in vibration_orders
    BUS_VOLTAGE: reading(m, 'bus_v'), BATTERY_CURRENT: reading(m, 'batt_i'),
    FADEC_ACTIVE_LANE: null,
    ALTITUDE_FT: num(env.altitude_ft), OAT_C: num(env.oat_c), TAS_KNOTS: num(env.tas_kt),
    FLIGHT_PHASE: str(mission?.phase) ?? null,
    THEATER: null,
    POWER_KW: num(derived.power_ind_kw_est), BSFC_G_KWH: num(derived.bsfc_ind_g_kwh_est),
    THERMAL_EFFICIENCY: num(derived.thermal_eff_ind_est),
    INJ_TIMING_BTDC: null, INJ_PULSE_WIDTH_MS: null, IGN_TIMING_BTDC: null, LAMBDA_AFR: null,
    vibration_orders: m.vibration_orders ?? {},
    virtual_sensors: m.virtual_sensors ?? {},
  };
  const tel = telemetry as unknown as Record<string, Num>;
  for (let i = 1; i <= nCyl; i += 1) {
    tel[`CHT_${i}`] = reading(m, `cht[${i}]`);
    tel[`EGT_${i}`] = reading(m, `egt[${i}]`);
  }

  // residual z per detector channel, plus the d_-prefixed keys the Tactical panels name channels by
  const residuals: Record<string, number> = { ...(m.residuals ?? {}) };
  const alias: Record<string, string> = { oil_p: 'd_OIL_PRESS', oil_t: 'd_OIL_TEMP', fuel_flow: 'd_FUEL_FLOW',
    map_kpa: 'd_MAP', bus_v: 'd_BUS_VOLTAGE', vib_1X: 'd_VIB_RMS' };
  for (const [k, z] of Object.entries(m.residuals ?? {})) {
    const cyl = /^(cht|egt)_(\d+)$/.exec(k);
    if (cyl) residuals[`d_${cyl[1].toUpperCase()}_${cyl[2]}`] = z;
    else if (alias[k]) residuals[alias[k]] = z;
  }

  // the diagnosis shown is the top hypothesis once it reaches the posterior the status uses
  const hyps = m.hypotheses ?? [];
  const top = hyps[0];
  const posteriorMin = cfg?.hypothesis_posterior_min ?? null;
  const confident = top && top.fault_id && posteriorMin !== null && top.posterior != null && top.posterior >= posteriorMin ? top : null;

  const det = (m.detections ?? null) as { scores?: Record<string, number> } | null;
  const scores = det?.scores ?? {};
  const anomaly = num(scores.mahalanobis) ?? (Object.keys(scores).length ? Math.max(...Object.values(scores)) : null);

  const sub = cfg ? subsystemHealth(m.residuals ?? {}, cfg) : {};
  const subVals = Object.values(sub).filter((v): v is number => v !== null);

  const prog = (m.prognostics ?? {}) as { life_use?: PartLifeUse[]; rul?: Record<string, unknown>; time_to_limit?: AnalyticsState['time_to_limit'] };
  const rul = prog.rul ?? {};
  const rulOk = rul.status === 'OK';
  const rel = (m.reliability ?? null) as Record<string, unknown> | null;

  const parts: string[] = [];
  for (const h of m.highlights ?? []) {
    if (h.level !== 'INJECTED') continue;
    for (const n of h.nodes) if (!parts.includes(n)) parts.push(n);
  }
  const faults = m.active_faults ?? [];
  const reasons = m.status?.reasons ?? [];

  const analytics: AnalyticsState = {
    residuals,
    anomaly_score: anomaly === null ? null : Math.round(anomaly * 1000) / 1000,
    health_index: subVals.length ? Math.min(...subVals) : null,
    subsystem_health: sub as unknown as AnalyticsState['subsystem_health'],
    diagnosed_fault_id: null,
    diagnosed_fault_code: confident?.fault_id ?? null,
    diagnosed_fault_name: confident?.name ?? null,
    diagnosed_confidence: confident?.posterior ?? null,
    hypotheses: hyps.map((h) => ({ fault_id: h.fault_id, name: h.name, posterior: h.posterior ?? null,
      cylinder: h.cylinder ?? null, channel: h.channel ?? null, group: h.group ?? null })),
    target_3d_mesh: null,
    target_parts: parts,
    ata_chapter: null, subsystem: null, severity: null, root_cause: null, prescriptive_action: null,
    emergency_checklist: [], maintenance_order: null,
    go_no_go: m.status?.level ?? null,
    go_no_go_reason: reasons.length ? reasons[0].text : null,
    rul_p10_hours: rulOk ? num(rul.rul_lower_h) : null,
    rul_p50_hours: rulOk ? num(rul.rul_h) : null,
    rul_p90_hours: rulOk ? num(rul.rul_upper_h) : null,
    rul_coverage_target: rulOk ? num(rul.coverage_target) : null,
    rul_assumes_repair_of: rulOk && Array.isArray(rul.assumes_repair_of) ? rul.assumes_repair_of as string[] : [],
    time_to_limit: prog.time_to_limit ?? [],
    limiting_component: str(rel?.limiting_component) ?? null,
    planned_sortie_hours: rel ? num(rel.mission_hours) : null,
    mission_outlook: missionOutlook(rel),
    life_use: prog.life_use,
    glide_assessment: (m.glide ?? undefined) as GlideAssessment | undefined,   // backend/mission/glide.py as_dict
  };

  return {
    engine_id: m.engine_id,
    v1: m,
    timestamp: Date.parse(m.wall_time_iso) / 1000,
    sortie_id: null,
    is_engine_running: m.engine_state === 'RUNNING' || m.engine_state === 'DEGRADED',
    active_commanded_fault_id: null,
    active_commanded_fault_name: faults.length ? faults[faults.length - 1].name : null,
    active_faults: faults.map((f) => ({ fault_id: f.fault_id, name: f.name, cylinder: f.cylinder ?? null, channel: f.channel ?? null })),
    telemetry,
    analytics,
  };
}
