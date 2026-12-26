import React from 'react';
import { FunctionSquare, ChevronRight } from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { channelLabel, useLabels } from '../utils/labels';
import { PanelInfoModal } from './PanelInfoModal';

/* The four calculations between a reading and the Go/No-Go, with the numbers the runtime computed this tick (the v1
   state message): detector scores against their fitted thresholds, sensor validation, fault isolation, prognostics.
   Nothing is recomputed or re-derived here. */

interface CalculationsPanelProps {
  state: UnifiedTelemetryState;
}

type Tone = 'nominal' | 'warning' | 'critical' | 'accent';

const fmt = (v: number | null | undefined, d = 2) => (v != null && Number.isFinite(v) ? v.toFixed(d) : '--');

const Formula: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div className="font-mono text-[12px] leading-relaxed text-accent bg-black/25 border border-surface-border px-3 py-2">
    {children}
  </div>
);

const CalcCard: React.FC<{
  step: string;
  title: string;
  purpose: string;
  formula: React.ReactNode;
  inputs: { label: string; value: string }[];
  result: { label: string; value: string; tone: Tone };
}> = ({ step, title, purpose, formula, inputs, result }) => {
  const toneClass = {
    nominal: 'text-success border-success-muted bg-success-dim',
    warning: 'text-warning border-warning-muted bg-warning-dim',
    critical: 'text-critical border-critical-muted bg-critical-dim',
    accent: 'text-accent border-accent-muted bg-accent-dim',
  }[result.tone];

  return (
    <div className="border border-surface-border bg-surface-card p-3.5 space-y-2.5 flex flex-col">
      <div className="flex items-start gap-2">
        <span className="text-xs font-mono text-slate-600 mt-0.5 shrink-0">{step}</span>
        <div>
          <h4 className="text-xs font-semibold text-slate-100">{title}</h4>
          <p className="text-xs text-slate-500 leading-snug">{purpose}</p>
        </div>
      </div>
      {formula}
      <div className="grid grid-cols-2 gap-x-3 gap-y-1 text-xs">
        {inputs.map((inp) => (
          <div key={inp.label} className="flex justify-between gap-2 border-b border-surface-border/50 py-0.5">
            <span className="text-slate-500">{inp.label}</span>
            <span className="font-mono text-slate-300 text-right">{inp.value}</span>
          </div>
        ))}
      </div>
      <div className={`mt-auto flex items-center justify-between px-2.5 py-1.5 border text-xs font-medium ${toneClass}`}>
        <span className="flex items-center gap-1"><ChevronRight className="w-3 h-3" />{result.label}</span>
        <span className="font-mono font-semibold">{result.value}</span>
      </div>
    </div>
  );
};

interface Detections {
  confirmed?: boolean;
  raw_alarm?: boolean;
  top_channels?: [string, number][];
  scores?: Record<string, number>;
  ratios?: Record<string, number>;
  drift?: { alarm?: boolean; channel?: string | null } | null;
  novelty?: { ratio?: number; alarm?: boolean } | null;
}

const levelTone = (level: string | null | undefined): Tone =>
  level === 'GO' ? 'nominal' : level === 'ADVISORY' ? 'accent' : level === 'CAUTION' ? 'warning' : level === 'NO-GO' ? 'critical' : 'accent';

export const CalculationsPanel: React.FC<CalculationsPanelProps> = ({ state }) => {
  const labels = useLabels();
  const a = state.analytics;
  const m = state.v1;
  const det = (m?.detections ?? null) as Detections | null;
  const ratios = det?.ratios ?? {};
  const worstScorer = Object.entries(ratios).sort((x, y) => y[1] - x[1])[0];
  const top = (det?.top_channels ?? []).slice(0, 3);

  const readings = Object.entries(m?.readings ?? {});
  const flagged = readings.filter(([, r]) => r.quality === 'SUSPECT' || r.quality === 'QUARANTINED');
  const virtual = readings.filter(([, r]) => r.quality === 'VIRTUAL');

  const hyps = a.hypotheses ?? [];
  const lead = hyps[0];
  const rel = a.mission_outlook;
  const reasons = m?.status?.reasons ?? [];

  return (
    <div className="surface-panel p-4 sm:p-5 space-y-4">
      <div className="flex items-center gap-2.5 border-b border-surface-border pb-3">
        <div className="w-7 h-7 bg-accent-dim flex items-center justify-center text-accent">
          <FunctionSquare className="w-3.5 h-3.5" />
        </div>
        <div>
          <div className="flex items-center gap-1.5">
            <h2 className="text-xs font-semibold text-white">Detection Logic &amp; Prognostic Calculations</h2>
            <PanelInfoModal
              title="Detection, Isolation and Prognostics Pipeline"
              subtitle="What runs on every tick, in order"
              description="The twin never reads the injected fault. It compares every measured channel with the calibrated engine model, scores the residual vector with several detectors whose thresholds were fitted on this engine's own healthy data, waits for the alarm to persist, then ranks fault hypotheses by how well each fault's calibrated signature explains the residuals. Prognostics and mission reliability run on the same evidence."
              formula={`Residual: z_i = (y_i − ŷ_i) / σ_i            (ŷ: calibrated engine model)
Detectors: score_s(z) vs threshold_s     (split-conformal threshold, α from configs/detect.json)
Confirmed: k of the last n raw alarms   (persistence gate, configs/detect.json)
Isolation: P(fault | z) ∝ P(z | signature_fault) · P(fault)
Status: limits, engine state and confident hypotheses (configs/status.json)`}
              calculationSteps={[
                { label: '1. Sensor validation', detail: 'Range, rate and stuck checks per sensor (configs/detect.json fdi); a bad sensor is quarantined so it cannot pass as an engine fault.' },
                { label: '2. Detection', detail: 'Mahalanobis, max |z|, fly-bloom readout and CUSUM drift scorers, each against its own fitted threshold, behind a persistence gate.' },
                { label: '3. Isolation', detail: 'Bayesian ranking of registry faults by their measured signatures (configs/diagnose/signatures).' },
                { label: '4. Prognostics', detail: 'Time-to-limit from residual trends, RUL from the conformal model, mission outlook by Monte Carlo over the planned profile.' },
              ]}
              sensorInputs={readings.map(([k]) => k)}
              thresholds="Detector thresholds are fitted per engine on healthy data; ratio > 1 means over threshold"
              provenance="backend/detect, backend/diagnose, backend/status, backend/prognose"
            />
          </div>
          <p className="text-xs text-slate-500">The four calculations between a reading and the Go/No-Go, with this tick's numbers</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-3">
        <CalcCard
          step="01"
          title="Sensor Validation"
          purpose="A failed or stuck sensor is quarantined before detection, so a wiring fault cannot masquerade as an engine fault."
          formula={<Formula>range: y_min ≤ y ≤ y_max · rate: |dy/dt| ≤ slew · stuck: var(y) ≥ noise floor</Formula>}
          inputs={[
            { label: 'Channels reporting', value: String(readings.length) },
            { label: 'Suspect / quarantined', value: flagged.length ? flagged.map(([k]) => channelLabel(labels, k)).join(', ') : 'none' },
            { label: 'Virtual (model-estimated)', value: String(virtual.length) },
            { label: 'Source', value: m?.source ?? '--' },
          ]}
          result={{ label: 'Sensor validation', value: readings.length === 0 ? 'NO DATA' : flagged.length ? `${flagged.length} FLAGGED` : 'ALL OK', tone: flagged.length ? 'warning' : 'nominal' }}
        />

        <CalcCard
          step="02"
          title="Residual Detection"
          purpose="Each detector scores the residual vector against a threshold fitted on this engine's healthy data; an alarm must persist to be confirmed."
          formula={<Formula>ratio_s = score_s / threshold_s · raw alarm: any ratio_s &gt; 1 · confirmed: k of last n</Formula>}
          inputs={[
            ...Object.entries(ratios).slice(0, 4).map(([k, v]) => ({ label: `${k} ratio`, value: fmt(v) })),
            { label: 'Top channels', value: top.length ? top.map(([c, z]) => `${channelLabel(labels, c)} ${fmt(z, 1)}σ`).join(', ') : '--' },
          ]}
          result={{
            label: det ? (det.confirmed ? 'Confirmed anomaly' : det.raw_alarm ? 'Raw alarm (not yet persistent)' : 'No anomaly') : 'Detector',
            value: det ? (worstScorer ? `${worstScorer[0]} ${fmt(worstScorer[1])}×` : '--') : 'NO DATA (calibrating)',
            tone: det?.confirmed ? 'critical' : det?.raw_alarm ? 'warning' : 'nominal',
          }}
        />

        <CalcCard
          step="03"
          title="Fault Isolation"
          purpose="Ranks registry faults by how well each fault's calibrated signature explains the residuals. A diagnosis is shown only above the status posterior."
          formula={<Formula>P(fault | z) ∝ P(z | signature) · P(fault)</Formula>}
          inputs={hyps.length ? hyps.slice(0, 4).map((h) => ({
            label: `${h.fault_id ?? h.name}${h.cylinder ? ` cyl ${h.cylinder}` : ''}`,
            value: h.posterior != null ? `${(h.posterior * 100).toFixed(0)}%` : '--',
          })) : [{ label: 'Hypotheses', value: 'none (no confirmed anomaly)' }]}
          result={{
            label: a.diagnosed_fault_code ? 'Diagnosis' : 'Leading hypothesis',
            value: a.diagnosed_fault_code ? `${a.diagnosed_fault_code} ${a.diagnosed_fault_name ?? ''}` : lead?.fault_id ? `${lead.fault_id} (below threshold)` : 'nominal leads',
            tone: a.diagnosed_fault_code ? 'warning' : 'nominal',
          }}
        />

        <CalcCard
          step="04"
          title="Prognostics & Go / No-Go"
          purpose="Status from limits, engine state and confident hypotheses; RUL from the conformal model (SIMULATION); mission outlook by Monte Carlo over the predicted times to each limit."
          formula={<Formula>P(no engine limit reached over the profile | present trends)</Formula>}
          inputs={[
            { label: 'RUL (lower / median)', value: a.rul_p50_hours != null ? `${fmt(a.rul_p10_hours, 0)} / ${fmt(a.rul_p50_hours, 0)} h` : 'NO DATA' },
            { label: 'Coverage target', value: a.rul_coverage_target != null ? `${(a.rul_coverage_target * 100).toFixed(0)}%` : '--' },
            { label: 'Chance of no limit reached', value: rel ? `${(rel.no_limit_probability * 100).toFixed(0)}%` : 'NO DATA' },
            { label: 'Monte Carlo trials', value: rel?.n_trials != null ? String(rel.n_trials) : '--' },
            { label: 'Profile', value: rel?.mission_profile ?? '--' },
            { label: 'Limiting component', value: a.limiting_component ?? '--' },
          ]}
          result={{ label: reasons.length ? reasons[0].text : 'Status', value: a.go_no_go ?? 'NO DATA', tone: levelTone(a.go_no_go) }}
        />
      </div>
    </div>
  );
};
