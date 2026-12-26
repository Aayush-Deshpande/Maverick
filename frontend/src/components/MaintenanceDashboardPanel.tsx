import React, { useState, useEffect } from 'react';
import { useLatest } from '../hooks/useLatest';
import { errorText } from '../api/types';
import {
  ClipboardList,
  Shield,
  ShieldCheck,
  UserCheck,
  RefreshCw,
  FileCheck,
  ChevronRight,
} from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { PanelInfoModal } from './PanelInfoModal';
import { useEngineConfig } from '../hooks/useEngineConfig';
import { channelLabel, componentLabel, useLabels } from '../utils/labels';

interface MaintenanceDashboardPanelProps {
  state: UnifiedTelemetryState;
  serverUrl: string;
}

interface WorkOrder {
  action_id: string;
  sortie_id: string;
  subsystem_id: string;
  ata_chapter: string;
  description: string;
  status: 'OPEN' | 'SIGNED_OFF';
  rul_p10_hours?: number | null;
  rul_p50_hours?: number | null;
  limiting_component?: string | null;
  signoff_epoch?: number | null;
  signoff_inspector?: string | null;
}

/** A work order as the v1 store returns it (backend/maintenance/work_orders.py). */
interface V1WorkOrder {
  id: string;
  engine_id: string;
  tail_id?: string | null;
  trigger: string;
  fault_id?: string | null;
  title: string;
  ata_chapter?: string | null;
  action?: string | null;
  mitigation?: string | null;
  status: 'OPEN' | 'IN_WORK' | 'SIGNED_OFF';
  signed_by?: string | null;
  signed_wall?: string | null;
}

const fromV1 = (w: V1WorkOrder): WorkOrder => ({
  action_id: w.id,
  sortie_id: w.tail_id || w.engine_id,
  subsystem_id: w.fault_id || w.trigger,
  ata_chapter: w.ata_chapter || '--',
  description: w.action ? `${w.title}: ${w.action}` : w.title,
  status: w.status === 'SIGNED_OFF' ? 'SIGNED_OFF' : 'OPEN',
  signoff_epoch: w.signed_wall ? Date.parse(w.signed_wall) / 1000 : null,
  signoff_inspector: w.signed_by ?? null,
});

const fmt = (v?: number | null, d = 1) => (v !== undefined && v !== null && Number.isFinite(v) ? v.toFixed(d) : '--');

export const MaintenanceDashboardPanel: React.FC<MaintenanceDashboardPanelProps> = ({ state, serverUrl }) => {
  const a = state.analytics;
  const labels = useLabels();
  const cfg = useEngineConfig(serverUrl, state.engine_id);
  const rul = (state.v1?.prognostics as { rul?: Record<string, unknown> } | null | undefined)?.rul ?? null;
  const lifeUse = a.life_use ?? [];
  const stressed = a.mission_outlook?.stressed_parts ?? [];
  const [workOrders, setWorkOrders] = useState<WorkOrder[]>([]);
  const [rawOrders, setRawOrders] = useState<V1WorkOrder[]>([]);
  const [isLoadingOrders, setIsLoadingOrders] = useState(false);
  const [signoffInspector, setSignoffInspector] = useState('DRDO-TECH-01');
  const [signingOffId, setSigningOffId] = useState<string | null>(null);
  const [feedbackMsg, setFeedbackMsg] = useState<{ text: string; type: 'success' | 'error' } | null>(null);

  // Work orders from the ONE v1 store (the same orders the Engine Runtime console shows) for the focus engine
  const engineId = state.engine_id;
  const shown = useLatest(engineId);
  const fetchWorkOrders = async () => {
    if (!engineId) return;
    try {
      setIsLoadingOrders(true);
      const res = await fetch(`${serverUrl}/api/v1/engines/${encodeURIComponent(engineId)}/work_orders`, { cache: 'no-store' });
      if (res.ok) {
        const data = await res.json() as { work_orders: V1WorkOrder[] };
        if (shown.current !== engineId) return;
        setRawOrders(data.work_orders || []);
        setWorkOrders((data.work_orders || []).map(fromV1));
      }
    } catch (e) {
      console.error('Failed to fetch maintenance orders', e);
    } finally {
      setIsLoadingOrders(false);
    }
  };

  // no polling: the state message lists the open work orders, so refetch only when that list changes
  const openSignature = JSON.stringify((state.v1?.maintenance ?? []).map((w) => [w.id, w.status]));
  useEffect(() => {
    fetchWorkOrders();
  }, [serverUrl, engineId, openSignature]);   // eslint-disable-line react-hooks/exhaustive-deps

  // Sign off an action
  const handleSignOff = async (actionId: string) => {
    try {
      setSigningOffId(actionId);
      setFeedbackMsg(null);
      const res = await fetch(`${serverUrl}/api/v1/work_orders/${encodeURIComponent(actionId)}/transition`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ to: 'SIGNED_OFF', by: signoffInspector.trim() || 'DRDO-TECH-01' }),
      });
      if (res.ok) {
        setFeedbackMsg({ text: `Work order ${actionId} successfully signed off and closed.`, type: 'success' });
        await fetchWorkOrders();
      } else {
        const err = await res.json();
        const detail = typeof err.detail === 'string' ? err.detail : err.detail?.message;
        setFeedbackMsg({ text: `Sign-off failed: ${detail || `HTTP ${res.status}`}`, type: 'error' });
      }
    } catch (e) {
      setFeedbackMsg({ text: `Sign-off error: ${errorText(e)}`, type: 'error' });
    } finally {
      setSigningOffId(null);
    }
  };

  // sensor validation from the state message: each reading carries its quality (backend/detect/sensor_fdi.py)
  const readings = Object.entries(state.v1?.readings ?? {});
  const failedSensors = readings.filter(([, r]) => r.quality === 'QUARANTINED' || r.quality === 'SUSPECT').map(([k]) => k);
  const drift = (state.v1?.detections as { drift?: { alarm?: boolean } | null } | null | undefined)?.drift;
  const driftDetected = !!drift?.alarm;
  const open = rawOrders.filter((w) => w.status !== 'SIGNED_OFF');
  const directive = open.find((w) => w.fault_id && w.fault_id === a.diagnosed_fault_code) ?? open[0] ?? null;

  return (
    <div className="space-y-4">
      {/* Top Banner */}
      <div className="surface-panel p-4 sm:p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 border border-surface-border">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 rounded-sm text-xs font-mono font-semibold bg-accent-dim text-accent border border-accent-muted">
              VIS-04 / CBM-01
            </span>
            <h2 className="text-sm font-semibold text-white tracking-wide font-mono uppercase">
              Ground Crew Maintenance &amp; Condition-Based Health Terminal
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            Certified CBM work-order dispatch, Split-Conformal RUL component life meters, and sensor residual shielding matrix.
          </p>
        </div>

        <div className="flex items-center gap-3 font-mono">
          <div className="flex items-center gap-1.5 px-3 py-1.5 rounded-sm bg-surface-card border border-surface-border text-xs">
            <UserCheck className="w-3.5 h-3.5 text-accent" />
            <input
              type="text"
              value={signoffInspector}
              onChange={(e) => setSignoffInspector(e.target.value)}
              placeholder="Inspector ID"
              className="bg-transparent text-slate-200 text-xs w-28 focus:outline-none border-b border-surface-border focus:border-accent font-mono"
            />
          </div>

          <button
            onClick={fetchWorkOrders}
            disabled={isLoadingOrders}
            className="p-1.5 rounded-sm bg-surface-card border border-surface-border text-slate-400 hover:text-white hover:bg-surface-card-hover transition-colors"
            title="Refresh work orders"
          >
            <RefreshCw className={`w-4 h-4 ${isLoadingOrders ? 'animate-spin text-accent' : ''}`} />
          </button>
        </div>
      </div>

      {feedbackMsg && (
        <div
          className={`p-3 rounded-sm text-xs flex items-center justify-between border font-mono ${
            feedbackMsg.type === 'success'
              ? 'bg-emerald-950/40 text-emerald-300 border-emerald-800/50'
              : 'bg-critical-dim text-critical border-critical-muted'
          }`}
        >
          <span>{feedbackMsg.text}</span>
          <button onClick={() => setFeedbackMsg(null)} className="text-slate-400 hover:text-white ml-2 text-xs">
            Dismiss
          </button>
        </div>
      )}

      {/* Grid 1: Split-Conformal RUL & Component Life Meters (AIM-05, F12) */}
      <div className="surface-panel p-4 space-y-4 border border-surface-border">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-surface-border pb-3">
          <div>
            <div className="flex items-center gap-2">
              <span className="px-2 py-0.5 rounded-sm text-xs font-mono font-semibold bg-accent-dim text-accent border border-accent-muted">
                F12 / AIM-05
              </span>
              <h3 className="text-xs font-semibold text-white uppercase tracking-wider font-mono">
                Remaining Useful Life & Life Use per Part
              </h3>
              <PanelInfoModal
                title="Split-Conformal Remaining Useful Life (RUL)"
                subtitle="Engine RUL with a split-conformal interval; how fast each part is being used up"
                description="Engine remaining useful life comes from a gradient-boosting model trained on simulated run-to-failure tails (evidence class SIMULATION), with a split-conformal interval at the coverage target shown. Life use compares each part with the healthy engine in the same flight condition: 1 is normal, 2 means used up twice as fast. It uses published material laws and the measured temperatures; it does not claim an absolute life."
                formula={`RUL point: model(features of the last window)
Conformal scores: s_i = |y_i − ŷ_i| on held-out calibration tails
Interval: ŷ ± Quantile(s, ⌈(n+1)(1−α)⌉ / n),  coverage target 1 − α
Oil: Arrhenius, 110.5 kJ/mol.  Turbine: Larson-Miller, alloy 713C.  Head k: Coffin-Manson, A356 (provisional)`}
                calculationSteps={[
                  { label: 'Features', detail: 'Residual trends and engine hours over the last window (backend/prognose/rul_service.py).' },
                  { label: 'Model', detail: 'Gradient boosting, trained per engine on simulated tails (data/models/rul_<engine>.seed.pkl).' },
                  { label: 'Interval', detail: 'Split-conformal quantile of calibration errors; the empirical coverage is reported in the model card.' },
                  { label: 'Life use', detail: 'backend/prognose/life_use.py: law at the measured temperature divided by the law at the expected one, per cylinder.' },
                ]}
                sensorInputs={['prognostics.rul', 'prognostics.life_use']}
                thresholds={rul?.coverage_target != null ? `Coverage target ${(Number(rul.coverage_target) * 100).toFixed(0)}%` : 'No RUL model for this engine'}
                provenance={`${String(rul?.trained_on ?? 'no model')}; life laws: configs/life_laws.json`}
              />
            </div>
            <p className="text-xs text-slate-400 mt-0.5 font-mono">
              Engine RUL from simulated engines (SIMULATION, not a measured life), then how fast each part is being used up now.
            </p>
          </div>

          <div className="px-2.5 py-1 rounded-sm bg-surface-card border border-surface-border text-xs font-mono text-slate-300 flex items-center gap-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-accent" />
            <span>{rul?.coverage_target != null ? `Coverage target ${(Number(rul.coverage_target) * 100).toFixed(0)}%` : 'RUL: NO DATA'}</span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div className="p-3.5 rounded border bg-surface-card border-surface-border space-y-2">
            <span className="text-xs font-semibold text-white block">Engine remaining useful life</span>
            <span className="text-xs text-slate-500 font-mono block">{rul?.status === 'OK' ? String(rul.method ?? '') : String(rul?.reason ?? 'no estimate yet')}</span>
            <div className="grid grid-cols-3 gap-1 pt-2 border-t border-surface-border/50 text-center font-mono">
              {[['Lower', a.rul_p10_hours], ['Median', a.rul_p50_hours], ['Upper', a.rul_p90_hours ?? null]].map(([label, v]) => (
                <div key={label as string} className="bg-white/[0.02] p-1 rounded">
                  <span className="text-xs text-slate-500 block">{label as string}</span>
                  <span className="text-xs font-semibold text-slate-200">{v != null ? `${fmt(v as number, 0)}h` : '--'}</span>
                </div>
              ))}
            </div>
            {Array.isArray(rul?.assumes_repair_of) && rul.assumes_repair_of.length > 0 && <div className="text-xs text-warning">Wear life with {rul.assumes_repair_of.join(', ')} repaired first</div>}
            <div className="text-xs font-mono text-slate-500">
              TBO (config): {cfg?.tbo_hours != null ? `${cfg.tbo_hours} h` : '--'} · engine hours: {rul?.engine_hours != null ? fmt(Number(rul.engine_hours), 2) : '--'}
            </div>
          </div>
          <div className="md:col-span-2 p-3.5 rounded border bg-surface-card border-surface-border">
            <span className="text-xs font-semibold text-white block mb-2">Life use now, against the healthy engine in the same flight condition</span>
            {lifeUse.length === 0 ? <p className="text-xs text-slate-500">NO DATA</p> : (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-1">
                {lifeUse.map((p) => (
                  <div key={p.part} className="flex items-center justify-between gap-2 text-xs border-b border-surface-border/50 py-0.5">
                    <span className="text-slate-300 truncate">{componentLabel(labels, p.part)}{p.provisional && <span className="ml-1.5 text-slate-500">provisional</span>}</span>
                    <span className={`font-mono font-semibold ${p.rate != null && p.rate >= 2 ? 'text-warning' : 'text-slate-200'}`}>
                      {p.rate == null ? 'NO DATA' : p.rate === 1 ? 'normal' : `${fmt(p.rate, 1)}x`}
                    </span>
                  </div>
                ))}
                {stressed.length > 0 && <p className="sm:col-span-2 pt-1 text-xs text-warning">
                  Under extra stress from {stressed[0].fault_id}: {stressed.filter((x) => x.fault_id === stressed[0].fault_id).map((x) => componentLabel(labels, x.part)).join(', ')} ({stressed[0].mechanism})
                </p>}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Grid 2: CBM Work Orders & Sign-off Queue (VIS-08, CBM-01) */}
      <div className="surface-panel p-4 space-y-3">
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <div className="flex items-center gap-2">
            <ClipboardList className="w-4 h-4 text-emerald-400" />
            <h3 className="text-xs font-semibold text-white uppercase tracking-wider">
              CBM Work Order Dispatch &amp; Inspector Sign-Off Queue
            </h3>
            <PanelInfoModal
              title="Automated Condition-Based Maintenance (CBM) Dispatch"
              subtitle="VIS-08 / CBM-01 ATA-100 Digital Action Management"
              description="Automates maintenance action generation from real-time digital twin fault isolations. Mails and logs cryptographically signed work orders directly to appropriate Air Transport Association (ATA) chapters with digital technician sign-off (e.g. DRDO-TECH-01) and immutable audit log preservation."
              formula={`Work Order Trigger: If (Diagnosed_Fault_ID > 0) ∨ (RUL_p10 < Sortie_Hours)
ATA Chapter Routing:
  ATA-24: Electrical Power & Bus Voltage Sags
  ATA-72: Engine Core & Cylinder Head Thermal Surges
  ATA-73: Engine Fuel & Injector Clogs
  ATA-74: Ignition Harness & Spark Misfires
  ATA-79: Engine Lubrication & Oil Circuit Leaks
Sign-Off State Transition: Status: OPEN ➔ SIGNED_OFF (Timestamp + Inspector ID)`}
              calculationSteps={[
                { label: 'Fault Isolation Mapping', detail: 'Maps confirmed diagnosis hypotheses to prescriptive maintenance repair cards.' },
                { label: 'Work Order Packaging', detail: 'Attaches snapshot of limiting telemetry, affected ATA chapter, sortie ID, and component RUL bounds.' },
                { label: 'Technician Action', detail: 'Authorizes certified technician to execute physical inspection or part replacement.' },
                { label: 'Digital Sign-Off', detail: 'Appends electronic signature and moves task into closed audit history ledger.' },
              ]}
              sensorInputs={['Diagnosed Fault ID', 'Limiting Component', 'RUL Predictions', 'Sortie ID', 'Inspector Credentials']}
              thresholds="Auto-Dispatch: Any confirmed fault hypothesis | Resolution Requirement: Mandatory sign-off before dispatch"
              provenance="ATA-100 Specification for Manufacturer Technical Data & DRDO CBM-01 Airworthiness Standard"
            />
          </div>
          <span className="text-xs font-mono text-slate-500">
            {workOrders.filter((w) => w.status === 'OPEN').length} Open Orders
          </span>
        </div>

        {workOrders.length === 0 ? (
          <div className="text-xs text-slate-500 bg-surface-card p-4 rounded border border-surface-border text-center">
            No maintenance work orders have been logged yet. Any simulated or telemetry-detected fault will automatically generate an ATA-coded work order.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="text-xs uppercase tracking-wider text-slate-500 border-b border-surface-border text-left">
                  <th className="py-2 pr-3">Action ID</th>
                  <th className="py-2 px-3">ATA Chapter</th>
                  <th className="py-2 px-3">Sortie</th>
                  <th className="py-2 px-3">Description</th>
                  <th className="py-2 px-3">Status</th>
                  <th className="py-2 pl-3 text-right">Sign-Off Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border/50">
                {workOrders.map((wo) => {
                  const isOpen = wo.status === 'OPEN';
                  return (
                    <tr key={wo.action_id} className="hover:bg-white/[0.02]">
                      <td className="py-2.5 pr-3 font-mono font-medium text-slate-300">
                        {wo.action_id}
                      </td>
                      <td className="py-2.5 px-3">
                        <span className="px-1.5 py-0.5 rounded text-xs font-mono bg-white/5 border border-surface-border text-slate-300">
                          {wo.ata_chapter}
                        </span>
                      </td>
                      <td className="py-2.5 px-3 font-mono text-slate-400">{wo.sortie_id}</td>
                      <td className="py-2.5 px-3 text-slate-300 max-w-xs truncate" title={wo.description}>
                        {wo.description}
                      </td>
                      <td className="py-2.5 px-3">
                        <span
                          className={`px-2 py-0.5 rounded text-xs font-mono font-semibold border ${
                            isOpen
                              ? 'bg-amber-500/10 text-amber-300 border-amber-500/30'
                              : 'bg-emerald-500/10 text-emerald-300 border-emerald-500/30'
                          }`}
                        >
                          {isOpen ? 'OPEN' : 'SIGNED OFF'}
                        </span>
                      </td>
                      <td className="py-2.5 pl-3 text-right">
                        {isOpen ? (
                          <button
                            onClick={() => handleSignOff(wo.action_id)}
                            disabled={signingOffId === wo.action_id}
                            className="px-2.5 py-1 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 hover:bg-emerald-500/30 text-xs font-medium transition-colors disabled:opacity-50"
                          >
                            {signingOffId === wo.action_id ? 'Signing...' : 'Sign-Off & Close'}
                          </button>
                        ) : (
                          <span className="text-xs font-mono text-slate-500">
                            Closed by {wo.signoff_inspector || 'Inspector'}
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Grid 3: Sensor Sanity Matrix & Residual Shielding (FDP-06, F14) */}
      <div className="surface-panel p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-surface-border pb-2">
          <div className="flex items-center gap-2">
            <Shield className="w-4 h-4 text-accent" />
            <h3 className="text-xs font-semibold text-white uppercase tracking-wider">
              Transducer Sanity &amp; Residual Shielding Matrix (F14 / FDP-06)
            </h3>
            <PanelInfoModal
              title="Transducer Sanity & Residual Shielding Matrix"
              subtitle="F14 / FDP-06 Sensor Fault Detection & Isolation (FDI)"
              description="Continuous real-time sanity checking across 14 analog and digital engine transducer channels. Shields the downstream digital twin and prognostic models by detecting open circuits, stuck sensors, out-of-range ADC clippings, and standing calibration drifts before they pollute anomaly scores."
              formula={`Range Clamp: y_min,i ≤ y_i(t) ≤ y_max,i
Slew Rate Limit: |(y_i(t) - y_i(t - Δt)) / Δt| ≤ Slew_max,i
Noise Variance Check: Var(y_i, window) ≥ σ²_noise_floor (detects frozen values)
Calibration Drift Offset: δ_drift,i = (1/T_warmup) · ∫ (y_i(t) - ŷ_i(t)) dt
Quarantine Policy: If channel i fails ➔ isolate channel from Kalman innovation vector`}
              calculationSteps={[
                { label: 'Signal Range Gate', detail: 'Verifies sensor voltage/current stays within physical instrumentation bounds (e.g., CHT: -40°C to +200°C).' },
                { label: 'Derivative Rate Check', detail: 'Validates that signal rate-of-change does not exceed physical thermal inertia or pressure dynamics.' },
                { label: 'Noise Variance Verification', detail: 'Flags zero-variance static signals as frozen ADC or disconnected bus lines.' },
                { label: 'Residual Shielding Quarantine', detail: 'Automatically suppresses faulted sensors so downstream neural network and RUL estimators are not misled.' },
              ]}
              sensorInputs={readings.map(([k]) => k)}
              thresholds="Ranges and rates per sensor kind: configs/detect.json fdi"
              provenance="backend/detect/sensor_fdi.py; configs/detect.json"
            />
          </div>

          <div className="flex items-center gap-2">
            <span
              className={`px-2 py-0.5 rounded text-xs font-mono font-semibold border ${
                driftDetected
                  ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
                  : 'bg-emerald-500/10 text-emerald-300 border-emerald-500/20'
              }`}
            >
              {driftDetected ? 'DRIFT ALARM (CUSUM)' : 'NO DRIFT ALARM'}
            </span>

            <span
              className={`px-2 py-0.5 rounded text-xs font-mono font-semibold border ${
                failedSensors.length > 0
                  ? 'bg-critical-dim text-critical border-critical-muted'
                  : 'bg-surface-card text-slate-400 border-surface-border'
              }`}
            >
              Sensors flagged: {failedSensors.length}
            </span>
          </div>
        </div>

        <p className="text-xs text-slate-400">
          Range, rate and stuck-value checks per sensor. A failed sensor is quarantined: detection skips it and the twin publishes its own estimate instead, marked VIRTUAL.
        </p>

        <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-7 gap-2">
          {readings.map(([key, r]) => {
            const bad = r.quality === 'QUARANTINED' || r.quality === 'SUSPECT';
            return (
              <div key={key} className={`p-2 rounded border text-xs ${bad ? 'bg-critical-dim border-critical-muted text-critical' : 'bg-surface-card border-surface-border text-slate-300'}`}>
                <div className="text-xs text-slate-500 truncate">{channelLabel(labels, key)}</div>
                <div className="font-mono font-semibold mt-0.5">{r.value != null ? `${fmt(r.value, r.unit === 'bar' ? 2 : 1)} ${r.unit}` : 'NO DATA'}</div>
                <div className="text-xs font-mono mt-1">
                  <span className={bad ? 'text-critical font-bold' : r.quality === 'VIRTUAL' ? 'text-accent' : 'text-emerald-400'}>{r.quality ?? 'OK'}</span>
                </div>
              </div>
            );
          })}
        </div>

      </div>

      {/* Grid 4: Prescriptive Action & Emergency Procedure (VIS-08, AIM-07) */}
      <div className="surface-panel p-4 space-y-3">
        <div className="flex items-center justify-between border-b border-surface-border pb-2">
          <div className="flex items-center gap-2">
            <FileCheck className="w-4 h-4 text-accent" />
            <h3 className="text-xs font-semibold text-white uppercase tracking-wider">
              Diagnosed Prescriptive Action &amp; Maintenance Directives
            </h3>
          </div>
          <span className="text-xs font-mono text-slate-400">
            {directive ? `ATA: ${directive.ata_chapter ?? '--'} · ${directive.fault_id ?? directive.trigger}` : 'no open work order'}
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="bg-surface-card p-3 rounded border border-surface-border space-y-2">
            <span className="text-xs font-mono text-slate-500 block uppercase">
              Prescriptive Corrective Procedure
            </span>
            <p className="text-slate-200 leading-relaxed">
              {directive?.action ?? 'No open work order: no maintenance action is due.'}
            </p>
            <div className="pt-2 border-t border-surface-border/50 text-xs text-slate-400 font-mono">
              Diagnosis: <span className="text-slate-200">{a.diagnosed_fault_code ? `${a.diagnosed_fault_code} ${a.diagnosed_fault_name ?? ''}` : 'none'}</span>
            </div>
          </div>

          <div className="bg-surface-card p-3 rounded border border-surface-border space-y-2">
            <span className="text-xs font-mono text-slate-500 block uppercase">
              In-flight mitigation
            </span>
            {directive?.mitigation ? (
              <p className="flex items-start gap-1.5 text-slate-300">
                <ChevronRight className="w-3.5 h-3.5 text-accent shrink-0 mt-0.5" />
                <span>{directive.mitigation}</span>
              </p>
            ) : (
              <p className="text-slate-500 italic">No in-flight mitigation for the open work orders.</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
