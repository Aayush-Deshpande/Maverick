/* Generated from configs/schema/state.schema.json by npm run gen:types (card M0-05). Do not edit. */

export type Channel = string | null;
/**
 * resolved component ids (training mode display only, D5)
 */
export type Components = string[];
export type Cylinder = number | null;
export type FaultId = string;
export type Kind = "PHYSICAL" | "SENSOR";
export type MarkerFor = string | null;
export type Name = string;
export type RampS = number;
export type Severity = number;
export type Simulated = boolean;
export type Source = string;
export type T0S = number;
export type Uuid = string;
export type ActiveFaults = ActiveFaultOut[];
export type Acknowledged = boolean;
/**
 * operator action (U3: every alert has one)
 */
export type Action = string;
export type Active = boolean;
export type Channel1 = string | null;
export type Code = string;
export type Count = number;
export type FaultId1 = string | null;
export type FirstS = number;
/**
 * root cause: the fault id of a hypothesis, else the channel's subsystem
 */
export type Group = string;
export type Id = string;
export type LastS = number;
export type Level = "NO-GO" | "CAUTION" | "ADVISORY";
export type ShelvedUntil = number | null;
export type Text = string;
export type Alerts = AlertOut[];
export type Detections = {
  [k: string]: unknown;
} | null;
export type EngineId = string;
export type EngineState = ("OFF" | "CRANKING" | "RUNNING" | "DEGRADED" | "FAILED" | "CALIBRATING") | null;
export type Seq = number;
export type Source1 = string | null;
export type TS = number;
export type Text1 = string;
export type Type = string;
export type EventsSince = EventOut[];
export type EvidenceClass = "SIMULATION" | "PUBLIC_PROXY" | "REAL_FLIGHT";
/**
 * engine-out glide reachability from the current position (M5-09); null = no altitude
 */
export type Glide = {
  [k: string]: unknown;
} | null;
export type ComponentId = string;
export type Level1 = "NO-GO" | "CAUTION" | "ADVISORY" | "SENSOR" | "INJECTED";
export type MarkerFor1 = string | null;
export type Nodes = string[];
export type Reason = string;
export type Highlights = Highlight[];
export type Channel2 = string | null;
export type Channel3 = string;
export type Z = number;
export type Contradicting = Evidence[];
export type Cylinder1 = number | null;
export type FaultId2 = string | null;
/**
 * ambiguity group: hypotheses these channels cannot tell apart
 */
export type Group1 = string | null;
export type Kind1 = "NOMINAL" | "PROCESS" | "SENSOR";
export type Name1 = string;
export type Posterior = number | null;
/**
 * estimated severity relative to the calibrated signature
 */
export type Severity1 = number | null;
export type Supporting = Evidence[];
export type Hypotheses = Hypothesis[];
/**
 * wall seconds since the last complete message set; null = none yet
 */
export type AgeS = number | null;
export type BusAlerts = number;
export type Error = string | null;
export type Frames = number;
/**
 * message sets with a missing message
 */
export type Incomplete = number;
export type LearnedFrames = number;
export type NeededFrames = number;
/**
 * what the sender says about itself; null = it does not say
 */
export type SimulatedEngine = boolean | null;
export type State = "WAITING" | "LEARNING" | "LIVE" | "STALE";
export type Maintenance = {
  [k: string]: unknown;
}[];
/**
 * mission executive progress (M5); null = manual flight
 */
export type Mission = {
  [k: string]: unknown;
} | null;
export type Prognostics = {
  [k: string]: unknown;
} | null;
export type RateHzActual = number | null;
export type AgeMs = number | null;
export type Quality = "OK" | "SUSPECT" | "QUARANTINED" | "VIRTUAL" | "NO_DATA";
export type Unit = string;
/**
 * null when there is no data (never a default)
 */
export type Value = number | null;
export type Reliability = {
  [k: string]: unknown;
} | null;
export type SchemaVersion = 1;
/**
 * same answer as the leading hypothesis; null when unfamiliar or nothing leads
 */
export type Agrees = boolean | null;
/**
 * false: the pattern resembles no remembered fault closely enough
 */
export type Familiar = boolean;
/**
 * examples learned from signed-off repairs since start-up
 */
export type LearnedExamples = number;
export type Channel4 = string | null;
export type Cylinder2 = number | null;
export type FaultId3 = string;
export type Kind2 = "PROCESS" | "SENSOR";
export type Name2 = string;
export type Similarity = number;
export type Matches = MemoryMatch[];
export type Method = string;
export type Seq1 = number;
export type SimTimeS = number;
export type Source2 = "SIM" | "REPLAY" | "CAN" | "MAVLINK";
export type Acknowledged1 = boolean;
export type Latched = boolean;
/**
 * UNKNOWN until the status evaluator (card M2-01) runs
 */
export type Level2 = "ENGINE_OFF" | "GO" | "ADVISORY" | "CAUTION" | "NO-GO" | "UNKNOWN";
export type Channel5 = string | null;
export type Code1 = string;
export type FaultId4 = string | null;
export type Limit = number | null;
export type Text2 = string;
export type Value1 = number | null;
export type Reasons = Reason1[];
export type TimeScale = number | null;
export type Kind3 = "IGNITION" | "INJECTION";
/**
 * the engine's nominal timing (configs/engines); null when unknown
 */
export type NominalBtdc = number | null;
/**
 * degrees before top dead centre; null when the ECU does not report it
 */
export type ValueBtdc = number | null;
export type Twin = {
  [k: string]: unknown;
} | null;
export type WallTimeIso = string;

export interface StateMessage {
  active_faults?: ActiveFaults;
  alerts?: Alerts;
  derived?: Derived;
  detections?: Detections;
  engine_id: EngineId;
  engine_state?: EngineState;
  environment?: Environment;
  events_since?: EventsSince;
  evidence_class?: EvidenceClass;
  glide?: Glide;
  highlights?: Highlights;
  hypotheses?: Hypotheses;
  levers?: Levers;
  link?: LinkState | null;
  maintenance?: Maintenance;
  master?: Master;
  mission?: Mission;
  prognostics?: Prognostics;
  rate_hz_actual?: RateHzActual;
  readings?: Readings;
  reliability?: Reliability;
  residuals?: Residuals;
  schema_version?: SchemaVersion;
  second_opinion?: SecondOpinion | null;
  seq: Seq1;
  sim_time_s: SimTimeS;
  source?: Source2;
  status: Status;
  time_scale?: TimeScale;
  timing?: Timing | null;
  twin?: Twin;
  vibration_orders?: VibrationOrders;
  virtual_sensors?: VirtualSensors;
  wall_time_iso: WallTimeIso;
}
export interface ActiveFaultOut {
  channel?: Channel;
  components?: Components;
  cylinder?: Cylinder;
  fault_id: FaultId;
  kind: Kind;
  marker_for?: MarkerFor;
  name: Name;
  ramp_s: RampS;
  severity: Severity;
  simulated: Simulated;
  source: Source;
  t0_s: T0S;
  uuid: Uuid;
}
export interface AlertOut {
  acknowledged: Acknowledged;
  action: Action;
  active: Active;
  channel?: Channel1;
  code: Code;
  count: Count;
  fault_id?: FaultId1;
  first_s: FirstS;
  group: Group;
  id: Id;
  last_s: LastS;
  level: Level;
  shelved_until?: ShelvedUntil;
  text: Text;
}
export interface Derived {
  [k: string]: number | null;
}
export interface Environment {
  [k: string]: number | null;
}
export interface EventOut {
  seq: Seq;
  source?: Source1;
  t_s: TS;
  text: Text1;
  type: Type;
}
export interface Highlight {
  component_id: ComponentId;
  level: Level1;
  marker_for?: MarkerFor1;
  nodes: Nodes;
  reason: Reason;
}
export interface Hypothesis {
  channel?: Channel2;
  contradicting?: Contradicting;
  cylinder?: Cylinder1;
  fault_id: FaultId2;
  group?: Group1;
  kind?: Kind1;
  name: Name1;
  posterior?: Posterior;
  severity?: Severity1;
  supporting?: Supporting;
}
export interface Evidence {
  channel: Channel3;
  z: Z;
}
export interface Levers {
  [k: string]: number | null;
}
/**
 * An engine that is only listened to on a bus (D104). Null for the simulator inside the server.
 */
export interface LinkState {
  age_s: AgeS;
  bus_alerts: BusAlerts;
  error?: Error;
  frames: Frames;
  incomplete: Incomplete;
  learned_frames: LearnedFrames;
  needed_frames: NeededFrames;
  simulated_engine: SimulatedEngine;
  state: State;
}
/**
 * master warning / caution (unacknowledged)
 */
export interface Master {
  [k: string]: boolean;
}
export interface Readings {
  [k: string]: Reading;
}
export interface Reading {
  age_ms?: AgeMs;
  quality?: Quality;
  unit: Unit;
  value: Value;
}
export interface Residuals {
  [k: string]: number;
}
/**
 * Fly-inspired fault memory (D92): advice beside the hypotheses; status, alarms and work orders ignore it.
 */
export interface SecondOpinion {
  agrees?: Agrees;
  familiar: Familiar;
  learned_examples?: LearnedExamples;
  matches?: Matches;
  method: Method;
}
export interface MemoryMatch {
  channel?: Channel4;
  cylinder?: Cylinder2;
  fault_id: FaultId3;
  kind: Kind2;
  name: Name2;
  similarity: Similarity;
}
export interface Status {
  acknowledged?: Acknowledged1;
  latched?: Latched;
  level: Level2;
  reasons?: Reasons;
}
export interface Reason1 {
  channel?: Channel5;
  code: Code1;
  fault_id?: FaultId4;
  limit?: Limit;
  text: Text2;
  value?: Value1;
}
/**
 * Combustion timing the engine control unit reports: ignition on spark engines, start of injection on diesels.
 */
export interface Timing {
  kind: Kind3;
  nominal_btdc: NominalBtdc;
  value_btdc: ValueBtdc;
}
export interface VibrationOrders {
  [k: string]: number;
}
export interface VirtualSensors {
  [k: string]: number;
}
