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

const faultTitle = (name: string) => name.replace(/_/g, ' ').toLowerCase().replace(/^\w/, (c) => c.toUpperCase());

/* Severity and ramp are left to the registry defaults (configs/faults.json), the same as every other client. */
const injectCommand = (f: RegistryFault, cylinder: number, channel: string): ControlCommand => ({
  action: 'SET_FAULT',
  fault_code: f.id,
  cylinder: f.scope === 'CYLINDER' ? cylinder : undefined,
  channel: f.scope === 'CHANNEL' ? (f.channel_scope?.[0] ?? (channel || undefined)) : undefined,
});

export const FaultMatrix: React.FC<FaultMatrixProps> = ({ state, onCommand, serverUrl }) => {
  const engineId = state.engine_id;
  const cylinders = Object.keys(state.v1?.readings ?? {}).filter((k) => k.startsWith('cht[')).length;
  const [cylinder, setCylinder] = useState(1);
  const channels = Object.keys(state.v1?.readings ?? {});
  const [channel, setChannel] = useState('');                // sensor faults: which sensor fails
  useEffect(() => { if (cylinder > cylinders && cylinders > 0) setCylinder(1); }, [cylinder, cylinders]);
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
      const mine = d.recordings.filter((x) => x.engine_id === engineId && Number(x.frames) > 0)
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
        title={usable ? f.description : `${faultTitle(f.name)}: does not apply to this engine`}
        onClick={() => onCommand(injectCommand(f, cylinder, channel))}
        className={`p-3 rounded-sm text-left transition-all duration-150 border relative flex flex-col justify-between group ${
          !usable
            ? 'opacity-40 cursor-not-allowed bg-white/[0.01] border-surface-border'
            : isTriggered
              ? 'active:scale-[0.98] cursor-pointer bg-critical-dim border-critical-muted shadow-xs'
              : 'active:scale-[0.98] cursor-pointer bg-white/[0.02] border-surface-border hover:border-surface-border-strong hover:bg-white/[0.04]'
        }`}
      >
        <div className="flex items-center justify-between gap-1 w-full">
          <div className="flex items-center gap-1.5 min-w-0">
            <span
              className={`h-5 px-1 rounded-sm flex items-center justify-center text-xs font-mono font-semibold ${
                isTriggered
                  ? 'bg-critical text-black'
                  : 'bg-surface-card border border-surface-border text-slate-400 group-hover:text-slate-200'
              }`}
            >
              {f.id}
            </span>
            <span className="text-[11px] text-slate-500 uppercase truncate">{category}</span>
          </div>
          {isTriggered ? (
            <span className="relative flex h-1.5 w-1.5">
              <span className="relative inline-flex rounded-full h-1.5 w-1.5 bg-critical"></span>
            </span>
          ) : (
            <div className="shrink-0 text-slate-500 group-hover:text-slate-300 transition-colors">{icon}</div>
          )}
        </div>
        <div className="mt-2">
          <div className="font-medium text-xs text-white leading-tight break-words">{faultTitle(f.name)}</div>
          <div className="text-xs text-slate-500 mt-1 line-clamp-1">{usable ? f.description : 'Not on this engine'}</div>
        </div>
      </button>
    );
  };

  const cylinderPicker = cylinders > 1 && (
    <label className="flex items-center gap-1.5 text-xs font-mono text-slate-400">
      Cylinder
      <select value={cylinder} onChange={(e) => setCylinder(Number(e.target.value))} aria-label="Cylinder for cylinder faults"
        className="bg-surface-card border border-surface-border rounded-sm px-1.5 py-0.5 text-slate-200">
        {Array.from({ length: cylinders }, (_, i) => i + 1).map((n) => <option key={n} value={n}>{n}</option>)}
      </select>
    </label>
  );

  const channelPicker = channels.length > 0 && (
    <label className="flex items-center gap-1.5 text-xs font-mono text-slate-400">
      Sensor
      <select value={channel} onChange={(e) => setChannel(e.target.value)} aria-label="Sensor for sensor faults"
        className="bg-surface-card border border-surface-border rounded-sm px-1.5 py-0.5 text-slate-200 max-w-[9rem]">
        <option value="">choose…</option>
        {channels.map((k) => <option key={k} value={k}>{k}</option>)}
      </select>
    </label>
  );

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
                description="When you select a fault, the system does not pass an alert flag or tell the 3D model to glow. Instead, the simulation gradually adjusts physical engine parameters-like reducing fuel delivery to a single injector or opening an intake manifold air leak over the fault's ramp time from the registry. The digital twin has to discover the failure on its own by analyzing raw cylinder temperatures and vibration telemetry, exactly as it would on an operational UAV."
                formula={`A fault changes model parameters only, never readings (P Part 0 rule 3):
  θ(t) = θ_nominal + severity · ramp(t − t_inject, ramp_s) · Δθ_fault
Δθ, default severity and ramp time per fault: configs/faults.json
The isolator ranks faults by P(fault | residuals); a diagnosis needs the status posterior (configs/status.json)`}
                calculationSteps={[
                  { label: '1. What You Command', detail: 'You pick a realistic mechanical failure (like a clogged injector or scavenge oil leak).' },
                  { label: '2. Physical Ramp', detail: 'The engine model changes the fault\'s parameters over the registry ramp time, so temperatures and pressures react as the physics dictates.' },
                  { label: '3. Blind Detection', detail: 'The digital twin runs with zero knowledge of what you clicked. It only sees noisy sensor telemetry.' },
                  { label: '4. Inferred 3D Highlight', detail: 'The 3D part lights up in its alert colour once the Bayesian isolator reaches the status posterior from the residuals (training mode also shows the injected part in violet).' },
                ]}
                sensorInputs={Object.keys(state.v1?.residuals ?? {})}
                thresholds="Eight primary PS-26054 cards plus every other registry fault that applies to the selected engine (configs/faults.json F01–F37, S01–S07)"
                provenance="configs/faults.json (fault catalogue F01-F37, S01-S07, ANUMAAN audit R section 22)"
              />
            </div>
            <p className="text-xs text-slate-500">{applicable.length ? `${applicable.length} fault modes on this engine (PS-26054)` : 'Loading the fault registry…'}</p>
          </div>
        </div>

        <div className="flex flex-wrap gap-2 items-center min-w-0">
          {cylinderPicker}
          {channelPicker}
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
            <span className="hidden sm:inline">CBM debrief</span><span className="sr-only sm:hidden">CBM debrief</span>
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
