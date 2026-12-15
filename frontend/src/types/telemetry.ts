/**
 * TypeScript Data Contracts for Rotax 912 iS MALE UAV Digital Twin
 * DRDO / iDEX Problem Statement ID: 26054
 */

export interface EngineTelemetry {
  ENGINE_RPM: number;
  PROP_RPM: number;
  TPS: number;
  CHT_1: number;
  CHT_2: number;
  CHT_3: number;
  CHT_4: number;
  EGT_1: number;
  EGT_2: number;
  EGT_3: number;
  EGT_4: number;
  OIL_PRESS: number;
  OIL_TEMP: number;
  FUEL_FLOW: number;
  FUEL_RAIL_P: number;
  MAP: number;
  VIB_GEARBOX_RMS: number;
  BUS_VOLTAGE: number;
  BATTERY_CURRENT: number;
  FADEC_ACTIVE_LANE: string;
  ALTITUDE_FT: number;
  OAT_C: number;
  TAS_KNOTS: number;
  FLIGHT_PHASE: string;
  THEATER: string;
  INJ_TIMING_BTDC?: number;
  INJ_PULSE_WIDTH_MS?: number;
  IGN_TIMING_BTDC?: number;
  LAMBDA_AFR?: number;
  BSFC_G_KWH?: number;
  POWER_KW?: number;
  THERMAL_EFFICIENCY?: number;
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
  propulsion: number;
  fuel_system: number;
  electrical: number;
  thermal: number;
  mechanical: number;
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

export interface MissionReliability {
  mission_reliability: number;
  limiting_component: string;
  limiting_component_survival: number;
  mission_hours: number;
}

export interface AnalyticsState {
  residuals: Record<string, number>;
  anomaly_score: number | null;            // null = no detector score yet (NO DATA)
  health_index: number | null;             // worst subsystem from measured residuals; null = NO DATA
  diagnosed_fault_id: number | null;       // legacy 1-8 id of the confident diagnosis, if it has one
  diagnosed_fault_code?: string | null;    // registry id (F01-F37, S01-S07) of the confident diagnosis
  diagnosed_fault_name: string | null;
  diagnosed_confidence: number | null;
  target_3d_mesh: string;
  target_parts: string[];
  ata_chapter: string;
  subsystem: string;
  severity: string;
  root_cause: string;
  prescriptive_action: string;
  emergency_checklist: string[];
  maintenance_order: string;
  go_no_go: 'GO' | 'CAUTION' | 'NO-GO';
  go_no_go_reason: string;
  rul_p10_hours: number | null;            // null = no RUL model / no estimate (NO DATA)
  rul_p50_hours: number;
  limiting_component?: string | null;
  planned_sortie_hours?: number;
  rul_by_component?: Record<string, ComponentRUL>;
  sensor_sanity?: SensorSanity;
  early_warning_trend?: EarlyWarningTrend | null;
  twin_validity?: TwinValidity;
  glide_assessment?: GlideAssessment;
  mission_reliability?: MissionReliability;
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
  timestamp: number;
  sortie_id: string;
  is_engine_running: boolean;
  active_commanded_fault_id: number;
  active_commanded_fault_name: string;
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
