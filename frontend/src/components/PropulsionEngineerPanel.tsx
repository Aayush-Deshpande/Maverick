import React, { useEffect, useRef, useState } from 'react';
import { Cpu, Flame, Activity, Waves, Timer, Gauge } from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { useEngineConfig, limitStatus } from '../hooks/useEngineConfig';
import { channelLabel, componentLabel, useLabels } from '../utils/labels';
import { PanelInfoModal } from './PanelInfoModal';
import { EfficiencyTrend, TimingReadout } from './EfficiencyTrend';

/* Propulsion engineer view of the focus engine (Phase 2): power and efficiency from the twin's estimates, the UKF's
   health parameters, the virtual sensors, how early the twin detects compared with the published limits, and the
   vibration orders. Ratings and limits come from the engine config; every number from the state message. */

interface PropulsionEngineerPanelProps {
  state: UnifiedTelemetryState;
  serverUrl: string;
}

interface TwinParam { name: string; location: string; mean: number; std?: number; ci_lower?: number; ci_upper?: number }

const fmt = (v: number | null | undefined, d = 1) => (v != null && Number.isFinite(v) ? v.toFixed(d) : '--');
const SECONDS_PER_MINUTE = 60;

/* Virtual sensors published by backend/twin/virtual_sensors.py: display name and unit. Unknown keys are humanized. */
const VIRTUAL: Record<string, { label: string; unit: string; d: number }> = {
  P_ind_kw: { label: 'Indicated power', unit: 'kW', d: 1 },
  P_max_bar: { label: 'Peak cylinder pressure', unit: 'bar', d: 1 },
  TIT_degC: { label: 'Turbine inlet temperature', unit: '°C', d: 0 },
  h_min_um: { label: 'Minimum oil-film thickness', unit: 'µm', d: 2 },
};

const Section: React.FC<{ icon: React.ReactNode; title: string; info: React.ReactNode; children: React.ReactNode }> = ({ icon, title, info, children }) => (
  <div className="surface-panel p-4 space-y-3">
    <div className="flex items-center gap-2 border-b border-surface-border pb-2">
      <span className="text-accent">{icon}</span>
      <h3 className="text-xs font-semibold text-white">{title}</h3>
      {info}
    </div>
    {children}
  </div>
);

const Row: React.FC<{ label: string; value: string; sub?: string; tone?: string }> = ({ label, value, sub, tone }) => (
  <div className="flex items-baseline justify-between gap-2 border-b border-surface-border/50 py-1 text-xs">
    <span className="text-slate-400">{label}</span>
    <span className="text-right">
      <span className={`font-mono font-semibold ${tone ?? 'text-slate-200'}`}>{value}</span>
      {sub && <span className="block text-slate-600 font-mono">{sub}</span>}
    </span>
  </div>
);

export const PropulsionEngineerPanel: React.FC<PropulsionEngineerPanelProps> = ({ state, serverUrl }) => {
  const labels = useLabels();
  const cfg = useEngineConfig(serverUrl, state.engine_id);
  const t = state.telemetry;
  const m = state.v1;
  const simT = m?.sim_time_s ?? null;

  // --- power and efficiency (twin estimates against the engine's ratings)
  const power = t.POWER_KW;
  const rated = typeof cfg?.rated_power_kw === 'number' ? cfg.rated_power_kw : null;
  const mcp = typeof cfg?.max_continuous_power_kw === 'number' ? cfg.max_continuous_power_kw as number : null;
  const powerPct = power != null && rated ? (power / rated) * 100 : null;

  // --- twin (UKF) health parameters
  const twin = (m?.twin ?? null) as { nis?: number; params?: TwinParam[] } | null;
  const params = twin?.params ?? [];

  // --- detection vs limits: sim time of the first confirmed detection and of the first limit breach since reset
  const det = (m?.detections ?? null) as { confirmed?: boolean } | null;
  const breached = Object.entries(m?.readings ?? {}).filter(([name, r]) => {
    const key = name.replace(/\[\d+\]$/, '');
    return limitStatus(r.value, cfg?.limits[key]) === 'CRITICAL';
  });
  const [marks, setMarks] = useState<{ detect: number | null; limit: number | null; limitChannel: string | null }>({ detect: null, limit: null, limitChannel: null });
  const engineRef = useRef(state.engine_id);
  useEffect(() => {
    if (engineRef.current !== state.engine_id) {               // another engine: start over
      engineRef.current = state.engine_id;
      setMarks({ detect: null, limit: null, limitChannel: null });
      return;
    }
    if (simT == null) return;
    setMarks((prev) => ({
      detect: prev.detect ?? (det?.confirmed ? simT : null),
      limit: prev.limit ?? (breached.length ? simT : null),
      limitChannel: prev.limitChannel ?? (breached.length ? breached[0][0] : null),
    }));
  }, [simT, det?.confirmed, breached.length, state.engine_id]);    // eslint-disable-line react-hooks/exhaustive-deps
  const lead = marks.detect != null && marks.limit != null ? marks.limit - marks.detect : null;

  // --- vibration orders (whatever this engine's accelerometer model publishes)
  const orders = Object.entries(t.vibration_orders ?? {});
  const residuals = m?.residuals ?? {};
  const freqHz = (order: string): number | null => {
    if (order === '1X' && t.ENGINE_RPM != null) return t.ENGINE_RPM / SECONDS_PER_MINUTE;
    if (order === 'prop_1X' && t.PROP_RPM != null) return t.PROP_RPM / SECONDS_PER_MINUTE;
    return null;
  };

  return (
    <div className="space-y-4">
      <div className="surface-panel p-4 flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 bg-accent-dim flex items-center justify-center text-accent"><Cpu className="w-3.5 h-3.5" /></div>
          <div>
            <h2 className="text-xs font-semibold text-white">Propulsion Engineer Console</h2>
            <p className="text-xs text-slate-500">{cfg?.display_name ?? state.engine_id}: twin estimates, health parameters and early warning</p>
          </div>
        </div>
        <span className="text-xs font-mono text-slate-400">engine state: <span className="text-slate-200">{m?.engine_state ?? 'NO DATA'}</span></span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Section icon={<Gauge className="w-3.5 h-3.5" />} title="Power & Efficiency" info={
          <PanelInfoModal title="Power & Efficiency" subtitle="Twin estimates against the engine's ratings"
            description="No torque sensor is fitted, so power is the twin's indicated-power estimate from the measured fuel flow, speed and manifold pressure. Indicated figures exclude friction, so they read above brake values on the data sheet."
            formula={`P_ind = m_fuel,burnt · LHV · η_i          (backend/twin/virtual_sensors.py)
BSFC_ind = fuel_flow / P_ind
η_th,ind = P_ind / (fuel_flow · LHV)`}
            sensorInputs={['fuel_flow', 'rpm', 'map_kpa']}
            provenance={`Ratings: ${String(cfg?.source ?? 'configs/engines')}`} />}>
          <Row label="Indicated power (estimate)" value={power != null ? `${fmt(power)} kW` : 'NO DATA'}
            sub={powerPct != null ? `${fmt(powerPct, 0)}% of rated ${fmt(rated)} kW` : undefined} />
          <Row label="Max continuous / rated (config)" value={`${fmt(mcp)} / ${fmt(rated)} kW`}
            sub={cfg ? `${fmt(cfg.max_continuous_rpm ?? null, 0)} / ${fmt(cfg.rated_rpm ?? null, 0)} rpm` : undefined} />
          <Row label="BSFC (indicated, estimate)" value={t.BSFC_G_KWH != null ? `${fmt(t.BSFC_G_KWH, 0)} g/kWh` : 'NO DATA'}
            sub={cfg?.nominal_bsfc_g_kwh != null ? `data sheet ${fmt(cfg.nominal_bsfc_g_kwh, 0)} g/kWh (brake)` : undefined} />
          <Row label="Thermal efficiency (indicated)" value={t.THERMAL_EFFICIENCY != null ? `${fmt(t.THERMAL_EFFICIENCY * 100)}%` : 'NO DATA'} />
          <Row label="Fuel flow" value={t.FUEL_FLOW != null ? `${fmt(t.FUEL_FLOW, 2)} kg/h` : 'NO DATA'} />
          <Row label="Manifold pressure" value={t.MAP != null ? `${fmt(t.MAP)} kPa` : 'NO DATA'} />
          <div className="pt-2 text-xs text-slate-400">Thermal efficiency, last simulated hour</div>
          {state.engine_id && <EfficiencyTrend engineId={state.engine_id} />}
          <TimingReadout timing={m?.timing} />
        </Section>

        <Section icon={<Flame className="w-3.5 h-3.5" />} title="Virtual Sensors" info={
          <PanelInfoModal title="Virtual Sensors" subtitle="Quantities no sensor measures"
            description="Estimated every tick from measured readings with the engine model equations and calibrated constants; a missing input gives NO DATA. Bearing geometry for the oil-film estimate is ASSUMED."
            formula={`P_max = MAP · CR^n + f_peak · (γ − 1) · m_burnt · LHV / V_c
TIT = EGT_mean − f_manifold · (EGT_mean − T_amb)   (turbo engines)
h_min = c · (1 − ε)   (Ocvirk short journal bearing)`}
            provenance="backend/twin/virtual_sensors.py; configs/physics" />}>
          {Object.entries(m?.virtual_sensors ?? {}).length === 0
            ? <p className="text-xs text-slate-500">NO DATA</p>
            : Object.entries(m?.virtual_sensors ?? {}).map(([k, v]) => {
              const spec = VIRTUAL[k];
              return <Row key={k} label={spec?.label ?? channelLabel(labels, k)} value={`${fmt(v, spec?.d ?? 2)} ${spec?.unit ?? ''}`} />;
            })}
        </Section>

        <Section icon={<Activity className="w-3.5 h-3.5" />} title="Twin Health Parameters (UKF)" info={
          <PanelInfoModal title="Twin Health Parameters" subtitle="Unscented Kalman filter state observer"
            description="The observer tracks the cooling effectiveness of each cylinder, the radiator and the oil cooler as slowly varying parameters, with a 95% interval. A drop means that path removes less heat than the calibrated engine. NIS is the normalised innovation squared: large values mean the model and the sensors disagree."
            formula={`x_k = f(x_k−1, u_k) + w,  y_k = h(x_k) + v   (augmented with η parameters)
NIS = νᵀ S⁻¹ ν`}
            provenance="backend/twin/sim_ukf.py" />}>
          <Row label="NIS" value={fmt(twin?.nis ?? null, 2)} />
          {params.length === 0 ? <p className="text-xs text-slate-500">NO DATA (observer not initialised)</p> : params.map((p) => (
            <Row key={`${p.name}-${p.location}`} label={`${p.name} · ${componentLabel(labels, p.location)}`}
              value={fmt(p.mean, 3)} sub={p.ci_lower != null && p.ci_upper != null ? `95% ${fmt(p.ci_lower, 3)}–${fmt(p.ci_upper, 3)}` : undefined} />
          ))}
        </Section>

        <Section icon={<Timer className="w-3.5 h-3.5" />} title="Twin vs Conventional Limits" info={
          <PanelInfoModal title="Twin vs Conventional Limits" subtitle="Detection lead time, measured in simulated seconds"
            description="Records the simulated time of the first confirmed twin detection and of the first reading outside its published warning limit since the last reset. The difference is the lead time the twin gives over a conventional limit alarm."
            formula="lead = t_first_limit_breach − t_first_confirmed_detection   (sim time)"
            thresholds={cfg ? Object.entries(cfg.limits).map(([k, v]) => `${k}: ${v.warning_low ?? '-'} / ${v.warning_high ?? '-'} ${v.unit ?? ''}`).join(' | ') : undefined}
            provenance="limits: configs/engines; detection: backend/detect" />}>
          <Row label="First confirmed detection" value={marks.detect != null ? `t = ${fmt(marks.detect, 1)} s` : 'none yet'} />
          <Row label="First limit breach" value={marks.limit != null ? `t = ${fmt(marks.limit, 1)} s` : 'none yet'}
            sub={marks.limitChannel ? channelLabel(labels, marks.limitChannel) : undefined} />
          <Row label="Lead time" value={lead != null ? `${fmt(lead, 1)} s` : marks.detect != null ? 'detected, no limit crossed' : '--'}
            tone={lead != null && lead > 0 ? 'text-success' : undefined} />
          <Row label="Readings outside warning limits now" value={String(breached.length)} tone={breached.length ? 'text-critical' : undefined} />
          <button onClick={() => setMarks({ detect: null, limit: null, limitChannel: null })}
            className="mt-1 rounded-sm border border-surface-border px-3 py-1 text-xs font-mono text-slate-300 hover:bg-white/5">Reset timer</button>
        </Section>
      </div>

      <Section icon={<Waves className="w-3.5 h-3.5" />} title="Vibration Orders" info={
        <PanelInfoModal title="Vibration Orders" subtitle="Order amplitudes from the engine accelerometer"
          description="Order tracking splits the accelerometer signal into amplitudes at multiples of shaft speed. Which orders exist depends on the engine (reduction gearbox, turbocharger). Each order has its own residual z against the calibrated engine."
          formula={`f_1X = rpm / 60;  f_prop = prop_rpm / 60`}
          provenance="backend/sim (accelerometer model); residuals from backend/detect" />}>
        {orders.length === 0 ? <p className="text-xs text-slate-500">NO DATA</p> : (
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-2">
            {orders.map(([k, v]) => {
              const z = residuals[`vib_${k}`];
              const f = freqHz(k);
              return (
                <div key={k} className="bg-surface-card p-2.5 rounded border border-surface-border">
                  <span className="text-xs text-slate-500 block">{channelLabel(labels, `vib_${k}`)}</span>
                  <span className="text-sm font-bold font-mono text-slate-200">{fmt(v, 3)}</span>
                  <span className="text-xs text-slate-500 block font-mono">{f != null ? `${fmt(f, 1)} Hz · ` : ''}{typeof z === 'number' ? `${z > 0 ? '+' : ''}${z.toFixed(1)}σ` : 'no residual'}</span>
                </div>
              );
            })}
          </div>
        )}
      </Section>
    </div>
  );
};
