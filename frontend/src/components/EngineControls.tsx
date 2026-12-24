import React, { useEffect, useState } from 'react';
import { Power, Gauge, Mountain, Thermometer, Compass, Sliders } from 'lucide-react';
import { UnifiedTelemetryState, ControlCommand } from '../types/telemetry';
import { useEngineConfig } from '../hooks/useEngineConfig';
import { PanelInfoModal } from './PanelInfoModal';

/* Levers and mission profiles of the focus engine (Phase 2). Lever positions shown are the runtime's own (state
   message); a missing value is NO DATA, never a preset. Mission profiles come from configs/missions via the API and
   replace the old regime buttons, which the server never implemented. */

interface MissionInfo { id: string; title: string; engines: string | string[]; duration_s: number; ps_item?: string | null }

interface EngineControlsProps {
  state: UnifiedTelemetryState;
  onCommand: (cmd: ControlCommand) => void;
  serverUrl: string;
  mission: Record<string, unknown> | null;
  onMission: (action: 'START' | 'ABORT', missionId?: string) => void;
  leverRanges: Record<string, [number | null, number | null]> | null;   // the lever endpoint's own bounds
}

const THROTTLE_STOPS = [25, 50, 75, 100];          // lever positions in %, shortcuts for the slider (not engine data)

export const EngineControls: React.FC<EngineControlsProps> = ({ state, onCommand, serverUrl, mission, onMission, leverRanges }) => {
  const cfg = useEngineConfig(serverUrl, state.engine_id);
  const [missions, setMissions] = useState<MissionInfo[]>([]);
  const [missionId, setMissionId] = useState('');
  const isEngineOn = state.is_engine_running;
  const throttle = state.telemetry.TPS;
  const altitude = state.telemetry.ALTITUDE_FT;
  const oat = state.telemetry.OAT_C;
  const range = (k: string) => leverRanges?.[k] ?? [null, null];
  const engineMaxAlt = typeof cfg?.max_operating_altitude_ft === 'number' ? cfg.max_operating_altitude_ft : null;
  const altHi = range('altitude_ft')[1];
  // the engine's certified ceiling when its config has one, else the lever endpoint's bound
  const maxAlt = engineMaxAlt != null && altHi != null ? Math.min(engineMaxAlt, altHi) : altHi;

  useEffect(() => {
    let active = true;
    fetch(`${serverUrl}/api/v1/missions`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() : { missions: [] }))
      .then((d) => { if (active) setMissions(d.missions ?? []); })
      .catch(() => { if (active) setMissions([]); });
    return () => { active = false; };
  }, [serverUrl]);

  const available = missions.filter((m) => m.engines === 'ALL' || (Array.isArray(m.engines) && m.engines.includes(state.engine_id ?? '')));
  const flying = mission && mission.state === 'RUNNING';

  return (
    <div className="surface-panel  p-4 sm:p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-surface-border pb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-sm bg-accent-dim flex items-center justify-center text-accent">
            <Gauge className="w-3.5 h-3.5" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="text-xs font-semibold text-white">Flight Deck &amp; Propulsion Controls</h2>
              <PanelInfoModal
                title="Flight Deck & Propulsion Controls"
                subtitle="Levers and mission profiles"
                description="Throttle, pressure altitude and outside air temperature are the levers of the simulated engine. The engine model takes them, computes the intake air state from the International Standard Atmosphere and the engine's own induction (normally aspirated or turbocharged), and every screen sees the result. A mission profile flies a timed sequence of phases (climb, cruise, loiter, descent) from configs/missions."
                formula={`ISA pressure: P = 101.325 · (1 − 2.25577e-5 · h_ft)^5.25588 kPa
Air density:  ρ = P / (R_air · T)
Power follows the charge mass: P_ind ∝ ρ_charge · V_d · rpm · η (engine model)`}
                calculationSteps={[
                  { label: 'Levers', detail: 'POST /api/v1/engines/{id}/levers with the same ranges as the engine console.' },
                  { label: 'Atmosphere', detail: 'ISA pressure at the lever altitude, temperature from the OAT lever.' },
                  { label: 'Induction', detail: 'Turbo engines hold manifold pressure up to their critical altitude; normally aspirated engines lose it with density.' },
                  { label: 'Mission', detail: 'POST /api/v1/engines/{id}/mission starts or aborts a profile; its phases drive the levers.' },
                ]}
                sensorInputs={['throttle', 'altitude_ft', 'oat_c']}
                thresholds={`Lever bounds from the lever endpoint${engineMaxAlt ? `; altitude capped at this engine's max operating altitude, ${engineMaxAlt.toLocaleString()} ft` : ''}`}
                provenance="ICAO Doc 7488 standard atmosphere; engine limits from configs/engines"
              />
            </div>
            <p className="text-xs text-slate-500">{cfg?.display_name ?? state.engine_id ?? 'engine'}</p>
          </div>
        </div>

        <button
          onClick={() => onCommand({ action: isEngineOn ? 'STOP_ENGINE' : 'START_ENGINE' })}
          className={`flex items-center gap-2 px-3 py-1.5 rounded-sm text-xs font-medium transition-all duration-150 active:scale-95 cursor-pointer ${
            isEngineOn
              ? 'bg-critical-dim text-critical border border-critical-muted hover:bg-critical-dim/70'
              : 'bg-success-dim text-success border border-success-muted hover:bg-success-dim/70'
          }`}
        >
          <Power className="w-3.5 h-3.5" />
          <span>{isEngineOn ? 'Engine cutoff' : 'Ignition start'}</span>
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-3 bg-white/[0.03] p-3.5 rounded-sm border border-surface-border">
          <div className="flex justify-between items-center text-xs">
            <span className="text-slate-400 flex items-center gap-1.5 font-medium">
              <Sliders className="w-3.5 h-3.5 text-slate-500" />
              Throttle
            </span>
            <span className="text-base font-semibold font-mono text-white">{throttle != null ? `${throttle.toFixed(0)}%` : 'NO DATA'}</span>
          </div>
          <input
            type="range" min="0" max="100" step="1" value={throttle ?? ''}
            disabled={!isEngineOn || throttle == null || !!flying}
            onChange={(e) => onCommand({ action: 'SET_THROTTLE', throttle: parseFloat(e.target.value) })}
            aria-label="Throttle"
            className="w-full h-1.5 bg-surface-card rounded-full appearance-none cursor-pointer disabled:opacity-30 transition-opacity"
          />
          <div className="grid grid-cols-4 gap-1.5 pt-1">
            {THROTTLE_STOPS.map((v) => (
              <button key={v} disabled={!isEngineOn || !!flying} onClick={() => onCommand({ action: 'SET_THROTTLE', throttle: v })}
                className={`py-1.5 px-2 text-xs rounded-sm border transition-colors disabled:opacity-30 font-mono ${
                  throttle != null && Math.abs(throttle - v) < 1 ? 'border-accent-muted text-accent bg-accent-dim font-medium'
                    : 'bg-surface-card border-surface-border text-slate-400 hover:text-white hover:border-surface-border-strong'}`}>
                {v}%
              </button>
            ))}
          </div>
          {flying && <p className="text-xs text-slate-500">The mission profile is flying the levers; abort it to fly manually.</p>}
        </div>

        <div className="space-y-3 bg-white/[0.03] p-3.5 rounded-sm border border-surface-border">
          <div className="flex items-center justify-between text-xs">
            <span className="text-slate-400 flex items-center gap-1.5 font-medium">
              <Compass className="w-3.5 h-3.5 text-slate-500" />
              Mission profile
            </span>
            <span className="text-xs font-mono text-accent">{flying ? `${String(mission?.title ?? '')} · ${String(mission?.phase ?? '')}` : 'manual'}</span>
          </div>
          <div className="flex gap-1.5">
            <select value={missionId} onChange={(e) => setMissionId(e.target.value)} aria-label="Mission profile"
              className="flex-1 min-w-0 bg-surface-card border border-surface-border rounded-sm px-2 py-1.5 text-xs text-slate-200">
              <option value="">{available.length ? 'Choose a profile' : 'No profile for this engine'}</option>
              {available.map((m) => <option key={m.id} value={m.id}>{m.title} ({Math.round(m.duration_s / 60)} min)</option>)}
            </select>
            <button disabled={!missionId || !isEngineOn || !!flying} onClick={() => onMission('START', missionId)}
              className="rounded-sm border border-surface-border px-3 text-xs font-mono text-slate-200 disabled:opacity-40 hover:bg-white/5">Fly</button>
            <button disabled={!flying} onClick={() => onMission('ABORT')}
              className="rounded-sm border border-surface-border px-3 text-xs font-mono text-slate-200 disabled:opacity-40 hover:bg-white/5">Abort</button>
          </div>

          <div className="grid grid-cols-2 gap-3 pt-1">
            <div className="space-y-1 bg-surface-card p-2 rounded-sm border border-surface-border">
              <div className="flex flex-wrap justify-between gap-x-1 text-xs">
                <span className="text-slate-400 flex items-center gap-1"><Mountain className="w-3 h-3 text-slate-500" />Altitude</span>
                <span className="text-white font-mono font-medium whitespace-nowrap">{altitude != null ? `${(altitude / 1000).toFixed(1)}k ft` : 'NO DATA'}</span>
              </div>
              <input
                type="range" min={range('altitude_ft')[0] ?? undefined} max={maxAlt ?? undefined} step="500" value={altitude ?? ''}
                disabled={altitude == null || maxAlt == null || !!flying} aria-label="Altitude"
                onChange={(e) => onCommand({ action: 'SET_ALTITUDE', altitude_ft: parseFloat(e.target.value) })}
                className="w-full h-1 bg-surface rounded-full appearance-none cursor-pointer disabled:opacity-30"
              />
            </div>
            <div className="space-y-1 bg-surface-card p-2 rounded-sm border border-surface-border">
              <div className="flex justify-between text-xs">
                <span className="text-slate-400 flex items-center gap-1"><Thermometer className="w-3 h-3 text-slate-500" />OAT</span>
                <span className="text-white font-mono font-medium">{oat != null ? `${oat.toFixed(0)}°C` : 'NO DATA'}</span>
              </div>
              <input
                type="range" min={range('oat_c')[0] ?? undefined} max={range('oat_c')[1] ?? undefined} step="1" value={oat ?? ''}
                disabled={oat == null || leverRanges == null || !!flying} aria-label="Outside air temperature"
                onChange={(e) => onCommand({ action: 'SET_OAT', oat_c: parseFloat(e.target.value) })}
                className="w-full h-1 bg-surface rounded-full appearance-none cursor-pointer disabled:opacity-30"
              />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
