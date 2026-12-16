import React from 'react';
import { Activity, Gauge } from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { useEngineConfig, limitStatus, limitText, type LimitSpec } from '../hooks/useEngineConfig';
import { channelLabel, useLabels } from '../utils/labels';
import { PanelInfoModal } from './PanelInfoModal';

/* Live readings of the focus engine (Phase 2): every row is a reading in the v1 state message, so the panel shows
   exactly the channels this engine has (2 or 4 cylinders, carburettor or common rail). Limits come from the engine
   config (configs/engines/*.json with their source), the residual z from the detector; nothing is a literal here. */

interface ReadingsPanelProps {
  state: UnifiedTelemetryState;
  serverUrl: string;
}

type Status = 'NOMINAL' | 'WARNING' | 'CRITICAL';

const statusColor: Record<Status, string> = { NOMINAL: 'text-slate-200', WARNING: 'text-warning', CRITICAL: 'text-critical' };
const statusDot: Record<Status, string> = { NOMINAL: 'bg-success/70', WARNING: 'bg-warning', CRITICAL: 'bg-critical' };
const THERMAL = /^(cht|egt)\[|^(oil_t|coolant_t|gearbox_t|fuel_t)$/;

const fmt = (v: number | null | undefined, d = 1) => (v != null && Number.isFinite(v) ? v.toFixed(d) : '--');
const decimals = (unit: string) => (unit === 'bar' || unit === 'V' ? 2 : unit === 'rpm' ? 0 : 1);

const StatChip: React.FC<{ label: string; value: string; sub?: string }> = ({ label, value, sub }) => (
  <div className="border border-surface-border bg-surface-card px-3 py-2 flex flex-col gap-0.5 min-w-0 hover:border-surface-border-strong hover:bg-surface-card-hover transition-all duration-150 rounded-xs">
    <span className="text-xs uppercase tracking-wider text-slate-500 truncate">{label}</span>
    <span className="text-sm font-mono font-semibold text-slate-100 truncate">{value}</span>
    {sub && <span className="text-xs font-mono text-slate-500 truncate">{sub}</span>}
  </div>
);

const SectionLabel: React.FC<{ index: string; title: string; caption: string }> = ({ index, title, caption }) => (
  <div className="flex items-baseline gap-2 mb-2">
    <span className="text-xs font-mono text-slate-600">{index}</span>
    <h3 className="text-xs font-semibold uppercase tracking-wide text-slate-300">{title}</h3>
    <span className="text-xs text-slate-600">- {caption}</span>
  </div>
);

/** cht[2] -> limits.cht and residual cht_2; scalars use their own name. */
function keys(name: string): { limit: string; residual: string } {
  const m = /^(\w+)\[(\d+)\]$/.exec(name);
  return m ? { limit: m[1], residual: `${m[1]}_${m[2]}` } : { limit: name, residual: name };
}

export const ReadingsPanel: React.FC<ReadingsPanelProps> = ({ state, serverUrl }) => {
  const labels = useLabels();
  const cfg = useEngineConfig(serverUrl, state.engine_id);
  const m = state.v1;
  const t = state.telemetry;
  const residuals = m?.residuals ?? {};
  const limits: Record<string, LimitSpec> = cfg?.limits ?? {};
  // the status evaluator's own verdict per channel wins (it applies rpm-dependent and transient rules the static
  // config band cannot show); the config band is the fallback for channels it says nothing about
  const level = m?.status?.level;
  const flagged = new Map<string, { text: string; status: Status }>();
  for (const r of m?.status?.reasons ?? []) {
    if (r.channel) flagged.set(r.channel, { text: r.text, status: level === 'NO-GO' ? 'CRITICAL' : 'WARNING' });
  }

  const rows = Object.entries(m?.readings ?? {}).map(([name, r]) => {
    const k = keys(name);
    const spec = limits[k.limit];
    const z = residuals[k.residual];
    const verdict = flagged.get(name) ?? flagged.get(k.residual);
    return {
      name, label: channelLabel(labels, name), value: r.value, unit: r.unit, quality: r.quality ?? 'OK',
      z: typeof z === 'number' ? z : null, status: verdict?.status ?? (limitStatus(r.value, spec) as Status | null),
      limit: verdict ? verdict.text : limitText(spec),
    };
  });
  const thermalRows = rows.filter((r) => THERMAL.test(r.name));
  const otherRows = rows.filter((r) => !THERMAL.test(r.name));
  const anomalyScore = state.analytics.anomaly_score;
  const suspect = rows.filter((r) => r.quality !== 'OK' && r.quality !== 'VIRTUAL');

  const renderChannelTable = (list: typeof rows) => (
    <div className="overflow-x-auto">
      <table className="w-full text-xs border-collapse">
        <thead>
          <tr className="text-xs uppercase tracking-wider text-slate-500 border-b border-surface-border">
            <th className="text-left font-medium py-1.5 pr-2">Channel</th>
            <th className="text-right font-medium py-1.5 px-2">Reading<div className="text-xs text-slate-600 normal-case">sensor value</div></th>
            <th className="text-right font-medium py-1.5 px-2">Residual z<div className="text-xs text-slate-600 normal-case">vs engine model, σ</div></th>
            <th className="text-left font-medium py-1.5 px-2">Limits<div className="text-xs text-slate-600 normal-case">engine config</div></th>
            <th className="text-left font-medium py-1.5 pl-2">Status<div className="text-xs text-slate-600 normal-case">vs limits</div></th>
          </tr>
        </thead>
        <tbody>
          {list.map((r) => (
            <tr key={r.name} className="border-b border-surface-border/60 last:border-0 hover:bg-black/[0.03] transition-colors">
              <td className="py-1.5 pr-2 font-medium text-slate-300">
                {r.label}
                {r.quality !== 'OK' && <span className="ml-1.5 text-xs font-mono text-warning">{r.quality}</span>}
              </td>
              <td className={`text-right py-1.5 px-2 font-mono font-semibold ${r.status ? statusColor[r.status] : 'text-slate-300'}`}>
                {r.value != null ? <>{fmt(r.value, decimals(r.unit))} <span className="text-slate-600 font-normal">{r.unit}</span></> : <span className="text-slate-500 font-normal">NO DATA</span>}
              </td>
              <td className="text-right py-1.5 px-2 font-mono text-slate-400">
                {r.z !== null ? `${r.z > 0 ? '+' : ''}${r.z.toFixed(2)}σ` : '--'}
              </td>
              <td className="py-1.5 px-2 font-mono text-slate-500">{r.limit}</td>
              <td className="py-1.5 pl-2">
                {r.status ? (
                  <span className={`inline-flex items-center gap-1.5 text-xs font-medium ${statusColor[r.status]}`}>
                    <span className={`w-1.5 h-1.5 rounded-full ${statusDot[r.status]}`} />
                    {r.status}
                  </span>
                ) : <span className="text-slate-500 font-mono text-xs">{r.value == null ? 'NO DATA' : 'no limit'}</span>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );

  return (
    <div className="surface-panel p-4 sm:p-5 space-y-5">
      <div className="flex items-center justify-between border-b border-surface-border pb-3 flex-wrap gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 bg-accent-dim flex items-center justify-center text-accent">
            <Activity className="w-3.5 h-3.5" />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="text-xs font-semibold text-white">Live Engine Readings &amp; Residuals</h2>
              <PanelInfoModal
                title="Live Engine Readings & Model Residuals"
                subtitle="Measured channels against the calibrated engine model"
                description={`Every channel this engine reports (${rows.length} on ${cfg?.display_name ?? 'this engine'}). Each reading is compared with what the calibrated engine model expects at the same rpm, manifold pressure, altitude and outside air temperature; the difference, divided by the channel's measured noise, is the residual z. Limits are the engine's published operating limits from its config file.`}
                formula={`Residual z:  z_i = (y_measured,i − y_model,i) / σ_i
σ_i: the channel's noise, measured during calibration of this engine
Status: CRITICAL outside the warning (red-line) limits, WARNING outside the normal band`}
                calculationSteps={[
                  { label: 'State message', detail: 'Readings arrive on /ws/v1 with unit and sensor quality (OK, SUSPECT, QUARANTINED, VIRTUAL).' },
                  { label: 'Engine model', detail: 'The calibrated reference predicts each channel from the operating point (backend/detect/calibration.py).' },
                  { label: 'Residual', detail: 'Measured minus predicted, in noise sigmas; the detector and the fault isolator use the same z.' },
                  { label: 'Limits', detail: 'Normal band and warning limits from configs/engines/<engine>.json, each with its source document.' },
                ]}
                sensorInputs={rows.map((r) => r.name)}
                thresholds={cfg ? Object.entries(cfg.limits).map(([k, v]) => `${k}: ${limitText(v)}`).join(' | ') : 'loading engine config'}
                provenance={cfg ? Array.from(new Set(Object.values(cfg.limits).map((v) => v.ref).filter(Boolean))).join('; ') : '--'}
              />
            </div>
            <p className="text-xs text-slate-500">{cfg?.display_name ?? state.engine_id ?? 'engine'}: measured channels against the engine model</p>
          </div>
        </div>
        <div className="flex items-center gap-3 text-xs">
          <span className="text-slate-500">
            Detector score:{' '}
            <span className="font-mono font-semibold text-slate-300">{fmt(anomalyScore, 2)}</span>
          </span>
          <span className="text-slate-500">
            Sensor quality:{' '}
            <span className={`font-mono font-semibold ${suspect.length ? 'text-warning' : 'text-success'}`}>
              {rows.length === 0 ? 'NO DATA' : suspect.length ? `${suspect.length} SUSPECT` : 'ALL OK'}
            </span>
          </span>
        </div>
      </div>

      <div>
        <SectionLabel index="01" title="Operating Point" caption="what the engine model is conditioned on" />
        <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-5 gap-2">
          <StatChip label="Engine RPM" value={fmt(t.ENGINE_RPM, 0)} sub="crankshaft" />
          <StatChip label="Prop RPM" value={fmt(t.PROP_RPM, 0)} sub={cfg?.gearbox_ratio ? `i = ${cfg.gearbox_ratio}` : 'direct / no ratio in config'} />
          <StatChip label="Throttle" value={t.TPS != null ? `${fmt(t.TPS, 0)}%` : 'NO DATA'} sub="lever" />
          <StatChip label="Altitude" value={t.ALTITUDE_FT != null ? `${fmt(t.ALTITUDE_FT / 1000, 1)}k ft` : 'NO DATA'} />
          <StatChip label="OAT" value={t.OAT_C != null ? `${fmt(t.OAT_C, 1)}°C` : 'NO DATA'} />
          <StatChip label="True Airspeed" value={t.TAS_KNOTS != null ? `${fmt(t.TAS_KNOTS, 0)} kt` : 'NO DATA'} />
          <StatChip label="Indicated power" value={t.POWER_KW != null ? `${fmt(t.POWER_KW, 1)} kW` : 'NO DATA'} sub="twin estimate" />
          <StatChip label="Flight Phase" value={t.FLIGHT_PHASE ?? 'manual'} sub={t.FLIGHT_PHASE ? 'mission profile' : 'no mission flying'} />
        </div>
      </div>

      <div>
        <SectionLabel index="02" title="Thermal Channels" caption={`${thermalRows.length} channels`} />
        {renderChannelTable(thermalRows)}
      </div>
      <div>
        <SectionLabel index="03" title="Speed, Pressure, Fuel & Electrical" caption={`${otherRows.length} channels`} />
        {renderChannelTable(otherRows)}
      </div>

      <div className="pt-1 flex items-start gap-2 text-xs text-slate-600 border-t border-surface-border">
        <Gauge className="w-3 h-3 mt-0.5 shrink-0" />
        <span>
          Readings, residuals and limits are the same values the engine console, 3D twin and copilot read. A channel this engine
          does not have is not listed; a sensor that reports nothing shows NO DATA.
        </span>
      </div>
    </div>
  );
};
