import type { StateMessage } from '../api/state';
/**
 * TypeScript Data Contracts for Rotax 912 iS MALE UAV Digital Twin
 * DRDO / iDEX Problem Statement ID: 26054
 */

export interface EngineTelemetry {
  ENGINE_RPM: number | null;
  PROP_RPM: number | null;
  TPS: number | null;
  CHT_1: number | null;
  CHT_2: number | null;
  CHT_3: number | null;
  CHT_4: number | null;
  EGT_1: number | null;
  EGT_2: number | null;
  EGT_3: number | null;
  EGT_4: number | null;
  OIL_PRESS: number | null;
  OIL_TEMP: number | null;
  FUEL_FLOW: number | null;
  FUEL_RAIL_P: number | null;
  MAP: number | null;
  VIB_GEARBOX_RMS: number | null;
  BUS_VOLTAGE: number | null;
  BATTERY_CURRENT: number | null;
  FADEC_ACTIVE_LANE: string | null;
  ALTITUDE_FT: number | null;
  OAT_C: number | null;
  TAS_KNOTS: number | null;
  FLIGHT_PHASE: string | null;
  THEATER: string | null;
  INJ_TIMING_BTDC?: number | null;
  INJ_PULSE_WIDTH_MS?: number | null;
  IGN_TIMING_BTDC?: number | null;
  LAMBDA_AFR?: number | null;
  BSFC_G_KWH?: number | null;
  POWER_KW?: number | null;
  THERMAL_EFFICIENCY?: number | null;
  vibration_orders?: Record<string, number>;
  virtual_sensors?: Record<string, number>;
}

export interface EarlyWarningTrend {
  channel: string;
  drift_rate_per_hr: number;
  time_to_threshold_min: number;
  alert_level: string;
  message: string;
}

export interface SubsystemHealth {
  propulsion: number | null;
  fuel_system: number | null;
  electrical: number | null;
  thermal: number | null;
  mechanical: number | null;
}

export interface AIDiagnosis {
  status: 'IDLE' | 'THINKING' | 'READY' | 'ERROR';
  fault_name: string;
  explanation: string;
  citations: string[];
}

export interface SensorSanity {
  all_sensors_valid: boolean;
  drift_detected: boolean;
  failed_channels: string[];
  suppressed_anomaly: boolean;
  advisory: string;
}

export interface ComponentRUL {
  rul_p10_hours: number;
  rul_p50_hours: number;
  rul_p90_hours: number;
  confidence: number;
}

export interface ReachableAirfield {
  airfield_id: string;
  name: string;
  distance_km: number;
  alt_required_ft: number;
  alt_margin_ft: number;
  glide_time_min: number;
  terrain_checked: boolean;
  min_terrain_clearance_ft: number | null;
  is_reachable: boolean;
  status: string;
}

export interface GlideAssessment {
  altitude_ft: number;
  propeller_feathered: boolean;
  glide_ratio: number;
  speed_best_glide_kt: number;
  sink_rate_fpm: number;
  still_air_range_km: number;
  time_aloft_min: number;
  headwind_kt: number;
  reachable_count: number;
  recommended_diversion?: ReachableAirfield | null;
  reachable_airfields: ReachableAirfield[];
}

export interface TwinValidity {
  verdict: string;
  nis_chi2: number;
  whiteness_p_value: number;
  explanation: string;
  attribution: string;
}

/** backend/mission/outlook.py: what is known about finishing the mission. */
export interface MissionOutlook {
  no_limit_probability: number;                // no engine limit reached before the end, from the present trends
  mission_reliability: number | null;          // chance of no power loss for an average healthy engine; null = see the basis
  mission_reliability_low: number | null;
  mission_reliability_high: number | null;
  mission_reliability_basis: string | null;
  limiting_component: string | null;
  stressed_parts: Array<{ part: string; fault_id: string; mechanism: string }>;
  mission_hours: number;
  ci_lower?: number;
  ci_upper?: number;
  n_trials?: number;
  method?: string;
  mission_profile?: string;
}

/** backend/prognose/life_use.py: rate of use against the healthy engine in the same flight condition (1 = normal). */
export interface PartLifeUse {
  part: string;
  rate: number | null;
  equivalent_h: number;
  observed_h: number;
  provisional: boolean;
}

export interface AnalyticsState {
  residuals: Record<string, number>;
  anomaly_score: number | null;            // null = no detector score yet (NO DATA)
  health_index: number | null;             // worst subsystem from measured residuals; null = NO DATA
  diagnosed_fault_id: number | null;       // legacy 1-8 id of the confident diagnosis, if it has one
  diagnosed_fault_code?: string | null;    // registry id (F01-F37, S01-S07) of the confident diagnosis
  diagnosed_fault_name: string | null;
  diagnosed_confidence: number | null;
  target_3d_mesh: string | null;
  target_parts: string[];
  rul_p90_hours?: number | null;
  rul_coverage_target?: number | null;
  rul_assumes_repair_of?: string[];
  time_to_limit?: Array<{ channel: string; limit: number; time_to_limit_s: number; low_s: number; high_s: number }>;
  hypotheses?: Array<{ fault_id: string | null; name: string; posterior?: number | null; cylinder?: number | null; channel?: string | null; group?: string | null }>;
  ata_chapter: string | null;
  subsystem: string | null;
  severity: string | null;
  root_cause: string | null;
  prescriptive_action: string | null;
  emergency_checklist: string[];
  maintenance_order: string | null;
  go_no_go: 'ENGINE_OFF' | 'GO' | 'ADVISORY' | 'CAUTION' | 'NO-GO' | 'UNKNOWN' | null;
  go_no_go_reason: string | null;
  rul_p10_hours: number | null;            // null = no RUL model / no estimate (NO DATA)
  rul_p50_hours: number | null;
  limiting_component?: string | null;
  planned_sortie_hours?: number | null;
  rul_by_component?: Record<string, ComponentRUL>;
  sensor_sanity?: SensorSanity;
  early_warning_trend?: EarlyWarningTrend | null;
  twin_validity?: TwinValidity;
  glide_assessment?: GlideAssessment;
  mission_outlook?: MissionOutlook;
  life_use?: PartLifeUse[];
  threshold_baseline?: {
    conventional_breached: boolean;
    breached_parameters: string[];
    conventional_breach_timestamp?: number | null;
    twin_detect_timestamp?: number | null;
    lead_time_sec?: number | null;
    conventional_thresholds?: Record<string, number>;
  };
  conformal_rul?: Record<string, {
    rul_p10_hours: number;
    rul_p50_hours: number;
    rul_p90_hours: number;
    confidence_level: number;
    coverage_guarantee: string;
    calibrated?: boolean;
  }>;
  subsystem_health?: SubsystemHealth;
  causal_chain?: string[];
  ai_diagnosis?: AIDiagnosis;
}

export interface UnifiedTelemetryState {
  engine_id?: string;
  v1?: StateMessage;                       // the v1 state message this view was mapped from (src/utils/v1ToTactical.ts)
  timestamp: number;
  sortie_id: string | null;
  is_engine_running: boolean;
  active_commanded_fault_id: number | null;
  active_commanded_fault_name: string | null;
  active_faults?: Array<{ fault_id: string; name?: string; cylinder?: number | null; channel?: string | null }>;
  telemetry: EngineTelemetry;
  analytics: AnalyticsState;
}

export type GCSRole = 'OPERATOR' | 'PROPULSION_ENGINEER' | 'MAINTENANCE_CREW';

export interface ControlCommand {
  action: 'START_ENGINE' | 'STOP_ENGINE' | 'SET_FAULT' | 'CLEAR_FAULT' | 'SET_THROTTLE' | 'SET_ALTITUDE' | 'SET_OAT' | 'SET_REGIME' | 'SET_ROLE' | 'EXPORT_DEBRIEF';
  fault_id?: number;          // legacy 1-8
  fault_code?: string;        // registry id (F01-F37, S01-S07), preferred
  cylinder?: number;
  channel?: string;
  severity?: number;
  ramp_duration_sec?: number;
  throttle?: number;
  altitude_ft?: number;
  oat_c?: number;
  region?: string;
  regime?: string;
  role?: GCSRole;
}
