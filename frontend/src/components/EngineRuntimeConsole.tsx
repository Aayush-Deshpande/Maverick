import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { Activity, AlertTriangle, Check, ChevronDown, CircleHelp, Info, Radio, RotateCcw, Search, SlidersHorizontal, Zap } from 'lucide-react';
import { useEngineRuntime, useNow } from '../hooks/useEngineRuntime';
import { dataAgeMs } from '../store/engineStore';
import { NO_DATA, num } from '../utils/format';
import { LabelsContext, channelLabel, componentLabel, useFetchLabels } from '../utils/labels';
import { consumeDemoRequest } from '../demoIntent';
import RoutePlannerPanel from './RoutePlannerPanel';
import StatusBanner from './StatusBanner';
import { EfficiencyTrend, TimingReadout } from './EfficiencyTrend';
import EngineerPanel from './EngineerPanel';
import CopilotChat from './CopilotChat';
import InfoTooltip from './InfoTooltip';
import { SecondOpinionCard } from './SecondOpinionCard';
import RuntimeGuideModal from './RuntimeGuideModal';
import CanBusInspector from './CanBusInspector';
import CommandPalette from './CommandPalette';
import { ConnectionModal } from './ConnectionModal';

const EngineViewer3D = lazy(() => import('./viewer3d/EngineViewer3D'));

const title = (value: string) => value.replace(/_/g, ' ').toLowerCase().replace(/\b\w/g, (c: string) => c.toUpperCase());
type Detections = { confirmed?: boolean; raw_alarm?: boolean; top_channels?: Array<string | [string, number]>;
  ratios?: Record<string, number>; candidate?: { label: string; classes: string[]; scores: number[] } | null };
const channelEvidence = (items: Array<string | [string, number]>) =>
  items.map((item) => Array.isArray(item) ? `${item[0]} (${num(item[1], 2)}σ)` : item).join(', ');
let requestCounter = 0;
/* crypto.randomUUID is missing on plain-http LAN pages, so fall back to time + a per-page counter (no Math.random). */
const newRequestId = () => (globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${++requestCounter}`);
const maxOf = (values: Array<number | null | undefined>) => {
  const v = values.filter((x): x is number => typeof x === 'number' && Number.isFinite(x));
  return v.length ? Math.max(...v) : null;
};

type View = 'ALL' | 'OPERATOR' | 'ENGINEER' | 'MAINTENANCE' | 'MISSION';
const VIEWS: Array<{ id: View; label: string }> = [
  { id: 'OPERATOR', label: 'Operator' }, { id: 'ENGINEER', label: 'Propulsion engineer' },
  { id: 'MAINTENANCE', label: 'Maintenance' }, { id: 'MISSION', label: 'Mission' }, { id: 'ALL', label: 'All panels' },
];
const VIEW_KEY = 'anumaan.console.view';
const TRAINING_KEY = 'anumaan.console.training';       // D56: off by default, per viewer                  // per-viewer convenience only (role is never sent to the server)
const loadView = (): View => {
  try { const v = localStorage.getItem(VIEW_KEY); return VIEWS.some((x) => x.id === v) ? (v as View) : 'OPERATOR'; }
  catch { return 'OPERATOR'; }
};

type DemoScenario = { engine_id: string; view: View; training: boolean; inject: { fault_id: string; severity?: number; cylinder?: number }; headline: string; steps: string[] };

export function EngineRuntimeConsole({ serverUrl }: { serverUrl: string }) {
  const runtime = useEngineRuntime(serverUrl);
  const now = useNow(500);
  const { state, profile, faults } = runtime;
  const labels = useFetchLabels(runtime.api);
  const [faultId, setFaultId] = useState('');
  const [cylinder, setCylinder] = useState(1);
  const [sensorChannel, setSensorChannel] = useState('');   // channel of a sensor (CHANNEL-scope) fault
  const [severity, setSeverity] = useState<number | null>(null);
  const [levers, setLevers] = useState<{ throttle_pct: number; altitude_ft: number; oat_c: number } | null>(null);
  const [notice, setNotice] = useState('');
  const [showGuide, setShowGuide] = useState(false);
  const [canInspectorOpen, setCanInspectorOpen] = useState(false);
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false);
  const [connectionModalOpen, setConnectionModalOpen] = useState(false);
  useEffect(() => {                                     // Ctrl+K / Cmd+K opens the palette here too (D73)
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setCommandPaletteOpen((open) => !open);
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);
  const [missions, setMissions] = useState<Array<{ id: string; title: string; engines: string | string[] }>>([]);
  const [missionId, setMissionId] = useState('');
  const [recording, setRecording] = useState(false);
  const [lastSortie, setLastSortie] = useState('');
  const [view, setViewState] = useState<View>(loadView);
  const setView = (v: View) => { setViewState(v); try { localStorage.setItem(VIEW_KEY, v); } catch { /* storage blocked: keep in memory */ } };
  const show = (...views: View[]) => view === 'ALL' || views.includes(view);
  const [training, setTrainingState] = useState<boolean>(() => { try { return localStorage.getItem(TRAINING_KEY) === '1'; } catch { return false; } });
  const setTraining = (on: boolean) => { setTrainingState(on); try { localStorage.setItem(TRAINING_KEY, on ? '1' : '0'); } catch { /* memory only */ } };

  const readings = useMemo(() => Object.entries(state?.readings ?? {}).sort(([a], [b]) => a.localeCompare(b)), [state]);
  const det = (state?.detections ?? null) as Detections | null;
  const detectorEntries = Object.entries(det?.ratios ?? {}).sort((a, b) => b[1] - a[1]);
  const activeFaults = state?.active_faults ?? [];
  const hypotheses = state?.hypotheses ?? [];
  const prog = (state?.prognostics ?? null) as { life_use?: Array<{ part: string; rate: number | null }>; time_to_limit?: Array<{ channel: string; limit: number; time_to_limit_s: number; low_s: number; high_s: number }>; baseline?: { version: number; learning: boolean; reason: string }; rul?: { status: string; reason?: string; rul_h?: number; rul_lower_h?: number; rul_upper_h?: number; coverage_target?: number; trained_on?: string; assumes_repair_of?: string[] } } | null;
  const rul = prog?.rul ?? null;
  const ttl = prog?.time_to_limit ?? [];
  const fastest = (prog?.life_use ?? []).find((x) => x.rate != null && x.rate > 1) ?? null;
  const baseline = prog?.baseline ?? null;
  const rel = (state?.reliability ?? null) as { no_limit_probability: number; mission_hours: number; mission_profile: string; limiting_component?: string | null } | null;
  const orders = (state?.maintenance ?? []) as Array<{ id: string; title: string; ata_chapter?: string; status: string; action?: string }>;
  const fault = faults.find((f) => f.id === faultId);
  const age = dataAgeMs(runtime.slot, now);
  const live = runtime.connection === 'LIVE';

  useEffect(() => { setFaultId(''); setLevers(null); }, [runtime.engineId]);
  useEffect(() => {
    fetch(`${serverUrl}/api/v1/missions`, { cache: 'no-store' }).then((r) => r.json())
      .then((d) => setMissions(d.missions ?? [])).catch(() => setMissions([]));
  }, [serverUrl]);
  const availableMissions = missions.filter((m) => m.engines === 'ALL' || (Array.isArray(m.engines) && m.engines.includes(runtime.engineId ?? '')));
  const mission = state?.mission as { title?: string; phase?: string; state?: string; elapsed_s?: number; total_s?: number; remaining_s?: number } | null | undefined;
  const missionCommand = (action: 'START' | 'ABORT') => void run(() => runtime.command('/mission', 'POST',
    action === 'START' ? { action, mission_id: missionId } : { action }), action === 'START' ? 'Mission started' : 'Mission aborted');
  const recordingCommand = () => void run(async () => {
    const res = await runtime.command('/recording', 'POST', { action: recording ? 'STOP' : 'START' }) as { recording?: { sortie_id?: string } };
    if (recording && res?.recording?.sortie_id) setLastSortie(res.recording.sortie_id);
    setRecording(!recording);
  }, recording ? 'Recording stopped' : 'Recording started');
  useEffect(() => { if (fault) setSeverity(fault.default_severity); }, [fault]);
  // sliders start from the SERVER's lever targets, never from local defaults (audit section 9)
  useEffect(() => {
    const lv = state?.levers;
    if (levers || !lv) return;
    const t = lv.throttle_target, a = lv.altitude_target_ft, o = lv.oat_target_c;
    if (typeof t === 'number' && typeof a === 'number' && typeof o === 'number') setLevers({ throttle_pct: t, altitude_ft: a, oat_c: o });
  }, [state, levers]);

  const run = async (fn: () => Promise<unknown>, success: string) => {
    try { await fn(); setNotice(success); setTimeout(() => setNotice(''), 3500); }
    catch (cause) { setNotice(cause instanceof Error ? cause.message : 'Command failed'); }
  };
  // Landing "Run the demo" (configs/ui/demo.json via /api/v1/ui/demo): open its engine and view, then inject its
  // fault through the normal fault endpoint once the stream is live. Everything shown after that is the live pipeline.
  const [demo, setDemo] = useState<DemoScenario | null>(null);
  const [demoArmed, setDemoArmed] = useState(false);
  useEffect(() => {
    if (!consumeDemoRequest()) return;
    runtime.api('/api/v1/ui/demo', 'GET').then((d: DemoScenario) => {
      setDemo(d); setDemoArmed(true);
      if (VIEWS.some((v) => v.id === d.view)) setView(d.view);
      setTraining(d.training);
      runtime.selectEngine(d.engine_id);
    }).catch(() => setNotice('Demo scenario unavailable'));
  }, []);  // eslint-disable-line react-hooks/exhaustive-deps -- one-shot on open
  useEffect(() => {
    if (!demo || !demoArmed || runtime.engineId !== demo.engine_id || !live) return;
    setDemoArmed(false);
    void run(() => runtime.command('/faults', 'POST', { ...demo.inject, source: 'demo', request_id: newRequestId() }), demo.headline);
  }, [demo, demoArmed, runtime.engineId, live]);  // eslint-disable-line react-hooks/exhaustive-deps
  const inject = () => {
    if (!fault) return;
    void run(() => runtime.command('/faults', 'POST', {
      fault_id: fault.id, cylinder: fault.scope === 'CYLINDER' ? cylinder : undefined,
      channel: fault.scope === 'CHANNEL' ? sensorChannel || undefined : undefined,
      severity: severity ?? undefined, source: 'console', request_id: newRequestId(),
    }), `${title(fault.name)} injected`);
  };
  const applyLevers = () => { if (levers) void run(() => runtime.command('/levers', 'POST', levers), 'Flight condition target updated'); };
  const leverFields = levers ? [
    { key: 'throttle_pct' as const, label: 'Throttle', min: 0, max: 100, unit: '%' },
    { key: 'altitude_ft' as const, label: 'Altitude', min: 0, max: 25000, unit: ' ft' },
    { key: 'oat_c' as const, label: 'Outside air', min: -40, max: 45, unit: ' °C' },
  ] : [];

  const badge = runtime.connection === 'LIVE'
    ? `LIVE · ${state?.rate_hz_actual != null ? `${num(state.rate_hz_actual, 1)} Hz` : 'rate -'} · age ${age != null ? `${Math.round(age)} ms` : NO_DATA}`
    : runtime.connection;

  return <LabelsContext.Provider value={labels}><div className="space-y-4">
    {demo && <section className="surface-panel p-4 border-accent/60" aria-live="polite">
      <div className="flex items-start justify-between gap-3">
        <h3 className="text-sm font-semibold text-white">{demo.headline}</h3>
        <button type="button" onClick={() => setDemo(null)} className="text-xs font-mono text-slate-400 hover:text-white">Close</button>
      </div>
      <ol className="mt-2 list-decimal pl-5 space-y-1 text-xs text-slate-300">{demo.steps.map((step) => <li key={step}>{step}</li>)}</ol>
    </section>}
    <section className="surface-panel p-4 sm:p-5">
      <div className="flex flex-col xl:flex-row xl:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs uppercase tracking-[0.18em] text-[#68757a] font-mono">
            <span className={`w-2 h-2 rounded-full ${live ? 'bg-emerald-400' : 'bg-slate-600'}`} />
            <span>Ground health console</span>
            <span className="text-slate-600">/</span>
            <span>Multi-engine runtime</span>
            <InfoTooltip
              title="Multi-Engine Digital Twin"
              content="A live physical simulation running 20 updates per second across all engines. Every reading reacts genuinely to throttle and altitude changes with zero fake numbers."
              width={280}
            />
          </div>
          <h2 className="mt-2 text-xl sm:text-2xl font-semibold text-white tracking-tight">Engine condition, with evidence</h2>
          <p className="mt-1 text-xs text-slate-400 font-mono">Live plant telemetry, calibrated residuals, and operator-controlled fault scenarios.</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setCommandPaletteOpen(true)}
            data-command-palette-trigger
            aria-haspopup="dialog"
            className="flex items-center gap-1.5 px-3 py-2 rounded-sm border border-surface-border bg-surface-card text-xs font-mono text-slate-300 hover:text-cyan-300 hover:border-cyan-500/50 transition-colors cursor-pointer"
            title="Tactical Command Palette (Ctrl+K)"
          >
            <Search className="w-3.5 h-3.5 text-cyan-400" />
            <span className="font-semibold text-slate-200">Commands</span>
            <kbd className="inline-flex h-4 items-center rounded border border-surface-border bg-white/5 px-1 font-mono text-[9px] text-slate-400">Ctrl+K</kbd>
          </button>
          <button
            type="button"
            onClick={() => setShowGuide(true)}
            className="flex items-center gap-1.5 px-3 py-2 rounded-sm border border-surface-border bg-surface-card text-xs font-mono text-slate-300 hover:text-white hover:border-surface-border-strong transition-colors cursor-pointer"
            title="Avionics Architecture & Digital Twin Guide (Press ?)"
          >
            <Info className="w-3.5 h-3.5 text-accent" />
            <span className="font-semibold text-slate-200">Pipeline Guide</span>
            <kbd className="inline-flex h-4 items-center rounded border border-surface-border bg-white/5 px-1 font-mono text-[9px] text-slate-400">?</kbd>
          </button>
          <label className="relative flex items-center gap-3 rounded-sm border border-surface-border bg-surface-card px-3 py-2 w-full sm:w-auto sm:min-w-[260px] min-w-0">
            <span className="text-xs uppercase tracking-wider text-slate-400 font-mono flex items-center gap-1">
              <span>Powerplant</span>
              <InfoTooltip
                title="Select Powerplant"
                content="Switch between 5 supported UAV engines (Rotax 912 iSc, 914 Turbo, 915 iSc, Austro AE300 Diesel, and VRDE 2.2L). Loads certified cylinder counts, displacements, and limits."
                width={280}
              />
            </span>
            <select aria-label="Engine" value={runtime.engineId ?? ''} onChange={(event) => runtime.selectEngine(event.target.value)} className="flex-1 min-w-0 w-0 truncate bg-transparent text-xs font-mono text-white outline-none appearance-none pr-6 cursor-pointer">
              {runtime.engines.map((engine) => <option key={engine.engine_id} value={engine.engine_id} className="bg-surface-card text-[#101b20]">{engine.display_name}</option>)}
            </select><ChevronDown className="w-4 h-4 text-slate-400 pointer-events-none absolute right-3" />
          </label>
        </div>
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-2 border-t border-surface-border pt-3 text-xs font-mono">
        <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-sm border ${live ? 'text-success border-success-muted bg-success-dim' : 'text-slate-300 border-surface-border'}`}>
          {/* as wide as "LIVE · 20.0 Hz · age 999 ms", so changing digits never move the badges after it */}
          <span className={live ? 'min-w-[26ch]' : ''}>{badge}</span>
          <InfoTooltip
            title="Live Data Feed"
            content="Connected directly to the 20 Hz engine simulation. Age shows the network latency in milliseconds between the physics engine and your screen."
            width={260}
          />
        </span>
        <button
          type="button"
          onClick={() => setCanInspectorOpen(true)}
          className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-sm border border-surface-border bg-surface-card text-slate-300 hover:border-cyan-500/60 hover:text-cyan-300 transition-colors cursor-pointer"
          title="Open Avionics CAN Bus & FADEC Telemetry Hub (M7-01/02)"
        >
          <span className={`w-1.5 h-1.5 rounded-full ${state?.source === 'CAN' ? 'bg-cyan-400 animate-pulse' : 'bg-emerald-500'}`} />
          <span>{state?.source ?? NO_DATA} SOURCE</span>
        </button>
        <InfoTooltip
          title="Data Source"
          content="Shows where telemetry originates: live physical simulation, a recorded flight playback, or virtual/hardware CAN bus (click the source badge to open the CAN Bus Hub)."
          width={260}
        />
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-sm border border-surface-border text-slate-300">
          <span>{state?.evidence_class ?? NO_DATA} EVIDENCE</span>
          <InfoTooltip
            title="Evidence Classification"
            content="Ensures honesty in reporting: distinguishes whether data comes from physical simulation, public flight proxies, or verified flight tests."
            width={260}
          />
        </span>
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-sm border border-surface-border text-slate-300">
          <span>STATUS {state?.status.level ?? NO_DATA}</span>
          <InfoTooltip
            title="Engine Health Status"
            content="Overall condition: Green (Nominal/healthy), Blue (Advisory/info), Amber (Caution/degraded), or Red (Warning/immediate danger)."
            width={260}
          />
        </span>
        {profile && !profile.ready && <span className="text-slate-300">Profile calibrating</span>}
        {notice && <span key={notice} className="motion-swap ml-auto text-accent font-medium">{notice}</span>}
      </div>
      {runtime.error && <div className="mt-3 rounded-sm border border-surface-border bg-white/[0.03] p-3 text-xs font-mono text-slate-200">{runtime.error}. Check the backend connection in Settings.</div>}
      <nav aria-label="Console view" className="mt-3 flex items-center justify-between gap-2 text-xs font-mono overflow-x-auto no-scrollbar py-0.5">
        <div className="flex items-center gap-1 shrink-0">
          {VIEWS.map((v) => <button key={v.id} type="button" aria-pressed={view === v.id} onClick={() => setView(v.id)}
            className={`px-2.5 sm:px-3 py-1.5 rounded-sm border whitespace-nowrap ${view === v.id ? 'border-surface-border-strong bg-white/10 text-white' : 'border-surface-border text-slate-400 hover:bg-white/5'}`}>{v.label}</button>)}
          <InfoTooltip
            title="Role-Based Console Views"
            content="Tailors dashboard panels to operational roles: Operator shows primary flight gauges and warnings; Propulsion engineer displays physics equations, digital twin residuals, and virtual sensors; Maintenance shows component wear, remaining life, and repair orders; Mission manages flight routes; All panels displays everything simultaneously."
            width={320}
          />
        </div>
        <div className="ml-auto inline-flex items-center gap-1 shrink-0">
          <button type="button" aria-pressed={training} onClick={() => setTraining(!training)} title="Training mode also draws the injected fault on the 3D engine"
            className={`px-2.5 sm:px-3 py-1.5 rounded-sm border whitespace-nowrap ${training ? 'border-surface-border-strong bg-white/10 text-white' : 'border-surface-border text-slate-400 hover:bg-white/5'}`}>
            <span className="hidden sm:inline">Training mode: </span>{training ? 'on' : 'off'}
          </button>
          <InfoTooltip
            title="Training Mode"
            content="When turned on, marks the injected fault directly on the 3D engine for practice and demonstration. In flight mode, parts only highlight if the diagnostic AI independently detects the issue."
            width={280}
          />
        </div>
      </nav>
    </section>

    <StatusBanner engineId={runtime.engineId ?? null} status={state?.status} alerts={state?.alerts ?? []} simTimeS={state?.sim_time_s}
      units={Object.fromEntries(Object.entries(state?.readings ?? {}).map(([k, r]) => [k, r.unit]))}
      api={runtime.api} onNotice={(t) => { setNotice(t); setTimeout(() => setNotice(''), 3500); }} />

    {show('OPERATOR', 'ENGINEER', 'MAINTENANCE') && <CopilotChat engineId={runtime.engineId ?? null} serverUrl={serverUrl} />}
    {show('OPERATOR') && <section aria-label="Fleet overview" className="space-y-1.5">
      <div className="flex items-center gap-2 text-xs font-mono text-slate-400">
        <span className="uppercase tracking-wider font-semibold text-slate-300">Fleet Engine Status</span>
        <InfoTooltip
          title="Fleet Engines"
          content="Select any engine in the fleet to switch the live digital twin monitor and inspect its individual sensor telemetry, temperature, and diagnostics."
          width={280}
        />
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-2">
        {runtime.engines.map((engine) => {
          const s = runtime.fleet[engine.engine_id]?.state;
          const d = (s?.detections ?? null) as Detections | null;
          const cht = maxOf(Object.entries(s?.readings ?? {}).filter(([k]) => k.startsWith('cht[')).map(([, r]) => r.value));
          return <button key={engine.engine_id} onClick={() => runtime.selectEngine(engine.engine_id)} className={`surface-panel p-3 text-left transition-colors rounded-sm hover:border-surface-border-strong ${runtime.engineId === engine.engine_id ? 'border-accent/70 bg-accent/10 shadow-sm' : ''}`}>
            <div className="flex items-center justify-between gap-2"><span className="truncate text-xs font-medium text-slate-200">{engine.display_name}</span><span className={`h-1.5 w-1.5 rounded-full ${!s ? 'bg-slate-600' : d?.confirmed ? 'bg-critical' : d?.raw_alarm ? 'bg-warning' : 'bg-success'}`} /></div>
            <div className="mt-2 text-xs font-mono text-slate-400">{s ? `${num(s.readings?.rpm?.value, 0)} RPM · ${num(cht, 0)}° CHT` : engine.ready ? NO_DATA : 'Calibrating profile'}</div>
            <div className="mt-1 text-xs uppercase tracking-wider font-mono text-slate-500">{runtime.engineId === engine.engine_id ? '● Selected' : d?.confirmed ? 'Confirmed anomaly' : d?.raw_alarm ? 'Raw anomaly' : s ? 'Monitoring' : 'Preparing'}</div>
          </button>;
        })}
      </div>
    </section>}

    {show('OPERATOR', 'ENGINEER') && <div className="grid grid-cols-2 xl:grid-cols-4 gap-3">
      {[
        ['Engine speed', `${num(state?.readings?.rpm?.value, 0)} RPM`, 'CRANK SPEED', 'Crankshaft Speed (RPM)', 'How fast the engine crankshaft is spinning in revolutions per minute. Tells you throttle response and power output.'],
        ['Cylinder head', `${num(maxOf(readings.filter(([k]) => k.startsWith('cht[')).map(([, r]) => r.value)))} °C`, `MAX OF ${profile?.cylinders ?? '-'} CYLINDERS`, 'Peak Cylinder Temperature', 'The hottest temperature across all cylinder heads (°C). Shows if cooling airflow and coolant are keeping combustion temperatures safe.'],
        ['Exhaust gas', `${num(maxOf(readings.filter(([k]) => k.startsWith('egt[')).map(([, r]) => r.value)))} °C`, 'MAX CYLINDER', 'Exhaust Gas Temperature (EGT)', 'Temperature of burning gases exiting the cylinders (°C). Key indicator of whether the fuel mixture is burning too rich or too lean.'],
        ['Fault detector', !det ? 'Starting up' : det.confirmed ? 'Fault confirmed' : det.raw_alarm ? 'Checking an anomaly' : 'No anomaly', 'READINGS VS ENGINE MODEL', 'Anomaly Detector', 'Compares live sensor readings against the healthy digital twin. A score above 1.0 means readings are behaving abnormally, triggering deeper diagnosis.'],
      ].map(([label, value, caption, tipTitle, tipContent], index) => <div key={label} className={`surface-panel p-4 rounded-sm ${index === 3 && det?.confirmed ? 'surface-panel-critical' : ''}`}>
        <div className="flex items-center justify-between text-xs uppercase tracking-wider font-mono text-slate-400">
          <span>{label}</span>
          <InfoTooltip title={tipTitle} content={tipContent} width={260} />
        </div>
        <div className="mt-2 text-lg sm:text-2xl font-mono font-semibold tabular-nums text-white truncate">{value}</div>
        <div className="mt-1 text-xs font-mono text-slate-500">{caption}</div>
      </div>)}
    </div>}

    {show('OPERATOR', 'MAINTENANCE') && <Suspense fallback={<div className="surface-panel p-4 text-xs font-mono text-slate-400">Loading 3D view…</div>}>
      <EngineViewer3D engineId={runtime.engineId ?? null} highlights={state?.highlights} api={runtime.api}
        injected={training ? activeFaults.flatMap((f) => (f.components ?? []).map((c) => ({ component_id: c, reason: `${f.fault_id} ${title(f.name)} (injected)` }))) : []}
        readings={state?.readings}
        />
    </Suspense>}

    {show('OPERATOR', 'MAINTENANCE') && <section className="surface-panel p-4 sm:p-5 rounded-sm">
      <div className="flex items-center gap-2">
        <h3 className="text-sm font-semibold text-white tracking-tight">Prognosis and maintenance</h3>
        <InfoTooltip
          title="Health Forecasting & Maintenance"
          content="Predicts future engine wear, estimating how many flight hours remain before parts need service and whether the engine can safely complete planned flights."
          width={280}
        />
      </div>
      <div className="mt-3 grid grid-cols-1 lg:grid-cols-3 gap-3 text-xs font-mono">
        <div className="rounded-sm border border-surface-border p-3">
          <div className="flex items-center justify-between text-slate-300">
            <span>Time to limit</span>
            <InfoTooltip
              title="Time to Redline Limit"
              content="Forecasts how many minutes remain before a rising temperature or dropping pressure crosses dangerous operational safety limits."
              width={260}
            />
          </div>
          {ttl.length ? ttl.map((x) => <div key={x.channel} className="mt-1 text-slate-400">{channelLabel(labels, x.channel)} reaches its limit ({num(x.limit, 1)}) in about {num(x.time_to_limit_s / 60, 0)} min <span className="text-slate-500">({num(x.low_s / 60, 0)}–{num(x.high_s / 60, 0)} min)</span></div>) : <div className="mt-1 text-slate-500">No significant trend toward a limit</div>}
          {baseline && show('ENGINEER', 'MAINTENANCE') && <div className="mt-2 text-slate-500">Normal-behaviour baseline v{baseline.version} · {baseline.learning ? 'learning' : `paused: ${baseline.reason}`}</div>}
          <div className="mt-3 flex items-center justify-between text-slate-300">
            <span>Remaining useful life</span>
            <InfoTooltip
              title="Remaining Useful Life (RUL)"
              content="Estimates operating flight hours remaining before internal engine components require scheduled overhaul or replacement."
              width={280}
            />
          </div>
          {rul?.status === 'OK'
            ? <><div className="mt-1 text-white tabular-nums">{num(rul.rul_h, 0)} h <span className="text-slate-500">({num(rul.rul_lower_h, 0)}–{num(rul.rul_upper_h, 0)} h, {rul.coverage_target == null ? NO_DATA : num(rul.coverage_target * 100, 0)} % band)</span></div>
                {!!rul.assumes_repair_of?.length && <div className="text-warning">Wear life with {rul.assumes_repair_of.join(', ')} repaired first</div>}
                <div className="text-warning">SIMULATION estimate, not a measured engine life</div><div className="text-slate-500">{rul.trained_on}</div>
              {fastest && <div className="text-slate-300">Used up fastest: {componentLabel(labels, fastest.part)}, {num(fastest.rate, 1)}x normal</div>}</>
            : <div className="mt-1 text-slate-500">{rul?.reason ?? NO_DATA}</div>}
        </div>
        <div className="rounded-sm border border-surface-border p-3">
          <div className="flex items-center justify-between text-slate-300">
            <span>Mission outlook</span>
            <InfoTooltip
              title="Mission outlook"
              content="Chance that no engine reading reaches its limit before the mission ends, if the present trends go on. It is not the chance that the engine keeps running."
              width={280}
            />
          </div>
          {rel ? <><div className="mt-1 text-lg text-white tabular-nums">{num(rel.no_limit_probability * 100, 0)}%</div>
            <div className="text-slate-500">chance of no engine limit reached in {num(rel.mission_hours, 1)} h · {rel.mission_profile}</div>
            {rel.limiting_component && <div className="text-slate-400">Weakest part: {componentLabel(labels, rel.limiting_component)}</div>}</> : <div className="mt-1 text-slate-500">{NO_DATA}</div>}
        </div>
        <div className="rounded-sm border border-surface-border p-3">
          <div className="flex items-center justify-between text-slate-300">
            <span>Work orders</span>
            <InfoTooltip
              title="Automated Work Orders"
              content="Automatically drafts official aviation maintenance tasks for ground technicians when problems are diagnosed, tracking repairs until signed off."
              width={260}
            />
          </div>
          {orders.length ? orders.map((w) => <div key={w.id} className="mt-2"><div className="text-slate-200">{w.title}</div><div className="text-slate-500">{w.ata_chapter ? `ATA ${w.ata_chapter} · ` : ''}{w.status}</div><div className="text-slate-400">{w.action}</div>
            <div className="mt-1 flex gap-2">{w.status === 'OPEN' && <button onClick={() => void run(() => runtime.api(`/api/v1/work_orders/${encodeURIComponent(w.id)}/transition`, 'POST', { to: 'IN_WORK', by: 'console' }), 'Work order in work')} className="rounded-sm border border-surface-border px-2 py-1 hover:bg-white/5">In work</button>}
              <button onClick={() => void run(() => runtime.api(`/api/v1/work_orders/${encodeURIComponent(w.id)}/transition`, 'POST', { to: 'SIGNED_OFF', by: 'console operator' }), 'Signed off - repair applied')} className="rounded-sm border border-surface-border px-2 py-1 hover:bg-white/5">Sign off</button></div></div>) : <div className="mt-1 text-slate-500">No open work order</div>}
        </div>
      </div>
    </section>}

    <div className={`grid grid-cols-1 gap-4 ${show('ENGINEER', 'MAINTENANCE') && show('OPERATOR', 'MISSION') ? 'xl:grid-cols-[1.2fr_0.8fr]' : ''}`}>
      {show('ENGINEER', 'MAINTENANCE') && <section className="surface-panel p-4 sm:p-5 rounded-sm">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-semibold text-white tracking-tight">Detector evidence</h3>
              <InfoTooltip
                title="Anomaly Evidence"
                content="Shows which specific sensors are drifting away from normal healthy behavior. Scores above 1.0 indicate anomalous readings."
                width={260}
              />
            </div>
            <p className="text-xs font-mono text-slate-400 mt-1">Live tier-0 score relative to threshold. Value &gt; 1.0 indicates raw anomaly.</p>
          </div>
          <Activity className="w-4 h-4 text-accent" />
        </div>
        {detectorEntries.length ? <div className="mt-5 space-y-4">{detectorEntries.map(([name, ratio]) => <div key={name}><div className="flex justify-between text-xs font-mono"><span className="text-slate-300">{title(name)}</span><span className={ratio >= 1 ? 'text-warning tabular-nums font-semibold' : 'text-slate-400 tabular-nums'}>{num(ratio, 2)}× threshold</span></div><div className="mt-2 h-1.5 rounded-full bg-surface overflow-hidden border border-surface-border"><div className={`meter-fill h-full rounded-full ${ratio >= 1 ? 'bg-warning' : 'bg-accent'}`} style={{ width: `${Math.min(100, Math.max(2, ratio * 35))}%` }} /></div></div>)}</div> : <div className="mt-6 rounded-sm bg-white/[0.03] p-4 text-xs font-mono text-slate-400">{profile?.ready ? 'Waiting for first scored frame…' : 'Calibration is preparing the residual baseline.'}</div>}
        {det && <div className={`mt-5 flex gap-2 rounded-sm border p-3 text-xs font-mono ${det.confirmed ? 'border-critical/60 bg-critical-dim text-critical' : det.raw_alarm ? 'border-warning/60 bg-warning-dim text-warning' : 'border-surface-border text-slate-300'}`}>
          {det.confirmed ? <AlertTriangle className="w-4 h-4 shrink-0" /> : det.raw_alarm ? <CircleHelp className="w-4 h-4 shrink-0" /> : <Check className="w-4 h-4 shrink-0" />}
          <span>{det.confirmed ? 'Persistence confirmed anomaly' : det.raw_alarm ? 'Raw anomaly - persistence gate has not confirmed it' : 'No active residual alarm'}{det.top_channels?.length ? ` · Leading channels: ${channelEvidence(det.top_channels)}` : ''}</span>
        </div>}
        {hypotheses.length > 0 && <div className="mt-4 rounded-sm border border-surface-border bg-white/[0.03] p-3">
          <div className="flex items-center justify-between text-xs font-medium font-mono text-slate-200">
            <span>Fault isolation <span className="font-normal text-slate-500">(Bayesian posterior over registry faults and sensor offsets)</span></span>
            <InfoTooltip
              title="Root-Cause Diagnosis"
              content="Analyzes which mechanical failure is most likely (such as a spark misfire, clogged injector, or coolant leak) versus an innocent sensor wire issue."
              width={300}
            />
          </div>
          <div className="mt-3 space-y-2.5">{hypotheses.map((h, i) => {
            const where = h.cylinder ? `cyl ${h.cylinder}` : h.channel ? h.channel : '';
            const support = (h.supporting ?? []).map((e) => `${e.channel} ${num(e.z, 1)}σ`).join(', ');
            const ambiguous = i > 0 && h.group && h.group === hypotheses[0].group;
            return <div key={`${h.fault_id}-${where}-${i}`}>
              <div className="flex justify-between gap-2 text-xs font-mono"><span className="truncate text-slate-200">{h.fault_id ? `${h.fault_id} · ` : ''}{title(h.name)}{where ? ` · ${where}` : ''}<span className="ml-1.5 text-slate-500">{h.kind === 'SENSOR' ? 'sensor' : h.kind === 'PROCESS' ? 'engine' : ''}{ambiguous ? ' · cannot be told apart' : ''}</span></span><span className="tabular-nums text-slate-300">{h.posterior == null ? NO_DATA : num(h.posterior * 100, 0)}%</span></div>
              <div className="mt-1 h-1 rounded-full bg-surface overflow-hidden border border-surface-border"><div className={`meter-fill h-full ${h.kind === 'NOMINAL' ? 'bg-success' : h.kind === 'SENSOR' ? 'bg-accent' : 'bg-warning'}`} style={{ width: h.posterior == null ? '0%' : `${Math.max(2, h.posterior * 100)}%` }} /></div>
              {(support || h.severity != null) && <div className="mt-1 text-xs font-mono text-slate-500">{h.severity != null ? `est. severity ${num(h.severity, 2)}` : ''}{support ? ` · evidence: ${support}` : ''}</div>}
            </div>;
          })}</div>
          {state?.second_opinion && <SecondOpinionCard opinion={state.second_opinion} />}
        </div>}
        {det?.candidate && <div className="mt-4 rounded-sm border border-accent/40 bg-accent/5 p-3"><div className="flex items-center justify-between"><div className="flex items-center gap-1.5 text-xs font-medium font-mono text-accent"><span>Selected-engine reservoir · tier 1 <span className="font-normal opacity-70">(readout scores, not probabilities)</span></span><InfoTooltip title="Dynamic Pattern Classifier" content="An AI neural network trained to recognize complex vibration and temperature wave patterns to classify tricky, developing faults." width={260} /></div><span className="text-xs font-mono text-accent font-semibold">Candidate: {title(det.candidate.label)}</span></div><div className="mt-3 grid grid-cols-2 sm:grid-cols-3 gap-2">{det.candidate.classes.map((label, i) => <div key={label} className="rounded-sm bg-black/30 border border-surface-border p-2"><div className="truncate text-xs font-mono text-slate-400">{title(label)}</div><div className="mt-1 text-xs font-mono font-medium text-white tabular-nums">{num(det.candidate?.scores[i], 3)}</div></div>)}</div></div>}
      </section>}

      {show('OPERATOR', 'MISSION') && <section className="surface-panel p-4 sm:p-5 rounded-sm">
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-sm font-semibold text-white tracking-tight">Scenario controls</h3>
              <InfoTooltip
                title="Flight Controls & Scenarios"
                content="Adjust flight conditions or inject realistic mechanical faults to test how the engine twin and diagnostic systems respond."
                width={280}
              />
            </div>
            <p className="text-xs font-mono text-slate-400 mt-1">Commands change simulated plant conditions; every client sees the result.</p>
          </div>
          <SlidersHorizontal className="w-4 h-4 text-accent" />
        </div>
        <fieldset disabled={state?.link != null} className="min-w-0 disabled:opacity-60">
        <div className="mt-4 space-y-3">
          {!levers && <div className="text-xs font-mono text-slate-500">Waiting for the server's lever targets…</div>}
          {levers && leverFields.map((field) => <label key={field.key} className="block"><span className="flex justify-between text-xs font-mono text-slate-400"><span>{field.label}</span><span className="tabular-nums text-slate-200 font-semibold">{Math.round(levers[field.key])}{field.unit}</span></span><input className="mt-2 w-full" type="range" min={field.min} max={field.max} value={levers[field.key]} onChange={(e) => setLevers({ ...levers, [field.key]: Number(e.target.value) })} onPointerUp={applyLevers} onKeyUp={(e) => { if (e.key.startsWith('Arrow')) applyLevers(); }} /></label>)}
          {levers && <button onClick={applyLevers} className="w-full rounded-sm border border-surface-border bg-surface-card px-3 py-2 text-xs font-mono text-slate-200 hover:bg-white/5 transition-colors">Apply flight conditions</button>}
        </div>
        <div className="mt-5 border-t border-surface-border pt-4">
          <div className="flex items-center justify-between text-xs font-medium font-mono text-slate-200 uppercase tracking-wider">
            <span>Mission and recording</span>
            <InfoTooltip
              title="Flight Mission & Black-Box"
              content="Fly automated waypoint mission routes and record complete sensor telemetry into a flight log for later review."
              width={260}
            />
          </div>
          <div className="mt-2 flex gap-2">
            <select aria-label="Mission" value={missionId} onChange={(e) => setMissionId(e.target.value)} className="min-w-0 flex-1 rounded-sm border border-surface-border bg-surface-card px-2.5 py-2 text-xs font-mono text-slate-200"><option value="">Choose mission…</option>{availableMissions.map((m) => <option key={m.id} value={m.id}>{m.title}</option>)}</select>
            <button disabled={!missionId || !live} onClick={() => missionCommand('START')} className="rounded-sm border border-surface-border px-3 text-xs font-mono text-slate-200 disabled:opacity-40 hover:bg-white/5">Fly</button>
            <button disabled={!mission || mission.state !== 'RUNNING'} onClick={() => missionCommand('ABORT')} className="rounded-sm border border-surface-border px-3 text-xs font-mono text-slate-200 disabled:opacity-40 hover:bg-white/5">Abort</button>
          </div>
          {mission && <div className="mt-2 text-xs font-mono text-slate-400">{mission.title} · {mission.state} · {mission.phase} · {mission.elapsed_s == null ? NO_DATA : num(mission.elapsed_s / 60, 0)} / {mission.total_s == null ? NO_DATA : num(mission.total_s / 60, 0)} min</div>}
          <div className="mt-2 flex items-center gap-2">
            <button disabled={!live} onClick={recordingCommand} className="rounded-sm border border-surface-border px-3 py-1.5 text-xs font-mono text-slate-200 disabled:opacity-40 hover:bg-white/5">{recording ? 'Stop recording' : 'Record sortie'}</button>
            {lastSortie && <a className="text-xs font-mono text-accent hover:underline" href={`${serverUrl}/api/v1/recordings/${encodeURIComponent(lastSortie)}/report`} target="_blank" rel="noreferrer">Sortie report</a>}
          </div>
        </div>
        <div className="mt-5 border-t border-surface-border pt-4">
          <div className="flex items-center justify-between text-xs font-medium font-mono text-slate-200 uppercase tracking-wider">
            <span>Inject a fault valid for this engine</span>
            <InfoTooltip
              title="Inject a Fault Scenario"
              content="Select a realistic failure (like a spark plug misfire or cooling radiator leak) to watch the system detect, isolate, and highlight the issue in real time."
              width={280}
            />
          </div>
          <div className="mt-2 flex gap-2">
            <select aria-label="Fault" value={faultId} onChange={(e) => setFaultId(e.target.value)} className="min-w-0 flex-1 rounded-sm border border-surface-border bg-surface-card px-2.5 py-2 text-xs font-mono text-slate-200"><option value="">Choose fault…</option>{faults.map((f) => <option key={f.id} value={f.id}>{f.id} · {title(f.name)}</option>)}</select>
            {fault?.scope === 'CYLINDER' && profile && <select aria-label="Cylinder" value={cylinder} onChange={(e) => setCylinder(Number(e.target.value))} className="rounded-sm border border-surface-border bg-surface-card px-2 text-xs font-mono text-slate-200">{Array.from({ length: profile.cylinders }, (_, i) => <option key={i + 1} value={i + 1}>Cyl {i + 1}</option>)}</select>}
            {fault?.scope === 'CHANNEL' && <select value={sensorChannel} onChange={(e) => setSensorChannel(e.target.value)} aria-label="Sensor channel" className="rounded-sm border border-surface-border bg-surface-card px-2 text-xs font-mono text-slate-200"><option value="">Sensor…</option>{Object.keys(state?.readings ?? {}).map((k) => <option key={k} value={k}>{channelLabel(labels, k)}</option>)}</select>}
          </div>
          {fault && <div className="mt-2 flex items-center justify-between gap-2 font-mono"><span className="text-xs text-slate-400">{fault.description}</span><span className="text-xs text-accent font-semibold">{severity != null ? `${Math.round(severity * 100)}%` : NO_DATA}</span></div>}
          {fault && severity != null && <input aria-label="Fault severity" className="mt-2 w-full" type="range" min="0.05" max="1" step="0.05" value={severity} onChange={(e) => setSeverity(Number(e.target.value))} />}
          <button disabled={!fault || !live} onClick={inject} className="mt-2 w-full rounded-sm bg-accent text-white px-3 py-2 text-xs font-mono font-medium disabled:opacity-40 hover:bg-accent/90 transition-colors shadow-sm"><Zap className="inline w-3.5 h-3.5 mr-1.5" />Inject scenario</button>
          {activeFaults.length > 0 && <div className="mt-3 rounded-sm border border-surface-border bg-white/[0.03] p-2.5"><div className="flex items-center justify-between text-xs font-mono text-slate-200"><span>Injected scenarios (training display)</span><button title="Clear injected faults" onClick={() => void run(() => runtime.command('/faults?source=console', 'DELETE'), 'Injected scenarios cleared')} className="flex items-center gap-1 text-slate-200 hover:underline"><RotateCcw className="w-3 h-3" /> Clear all</button></div><div className="mt-1 text-xs font-mono text-slate-300">{activeFaults.map((f) => `${f.fault_id} ${title(f.name)}${f.cylinder ? ` · cyl ${f.cylinder}` : ''} · ${f.source}${f.simulated ? '' : ' · not yet simulated'}`).join('  /  ')}</div></div>}
        </div>
        </fieldset>
      </section>}
    </div>


    {show('MISSION') && <RoutePlannerPanel engineId={runtime.engineId ?? null} api={runtime.api} />}

    {show('ENGINEER') && <section className="surface-panel p-4 sm:p-5 rounded-sm" aria-label="Efficiency">
      <div className="flex items-center gap-2">
        <h3 className="text-sm font-semibold text-white">Efficiency</h3>
        <InfoTooltip
          title="Engine Efficiency"
          content="Shows how effectively the engine turns fuel into mechanical thrust, displaying thermal efficiency percentage and fuel consumption per kilowatt."
          width={280}
        />
      </div>
      <p className="mt-1 text-xs text-slate-400">From the measured fuel flow and the twin's indicated-power estimate (no torque sensor on the engine).</p>
      <div className="mt-3 grid grid-cols-1 sm:grid-cols-3 gap-2">
        {Object.entries(state?.derived ?? {}).map(([key, value]) => <div key={key} className="rounded-sm border border-surface-border p-3">
          <div className="text-xs text-slate-400">{channelLabel(labels, key)}</div>
          <div className="mt-1 text-lg font-mono tabular-nums text-white">{value == null ? NO_DATA
            : key.startsWith('thermal_eff') ? `${num(value * 100, 1)} %` : key.startsWith('bsfc') ? `${num(value, 0)} g/kWh` : `${num(value, 1)} kW`}</div>
        </div>)}
      </div>
      <div className="mt-4 grid grid-cols-1 lg:grid-cols-3 gap-4 items-start">
        <div className="lg:col-span-2">
          <div className="text-xs text-slate-400 mb-1">Thermal efficiency, last simulated hour</div>
          {runtime.engineId && <EfficiencyTrend engineId={runtime.engineId} />}
        </div>
        <div className="rounded-sm border border-surface-border p-3"><TimingReadout timing={state?.timing} /></div>
      </div>
    </section>}
    {show('ENGINEER') && <EngineerPanel residuals={state?.residuals} twin={state?.twin}
      virtualSensors={state?.virtual_sensors} vibration={state?.vibration_orders} />}

    {show('ENGINEER') && <section className="surface-panel p-4 sm:p-5 rounded-sm">
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <h3 className="font-semibold text-white">Live engine channels</h3>
          <InfoTooltip
            title="Live Sensor Bus"
            content="Continuous 20 Hz readings from all onboard engine sensors, including temperature, pressure, fuel flow, and sensor reliability status."
            width={280}
          />
        </div>
        <Radio className="w-4 h-4 text-slate-500" />
      </div>
      <p className="text-xs text-slate-500 mt-1">From the v1 state message · {state?.evidence_class ?? 'SIMULATION'} evidence</p>
      {readings.length ? <div className="mt-4 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6 gap-2">{readings.map(([name, r]) => <div key={name} className="rounded border border-white/[0.06] bg-black/10 px-3 py-2"><div className="truncate text-xs text-slate-500" title={name}>{channelLabel(labels, name)}{r.quality !== 'OK' ? ` · ${r.quality}` : ''}</div><div className="mt-1 text-sm font-medium tabular-nums text-slate-200">{num(r.value, 2)}<span className="ml-1 text-xs text-slate-500">{r.unit}</span></div></div>)}</div> : <div className="mt-4 text-sm text-slate-500">Waiting for calibrated engine frames…</div>}
    </section>}
    <div className="flex items-start gap-2 px-1 text-xs leading-relaxed text-slate-600"><CircleHelp className="w-3.5 h-3.5 shrink-0 mt-0.5" /><span>This console runs virtual plant data (SIMULATION evidence). Detection, isolation and status read only the measured channels; injected scenarios are shown for training only.</span></div>
    <RuntimeGuideModal open={showGuide} onClose={() => setShowGuide(false)} />
    {runtime.engineId && <CanBusInspector engineId={runtime.engineId} serverUrl={serverUrl} isOpen={canInspectorOpen} onClose={() => setCanInspectorOpen(false)} />}
    <CommandPalette
      isOpen={commandPaletteOpen}
      engines={runtime.engines}
      faults={runtime.faults}
      onClose={() => setCommandPaletteOpen(false)}
      selectedEngineId={runtime.engineId ?? null}
      onSelectEngine={(id) => runtime.selectEngine(id)}
      onSelectViewMode={() => {}}
      onOpenCanInspector={() => setCanInspectorOpen(true)}
      onOpenConnectionModal={() => setConnectionModalOpen(true)}
      onToggleVoice={() => {}}
      onInjectFault={(id, sev) => {
        void run(() => runtime.command('/faults', 'POST', {
          fault_id: id,
          severity: sev,
          source: 'console',
          request_id: newRequestId(),
        }), `Fault ${id} injected`);
      }}
      onClearFaults={() => {
        void run(() => runtime.command('/faults', 'DELETE', { source: 'console' }), 'All faults cleared');
      }}
      onSetThrottle={(pct) => {
        void run(() => runtime.command('/levers', 'POST', {
          throttle_pct: pct,
          request_id: newRequestId(),
        }), `Throttle set to ${pct}%`);
      }}
      onEngineCommand={(cmd) => {
        void run(() => runtime.command('/engine', 'POST', {
          command: cmd,
          request_id: newRequestId(),
        }), `Engine ${cmd} command sent`);
      }}
    />
    <ConnectionModal
      isOpen={connectionModalOpen}
      onClose={() => setConnectionModalOpen(false)}
      serverUrl={serverUrl}
      onSave={() => {}}
      isConnected={live}
    />
  </div></LabelsContext.Provider>;
}
