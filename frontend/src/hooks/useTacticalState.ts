/* The Tactical GCS view of the shared focus engine, read from the one store (src/store/engineStore.ts) fed by /ws/v1.
   No socket of its own and no polling: whichever workspace is open runs the socket, this only maps its messages. */
import { useEffect, useMemo, useState } from 'react';
import { dataAgeMs, useEngineStore } from '../store/engineStore';
import { v1ToTactical, type TacticalConfig } from '../utils/v1ToTactical';
import { useNow } from './useEngineRuntime';

export function useTacticalConfig(serverUrl: string): TacticalConfig | null {
  const [cfg, setCfg] = useState<TacticalConfig | null>(null);
  useEffect(() => {
    let active = true;
    fetch(`${serverUrl}/api/v1/ui/tactical`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() as Promise<TacticalConfig> : null))
      .then((c) => { if (active) setCfg(c); })
      .catch(() => { if (active) setCfg(null); });
    return () => { active = false; };
  }, [serverUrl]);
  return cfg;
}

export function useTacticalState(serverUrl: string, engineId?: string | null) {
  const cfg = useTacticalConfig(serverUrl);
  const focus = useEngineStore((s) => s.focusEngineId);
  const engines = useEngineStore((s) => s.engines);
  const connection = useEngineStore((s) => s.connection);
  const id = engineId ?? (focus && engines[focus] ? focus : Object.keys(engines)[0] ?? null);
  const slot = id ? engines[id] : undefined;
  const now = useNow(500);
  const state = useMemo(() => (slot ? v1ToTactical(slot.state, cfg) : null), [slot, cfg]);
  return {
    state,
    config: cfg,
    engineId: id,
    connection,
    isConnected: connection === 'LIVE',
    dataAgeMs: dataAgeMs(slot, now),
    rateHz: slot?.state.rate_hz_actual ?? null,
  };
}
