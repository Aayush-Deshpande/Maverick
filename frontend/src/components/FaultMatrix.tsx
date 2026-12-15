import React, { useEffect, useState } from 'react';
import { AlertTriangle, CheckCircle, FileText, Crosshair, Zap, Flame, Fuel, Cog, Battery, Activity } from 'lucide-react';
import { UnifiedTelemetryState, ControlCommand } from '../types/telemetry';
import { PanelInfoModal } from './PanelInfoModal';

interface FaultMatrixProps {
  state: UnifiedTelemetryState;
  onCommand: (cmd: ControlCommand) => void;
  serverUrl: string;
}

/** Registry fault as GET /api/v1/faults?engine= returns it (configs/faults.json). */
interface RegistryFault {
  id: string;
  name: string;
  kind: 'PHYSICAL' | 'SENSOR';
  scope: 'ENGINE' | 'CYLINDER' | 'CHANNEL';
  description?: string;
  legacy_ids?: number[];
  legacy_cylinder?: number | null;
  channel_scope?: string[];
}

/* Presentation only: the eight primary PS-26054 cards keep their place, category and icon; which registry fault each
   card is comes from configs/faults.json legacy_ids, and its name and text from the registry. */
const PRIMARY: Array<{ legacy: number; category: string; icon: React.ReactNode }> = [
  { legacy: 1, category: 'THERMAL', icon: <Flame className="w-3.5 h-3.5" /> },
  { legacy: 2, category: 'FUEL', icon: <Fuel className="w-3.5 h-3.5" /> },
  { legacy: 3, category: 'IGNITION', icon: <Zap className="w-3.5 h-3.5" /> },
  { legacy: 4, category: 'LUBE', icon: <Activity className="w-3.5 h-3.5" /> },
  { legacy: 5, category: 'MECHANICAL', icon: <Cog className="w-3.5 h-3.5" /> },
  { legacy: 6, category: 'EXHAUST', icon: <Flame className="w-3.5 h-3.5" /> },
  { legacy: 7, category: 'ELECTRICAL', icon: <Battery className="w-3.5 h-3.5" /> },
  { legacy: 8, category: 'AVIONICS', icon: <Crosshair className="w-3.5 h-3.5" /> },
];

const injectCommand = (f: RegistryFault): ControlCommand => ({
  action: 'SET_FAULT',
  fault_code: f.id,
  cylinder: f.scope === 'CYLINDER' ? (f.legacy_cylinder ?? 1) : undefined,
  channel: f.scope === 'CHANNEL' ? f.channel_scope?.[0] : undefined,
  ramp_duration_sec: 2.8,
  severity: 0.85,
});

export const FaultMatrix: React.FC<FaultMatrixProps> = ({ state, onCommand, serverUrl }) => {
  const engineId = state.engine_id;
  const [all, setAll] = useState<RegistryFault[]>([]);
  const [applicable, setApplicable] = useState<RegistryFault[]>([]);
  const [showMore, setShowMore] = useState(false);

  useEffect(() => {
    let live = true;
    fetch(`${serverUrl}/api/v1/faults`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() : { faults: [] }))
      .then((d: { faults: RegistryFault[] }) => { if (live) setAll(d.faults); })
      .catch(() => { if (live) setAll([]); });
    return () => { live = false; };
  }, [serverUrl]);

  useEffect(() => {
    if (!engineId) return;
    let live = true;
    fetch(`${serverUrl}/api/v1/faults?engine=${encodeURIComponent(engineId)}`, { cache: 'no-store' })
      .then((r) => (r.ok ? r.json() : { faults: [] }))
      .then((d: { faults: RegistryFault[] }) => { if (live) setApplicable(d.faults); })
      .catch(() => { if (live) setApplicable([]); });
    return () => { live = false; };
  }, [engineId, serverUrl]);

  const activeCodes = new Set((state.active_faults ?? []).map((f) => f.fault_id));
  const diagnosedCode = state.analytics.diagnosed_fault_code ?? null;
  const applicableIds = new Set(applicable.map((f) => f.id));
  const primary = PRIMARY.map((p) => ({ ...p, fault: all.find((f) => f.legacy_ids?.includes(p.legacy)) }))
    .filter((p): p is typeof p & { fault: RegistryFault } => Boolean(p.fault));
  const primaryIds = new Set(primary.map((p) => p.fault.id));
  const more = applicable.filter((f) => !primaryIds.has(f.id));
  const nominal = activeCodes.size === 0 && !diagnosedCode;

  const [note, setNote] = useState<string | null>(null);
  /** The newest finished recording of this engine has a sortie report (GET /api/v1/recordings/{id}/report). */
  const openDebrief = async () => {
    setNote(null);
    try {
      const r = await fetch(`${serverUrl}/api/v1/recordings`, { cache: 'no-store' });
      const d = r.ok ? await r.json() as { recordings: Array<{ sortie_id: string; engine_id?: string; start_wall?: string; frames?: number }> } : { recordings: [] };
      const mine = d.recordings.filter((x) => x.engine_id === engineId && (x.frames ?? 0) > 0)
        .sort((x, y) => (y.start_wall ?? '').localeCompare(x.start_wall ?? ''));
      if (!mine.length) { setNote('No recorded sortie on this engine yet: start a recording in the Engine Runtime console.'); return; }
      window.open(`${serverUrl}/api/v1/recordings/${encodeURIComponent(mine[0].sortie_id)}/report`, '_blank', 'noopener');
    } catch {
      setNote('Recordings unavailable: the server did not answer.');
    }
  };

  const card = (f: RegistryFault, category: string, icon: React.ReactNode) => {
    const usable = applicableIds.has(f.id);
    const isTriggered = activeCodes.has(f.id) || diagnosedCode === f.id;
    return (
      <button
        key={f.id}
        disabled={!usable}
        title={usable ? f.description : `${f.name}: does not apply to this engine`}
        onClick={() => onCommand(injectCommand(f))}
        className={`p-3 rounded-sm text-left transition-all duration-150 border relative flex flex-col justify-between group ${
          !usable
            ? 'opacity-40 cursor-not-allowed bg-white/[0.01] border-surface-border'
            : isTriggered
              ? 'active:scale-[0.98] cursor-pointer bg-critical-dim border-critical-muted shadow-xs'
              : 'active:scale-[0.98] cursor-pointer bg-white/[0.02] border-surface-border hover:border-surface-border-strong hover:bg-white/[0.04]'
        }`}
      >
        <div className="flex items-center justify-between w-full">
          <div className="flex items-center gap-1.5">
            <span
              className={`h-5 px-1 rounded-sm flex items-center justify-center text-xs font-mono font-semibold ${
                isTriggered
                  ? 'bg-critical text-black'
                  : 'bg-surface-card border border-surface-border text-slate-400 group-hover:text-slate-200'
              }`}
            >
              {f.id}
            </span>
            <span className="text-xs text-slate-500 uppercase tracking-wide">{category}</span>
          </div>
          {isTriggered ? (
            <span className="relative flex h-1.5 w-1.5">
              <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-critical"></span>
            </span>
          ) : (
            <div className="text-slate-500 group-hover:text-slate-300 transition-colors">{icon}</div>
          )}
        </div>
        <div className="mt-2">
          <div className="font-medium text-xs text-white leading-tight">{f.name}</div>
          <div className="text-xs text-slate-500 mt-1 line-clamp-1">{usable ? f.description : 'Not on this engine'}</div>
        </div>
      </button>
    );
  };

  return (
    <div className="surface-panel  p-4 sm:p-5 space-y-3.5">
      <div className="flex items-center justify-between border-b border-surface-border pb-3 flex-wrap gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-sm bg-critical-dim flex items-center justify-center text-critical">
            <AlertTriangle className="w-3.5 h-3.5" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="text-xs font-semibold text-white">
                DRDO Fault Injection Matrix
              </h2>
              <PanelInfoModal
                title="DRDO Fault Injection Matrix"
                subtitle="Physical Degradation & Parameter Perturbation (PS-26054)"
                description="When you select a fault, the system does not pass an alert flag or tell the 3D model to glow. Instead, the simulation gradually adjusts physical engine parameters—like reducing fuel delivery to a single injector or opening an intake manifold air leak over 6 seconds. The digital twin has to discover the failure on its own by analyzing raw cylinder temperatures and vibration telemetry, exactly as it would on an operational UAV."
                formula={`Parameter Perturbation: θ_fault(t) = θ_nominal · (1 - α · ramp(t - t_inj, τ=6s))
Cylinder Overheat: UA_cyl2 = UA_nominal · (1 - 0.45 · ramp(t, 6s))
Injector Clog: C_d,inj = C_d0 · 0.40  (fuel flow drop, lean mixture)
Oil Pressure Leak: R_orifice = R_0 · 0.35  (scavenge decay to 1.8 bar)
Gearbox Harmonic: a_vib(t) = a_0 + α · sin(3 · ω_crank · t + φ)`}
                calculationSteps={[
                  { label: '1. What You Command', detail: 'You pick a realistic mechanical failure (like a clogged injector or scavenge oil leak).' },
                  { label: '2. Physical Ramp (6s)', detail: 'The engine math gradually chokes the fuel or bleeds oil over 6 seconds so you can watch temperatures and pressures genuinely react.' },
                  { label: '3. Blind Detection', detail: 'The digital twin runs with zero knowledge of what you clicked. It only sees noisy sensor telemetry.' },
                  { label: '4. Inferred 3D Highlight', detail: 'The 3D engine part only lights up once the Bayesian classifier calculates at least 70% statistical confidence from sensor drift.' },
                ]}
                sensorInputs={['CHT_1..4', 'EGT_1..4', 'OIL_PRESS', 'OIL_TEMP', 'FUEL_FLOW', 'VIB_RMS', 'BUS_VOLTAGE', 'MAP']}
                thresholds="Eight primary PS-26054 cards plus every other registry fault that applies to the selected engine (configs/faults.json F01–F37, S01–S07)"
                provenance="DRDO PS-26054 FMECA Catalog, MIL-STD-1629A, and Rotax 912 iSc Maintenance Manual (Line/Heavy)"
              />
            </div>
            <p className="text-xs text-slate-500">{applicable.length ? `${applicable.length} fault modes on this engine (PS-26054)` : 'Loading the fault registry…'}</p>
          </div>
        </div>

        <div className="flex gap-2">
          <button
            onClick={() => onCommand({ action: 'CLEAR_FAULT' })}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-sm text-xs font-medium transition-colors ${
              nominal
                ? 'bg-success-dim text-success border border-success-muted/60'
                : 'bg-success-dim text-success border border-success-muted hover:bg-success-dim/70'
            }`}
          >
            <CheckCircle className="w-3.5 h-3.5" />
            <span>Reset nominal</span>
          </button>

          <button
            onClick={() => void openDebrief()}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm text-xs font-medium bg-accent-dim text-accent border border-accent-muted hover:bg-accent-dim/70 transition-colors"
            title="Open the sortie health report of the newest recorded sortie on this engine (M5-06)"
          >
            <FileText className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">CBM debrief</span>
          </button>
        </div>
      </div>

      {note && <p className="text-xs text-slate-400">{note}</p>}

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
        {primary.map((p) => card(p.fault, p.category, p.icon))}
      </div>

      {more.length > 0 && (
        <div className="space-y-2.5">
          <button
            type="button"
            onClick={() => setShowMore((v) => !v)}
            className="text-xs text-slate-400 hover:text-slate-200 transition-colors"
          >
            {showMore ? 'Hide' : 'Show'} {more.length} more fault modes on this engine
          </button>
          {showMore && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              {more.map((f) => card(f, f.kind === 'SENSOR' ? 'SENSOR' : 'PHYSICAL', <AlertTriangle className="w-3.5 h-3.5" />))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
