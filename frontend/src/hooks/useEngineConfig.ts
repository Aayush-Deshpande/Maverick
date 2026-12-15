/* An engine's config (GET /api/v1/engines/{id}/config: limits, ratios, provenance from configs/engines/*.json),
   fetched once per engine and shared by every panel. Panels read limits from here, never from literals. */
import { useEffect, useState } from 'react';

export interface LimitSpec {
  unit?: string;
  warning_low?: number;
  warning_high?: number;
  normal?: [number, number];
  per_cylinder?: boolean;
  ref?: string;
}

export interface EngineConfig {
  engine_id: string;
  display_name: string;
  gearbox_ratio?: number | null;
  rated_power_kw?: number | null;
  rated_rpm?: number | null;
  max_continuous_rpm?: number | null;
  idle_rpm?: number | null;
  overspeed_rpm?: number | null;
  tbo_hours?: number | null;
  nominal_bsfc_g_kwh?: number | null;
  ecu_lanes?: number | null;
  limits: Record<string, LimitSpec>;
  [k: string]: unknown;
}

const cache = new Map<string, Promise<EngineConfig | null>>();

export function fetchEngineConfig(serverUrl: string, engineId: string): Promise<EngineConfig | null> {
  const key = `${serverUrl}|${engineId}`;
  if (!cache.has(key)) {
    cache.set(key, fetch(`${serverUrl}/api/v1/engines/${encodeURIComponent(engineId)}/config`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() as Promise<EngineConfig> : null))
      .catch(() => { cache.delete(key); return null; }));
  }
  return cache.get(key)!;
}

export function useEngineConfig(serverUrl: string, engineId: string | null | undefined): EngineConfig | null {
  const [cfg, setCfg] = useState<EngineConfig | null>(null);
  useEffect(() => {
    if (!engineId) { setCfg(null); return; }
    let active = true;
    void fetchEngineConfig(serverUrl, engineId).then((c) => { if (active) setCfg(c); });
    return () => { active = false; };
  }, [serverUrl, engineId]);
  return cfg && cfg.engine_id === engineId ? cfg : null;
}

/** Where a value sits against its configured limits: CRITICAL outside the warning (red-line) limits, WARNING outside
    the normal band, NOMINAL inside, null when there is no value or no limit to judge it by. */
export function limitStatus(value: number | null | undefined, spec: LimitSpec | undefined): 'NOMINAL' | 'WARNING' | 'CRITICAL' | null {
  if (value == null || !Number.isFinite(value) || !spec) return null;
  if ((spec.warning_low != null && value < spec.warning_low) || (spec.warning_high != null && value > spec.warning_high)) return 'CRITICAL';
  if (spec.normal && (value < spec.normal[0] || value > spec.normal[1])) return 'WARNING';
  if (spec.warning_low == null && spec.warning_high == null && !spec.normal) return null;
  return 'NOMINAL';
}

export function limitText(spec: LimitSpec | undefined): string {
  if (!spec) return 'no limit in config';
  const parts: string[] = [];
  if (spec.normal) parts.push(`normal ${spec.normal[0]}–${spec.normal[1]}`);
  if (spec.warning_low != null) parts.push(`min ${spec.warning_low}`);
  if (spec.warning_high != null) parts.push(`max ${spec.warning_high}`);
  return parts.length ? `${parts.join(', ')} ${spec.unit ?? ''}`.trim() : 'no limit in config';
}
