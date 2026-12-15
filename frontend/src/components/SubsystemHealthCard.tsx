import { isDiagnosed } from '../utils/diagnosis';
import React from 'react';
import { Cog, Fuel, Zap, Flame, Wrench, HeartPulse, ShieldCheck, AlertTriangle } from 'lucide-react';
import { UnifiedTelemetryState } from '../types/telemetry';
import { PanelInfoModal } from './PanelInfoModal';

interface SubsystemHealthCardProps {
  state: UnifiedTelemetryState;
}

interface SubsystemItem {
  id: string;
  name: string;
  sublabel: string;
  score: number | null;                  // null = no measured channel in this subsystem (NO DATA)
  physicsParam: string;
  icon: React.ReactNode;
}

export const SubsystemHealthCard: React.FC<SubsystemHealthCardProps> = ({ state }) => {
  // no residuals yet (calibrating): every subsystem is NO DATA, never a healthy-looking default
  const sub = state.analytics.subsystem_health ?? { propulsion: null, fuel_system: null, electrical: null, thermal: null, mechanical: null };
  const overallHealth = state.analytics.health_index;
  const isFaulted = isDiagnosed(state.analytics);

  const subsystems: SubsystemItem[] = [
    {
      id: 'propulsion',
      name: 'Propulsion Core',
      sublabel: 'Crankshaft & Combustion',
      physicsParam: 'Engine speed & manifold pressure',
      score: sub.propulsion,
      icon: <Cog className="w-4 h-4" />,
    },
    {
      id: 'fuel_system',
      name: 'Fuel System',
      sublabel: 'Fuel Supply & Metering',
      physicsParam: 'Fuel Flow & Rail Pressure',
      score: sub.fuel_system,
      icon: <Fuel className="w-4 h-4" />,
    },
    {
      id: 'electrical',
      name: 'Electrical',
      sublabel: 'Charging & Bus',
      physicsParam: 'Bus voltage & battery current',
      score: sub.electrical,
      icon: <Zap className="w-4 h-4" />,
    },
    {
      id: 'thermal',
      name: 'Thermal & Cooling',
      sublabel: 'Heads, Exhaust & Oil',
      physicsParam: 'CHT, EGT, oil & coolant temperature',
      score: sub.thermal,
      icon: <Flame className="w-4 h-4" />,
    },
    {
      id: 'mechanical',
      name: 'Drivetrain & Gearbox',
      sublabel: 'Crank, Gearbox & Propeller',
      physicsParam: 'Vibration orders',
      score: sub.mechanical,
      icon: <Wrench className="w-4 h-4" />,
    },
  ];

  const getScoreClasses = (val: number | null | undefined) => {
    if (val == null) return 'text-slate-400 bg-white/5 border-surface-border';
    if (val < 0.5) return 'text-critical bg-critical-dim border-critical-muted';
    if (val < 0.8) return 'text-warning bg-warning-dim border-warning-muted';
    return 'text-success bg-success-dim border-success-muted';
  };

  const getBarColor = (val: number | null) => {
    if (val == null) return 'bg-slate-600';
    if (val < 0.5) return 'bg-critical';
    if (val < 0.8) return 'bg-warning';
    return 'bg-success';
  };

  const getStatusText = (val: number | null) => {
    if (val == null) return 'NO DATA';
    if (val < 0.5) return 'DEGRADED';
    if (val < 0.8) return 'CAUTION';
    return 'NOMINAL';
  };

  return (
    <div className="surface-panel  p-4 sm:p-5 space-y-4">
      <div className="flex items-center justify-between border-b border-surface-border pb-3 flex-wrap gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-sm bg-accent-dim flex items-center justify-center text-accent">
            <HeartPulse className={`w-3.5 h-3.5 ${isFaulted ? 'text-critical' : 'text-accent'}`} />
          </div>
          <div>
            <div className="flex items-center gap-1.5">
              <h2 className="text-xs font-semibold text-white">
                Physical Subsystem Health Index
              </h2>
              <PanelInfoModal
                title="Physical Subsystem Health Index"
                subtitle="5 Coupled Subsystem Degradation & Health Scoring"
                description="Aggregates sensor measurements, physics residuals, and anomaly scores across 5 coupled engine subsystems: Propulsion Core, Fuel Injection, Electrical & FADEC, Thermal & Cooling, and Drivetrain / Gearbox. Computes health indices on a 0–100% scale with individual degradation attribution."
                formula={`Subsystem health from its worst measured residual:
  H_sub = curve(max_j |z_j|),  j over the subsystem's channels
  curve: piecewise linear through the points in configs/ui/tactical.json
         (0-2.8 sigma normal noise band, 2.8-5 sigma drift, above 5 sigma degradation; ASSUMED)
Engine health index: H = min over subsystems (the worst one)`}
                calculationSteps={[
                  { label: 'Subsystem Partition', detail: 'Each detector channel belongs to one subsystem (configs/ui/tactical.json): speed and manifold pressure, fuel, electrical, temperatures, vibration orders.' },
                  { label: 'Worst Residual', detail: 'The largest |z| among the subsystem\'s measured channels, in noise sigmas of the calibrated engine model.' },
                  { label: 'Health Curve', detail: 'Mapped to 0-100% by the configured curve. Display only: detection, diagnosis and status never read it.' },
                  { label: 'Engine Health', detail: 'The worst subsystem. A subsystem with no measured channel on this engine shows NO DATA.' },
                ]}
                sensorInputs={Object.keys(state.v1?.residuals ?? {})}
                thresholds="Bar colours: green >= 80%, amber 50-80%, red < 50%"
                provenance="configs/ui/tactical.json (curve ported from the earlier GCS adapter, ASSUMED); residuals from backend/detect"
              />
            </div>
            <p className="text-xs text-slate-500">Worst model residual per subsystem</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs text-slate-500">
            Health index:
          </span>
          <span
            className={`text-xs font-mono font-semibold px-2.5 py-1 rounded-sm border flex items-center gap-1.5 ${getScoreClasses(
              overallHealth
            )}`}
          >
            {overallHealth != null && overallHealth >= 0.8 ? (
              <ShieldCheck className="w-3.5 h-3.5" />
            ) : overallHealth != null ? (
              <AlertTriangle className="w-3.5 h-3.5" />
            ) : null}
            <span>{overallHealth != null ? `${(overallHealth * 100).toFixed(0)}%` : 'NO DATA'}</span>
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-5 gap-3.5">
        {subsystems.map((item) => {
          const pct = item.score == null ? 0 : Math.max(0, Math.min(100, Math.round(item.score * 100)));
          return (
            <div
              key={item.id}
              className="bg-white/[0.02] p-3.5 rounded-sm border border-surface-border flex flex-col justify-between space-y-3 hover:border-surface-border-strong hover:bg-white/[0.04] transition-colors"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2.5">
                  <div
                    className={`w-8 h-8 rounded-sm flex items-center justify-center border ${getScoreClasses(
                      item.score
                    )}`}
                  >
                    {item.icon}
                  </div>
                  <div>
                    <h3 className="text-xs font-medium text-white leading-tight">
                      {item.name}
                    </h3>
                    <p className="text-xs text-slate-500">
                      {item.sublabel}
                    </p>
                  </div>
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span
                    className={`text-xs font-mono font-semibold px-1.5 py-0.5 rounded border ${getScoreClasses(
                      item.score
                    )}`}
                  >
                    {getStatusText(item.score)}
                  </span>
                  <span className="font-semibold font-mono text-white">{item.score == null ? '--' : `${pct}%`}</span>
                </div>

                <div className="w-full bg-black/20 h-1.5 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${getBarColor(item.score)}`}
                    style={{ width: `${pct}%` }}
                  />
                </div>

                <div className="text-xs text-slate-600 mt-1 truncate">
                  Channels: {item.physicsParam}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
