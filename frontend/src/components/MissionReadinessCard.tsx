import React from 'react';
import { CheckCircle2, AlertTriangle, AlertOctagon, Clock } from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { PanelInfoModal } from './PanelInfoModal';
import { channelLabel, componentLabel, useLabels } from '../utils/labels';

interface MissionReadinessCardProps {
  state: UnifiedTelemetryState;
}

const fmt = (v: number | null | undefined, d = 1) => (v != null && Number.isFinite(v) ? v.toFixed(d) : '--');
const hours = (s: number) => s / 3600;
const fmtPct = (p: number | null) => (p == null ? 'NO DATA' : `${(p * 100).toFixed(1)}%`);

export const MissionReadinessCard: React.FC<MissionReadinessCardProps> = ({ state }) => {
  const a = state.analytics;
  const labels = useLabels();
  const rel = a.mission_outlook;
  const ttl = a.time_to_limit ?? [];

  const goNoGoClasses =
    a.go_no_go === 'GO'
      ? 'bg-success-dim text-success border-success-muted'
      : a.go_no_go === 'CAUTION'
      ? 'bg-warning-dim text-warning border-warning-muted'
      : a.go_no_go === 'NO-GO'
      ? 'bg-critical-dim text-critical border-critical-muted'
      : 'bg-accent-dim text-accent border-accent-muted';


  return (
    <div className="surface-panel p-4 sm:p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-surface-border pb-3 flex-wrap gap-2">
        <div>
          <div className="flex items-center gap-1.5">
            <h2 className="text-xs font-semibold text-white">Pre-Flight Mission Readiness</h2>
            <PanelInfoModal
              title="Pre-Flight Mission Readiness & Go/No-Go Gate"
              subtitle="Status, remaining life and mission outlook"
              description="The Go/No-Go is the status evaluator's level: certified limits, engine state and confident fault hypotheses (configs/status.json), graded by severity (D60). Remaining useful life comes from a gradient-boosting model trained on simulated run-to-failure tails, with a split-conformal interval. Time-to-limit extrapolates each drifting residual to its limit. The mission outlook is the chance that no limit is reached before the planned mission ends, from those crossings. The chance of no power loss is shown only for engines with a published in-flight failure rate (ATSB AR-2013-107 for Rotax), as an average for a healthy engine."
              formula={`Status: max over rules (limits, engine state, hypotheses graded by severity)
RUL: point = model(x);  interval = point ± conformal quantile (coverage target shown)
Time to limit: Theil-Sen / quadratic fit of the residual trend, extrapolated to the limit
Mission outlook: P = (1/N) Σ 1[no limit crossing in trial n]`}
              calculationSteps={[
                { label: 'Status', detail: 'backend/status: the level and the first reason are shown on the left.' },
                { label: 'RUL', detail: 'backend/prognose/rul_service.py: lower bound and median of the conformal interval.' },
                { label: 'Time to limit', detail: 'backend/prognose/trends.py: one row per channel trending toward a limit inside the horizon.' },
                { label: 'Mission outlook', detail: `Monte Carlo over the planned profile${rel?.n_trials ? ` (${rel.n_trials} trials)` : ''}, backend/mission/outlook.py.` },
              ]}
              sensorInputs={['status', 'prognostics.rul', 'prognostics.time_to_limit', 'reliability']}
              thresholds="Status levels: GO, ADVISORY, CAUTION, NO-GO (D4)"
              provenance={'backend/status, backend/prognose, backend/mission'}
            />
          </div>
          <p className="text-xs text-slate-500">Status, remaining life and mission outlook over the planned profile</p>
        </div>
        <span className="text-xs font-mono text-slate-500">
          Planned profile: <span className="text-slate-300">{a.planned_sortie_hours != null ? `${fmt(a.planned_sortie_hours, 1)} h${rel?.mission_profile ? ` (${rel.mission_profile})` : ''}` : 'NO DATA'}</span>
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        <div className={`md:col-span-2 p-4 border flex items-center gap-3.5 ${goNoGoClasses}`}>
          {a.go_no_go === 'GO' ? (
            <CheckCircle2 className="w-8 h-8 shrink-0" />
          ) : a.go_no_go === 'CAUTION' ? (
            <AlertTriangle className="w-8 h-8 shrink-0" />
          ) : (
            <AlertOctagon className="w-8 h-8 shrink-0" />
          )}
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs uppercase font-medium tracking-wide text-slate-400">Mission feasibility advisory</span>
              <span className="text-xs font-mono font-semibold px-2 py-0.5 bg-black/15 border border-current/30">{a.go_no_go ?? 'NO DATA'}</span>
            </div>
            <p className="text-xs mt-1 opacity-90 leading-relaxed">{a.go_no_go_reason ?? (a.go_no_go === 'GO' ? 'All limits, engine state and hypotheses nominal.' : 'Waiting for the status evaluator.')}</p>
          </div>
        </div>

        <div className="surface-panel p-4 flex items-center gap-3">
          <div className="w-9 h-9 bg-accent-dim flex items-center justify-center text-accent shrink-0">
            <Clock className="w-4 h-4" />
          </div>
          <div>
            <span className="text-xs text-slate-500 font-medium block">Remaining useful life</span>
            <div className="flex items-baseline gap-1 mt-0.5">
              <span className="text-lg font-semibold text-white">{a.rul_p10_hours == null ? 'NO DATA' : `${fmt(a.rul_p10_hours, 0)}h`}</span>
              <span className="text-xs text-slate-500">lower</span>
              <span className="text-slate-700 mx-1">/</span>
              <span className="text-base font-medium text-slate-300">{a.rul_p50_hours == null ? '--' : `${fmt(a.rul_p50_hours, 0)}h`}</span>
              <span className="text-xs text-slate-500">median</span>
            </div>
            <span className="text-xs text-slate-600">{a.rul_coverage_target != null ? `${(a.rul_coverage_target * 100).toFixed(0)}% interval · SIMULATION estimate` : 'no RUL estimate yet'}</span>
            {!!a.rul_assumes_repair_of?.length && <span className="block text-xs text-warning">Wear life with {a.rul_assumes_repair_of.join(', ')} repaired first</span>}
          </div>
        </div>
      </div>

      {/* Per-component RUL breakdown - doc §1.2 "Multi-Subsystem Health Interrogation" */}
      <div>
        <div className="flex items-baseline gap-2 mb-2">
          <span className="text-xs font-mono text-slate-600">05</span>
          <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-300">Time to Limit</h3>
          <span className="text-xs text-slate-600">- residual trends extrapolated to the engine's limits</span>
        </div>
        {ttl.length === 0 ? (
          <div className="text-xs text-slate-500 border border-surface-border bg-surface-card px-3 py-3">
            No channel is trending toward a limit inside the projection horizon.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs border-collapse">
              <thead>
                <tr className="text-xs uppercase tracking-wider text-slate-500 border-b border-surface-border">
                  <th className="text-left font-medium py-1.5 pr-2">Channel</th>
                  <th className="text-right font-medium py-1.5 px-2">Limit</th>
                  <th className="text-right font-medium py-1.5 px-2">Time to limit</th>
                  <th className="text-right font-medium py-1.5 pl-2">Interval</th>
                </tr>
              </thead>
              <tbody>
                {ttl.map((row, i) => (
                  <tr key={row.channel} className={`border-b border-surface-border/60 last:border-0 ${i === 0 ? 'bg-critical-dim/40' : ''}`}>
                    <td className="py-1.5 pr-2 font-medium text-slate-300">
                      {channelLabel(labels, row.channel)}
                      {i === 0 && <span className="ml-1.5 text-xs text-critical font-semibold">SOONEST</span>}
                    </td>
                    <td className="text-right py-1.5 px-2 font-mono text-slate-400">{fmt(row.limit, 1)}</td>
                    <td className={`text-right py-1.5 px-2 font-mono font-semibold ${i === 0 ? 'text-critical' : 'text-slate-200'}`}>{fmt(hours(row.time_to_limit_s), 2)} h</td>
                    <td className="text-right py-1.5 pl-2 font-mono text-slate-500">{fmt(hours(row.low_s), 2)}–{fmt(hours(row.high_s), 2)} h</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Live Mission Reliability & Limiting Subsystem */}
      {rel && (
        <div className="border-t border-surface-border pt-3">
          <div className="flex items-baseline gap-2 mb-2">
            <span className="text-xs font-mono text-slate-600">06</span>
            <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-300">Mission outlook</h3>
            <span className="text-xs text-slate-600">- {rel.method}{rel.n_trials ? `, ${rel.n_trials} trials` : ''}</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
            <div className="bg-surface-card p-2.5 rounded border border-surface-border">
              <span className="text-xs text-slate-500 block">No engine limit reached in {fmt(rel.mission_hours, 1)} h</span>
              <span className="text-base font-bold font-mono text-slate-200">{(rel.no_limit_probability * 100).toFixed(0)}%</span>
            </div>
            <div className="bg-surface-card p-2.5 rounded border border-surface-border">
              <span className="text-xs text-slate-500 block">First to give way</span>
              <span className="text-xs font-semibold text-slate-200 mt-1 block truncate">
                {rel.limiting_component ? componentLabel(labels, rel.limiting_component) : 'nothing found'}
              </span>
            </div>
            <div className="bg-surface-card p-2.5 rounded border border-surface-border">
              <span className="text-xs text-slate-500 block">No power loss, average healthy engine</span>
              <span className="text-xs font-semibold text-slate-200 mt-1 block" title={rel.mission_reliability_basis ?? undefined}>
                {rel.mission_reliability != null
                  ? `${fmtPct(rel.mission_reliability)} (${fmtPct(rel.mission_reliability_low)} to ${fmtPct(rel.mission_reliability_high)}), published fleet rate`
                  : (rel.mission_reliability_basis?.split(/[.(]/)[0].trim() ?? 'NO DATA')}
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Emergency Glide Polar & Diversion Airfield Reachability */}
      {a.glide_assessment && (
        <div className="border-t border-surface-border pt-3">
          <div className="flex items-baseline justify-between mb-2">
            <div className="flex items-baseline gap-2">
              <span className="text-xs font-mono text-slate-600">07</span>
              <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-300">Emergency Glide Reachability &amp; Diversion Bases</h3>
            </div>
            <span className="text-xs font-mono text-accent">
              L/D {fmt(a.glide_assessment.glide_ratio)}:1 | Range {fmt(a.glide_assessment.still_air_range_km)} km | V_glide {fmt(a.glide_assessment.speed_best_glide_kt, 0)} kt
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-2">
            {(a.glide_assessment.reachable_airfields ?? []).map((af) => (
              <div
                key={af.airfield_id}
                className={`p-2 rounded border text-xs flex flex-col justify-between ${
                  af.is_reachable
                    ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-300'
                    : 'bg-critical-dim border-critical-muted text-slate-400'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold truncate">{af.name}</span>
                  <span className={`text-xs font-mono font-bold px-1 rounded ${af.is_reachable ? 'bg-emerald-500/20 text-emerald-300' : 'bg-red-500/20 text-red-300'}`}>
                    {af.is_reachable ? 'REACHABLE' : 'UNREACHABLE'}
                  </span>
                </div>
                <div className="mt-1 flex items-baseline justify-between text-xs font-mono">
                  <span>{fmt(af.distance_km)} km</span>
                  <span className={af.alt_margin_ft >= 0 ? 'text-emerald-400' : 'text-critical'}>
                    {af.alt_margin_ft >= 0 ? '+' : ''}{fmt(af.alt_margin_ft, 0)} ft
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
