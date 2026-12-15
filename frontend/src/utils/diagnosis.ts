import type { AnalyticsState } from '../types/telemetry';

/** True when the twin has a confident diagnosis (any registry fault, not only the eight legacy ids). */
export const isDiagnosed = (a: Pick<AnalyticsState, 'diagnosed_fault_code' | 'diagnosed_fault_id'>): boolean =>
  Boolean(a.diagnosed_fault_code) || (a.diagnosed_fault_id != null && a.diagnosed_fault_id > 0);
