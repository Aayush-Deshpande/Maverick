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
  score: number;
  physicsParam: string;
  icon: React.ReactNode;
}

export const SubsystemHealthCard: React.FC<SubsystemHealthCardProps> = ({ state }) => {
  const sub = state.analytics.subsystem_health || {
    propulsion: 1.0,
    fuel_system: 1.0,
    electrical: 1.0,
    thermal: 1.0,
    mechanical: 1.0,
  };

  const subValues = Object.values(sub).filter((v): v is number => typeof v === 'number' && Number.isFinite(v));
  const computedHealth = subValues.length > 0 ? subValues.reduce((a, b) => a + b, 0) / subValues.length : null;
  const overallHealth = state.analytics.health_index ?? computedHealth;
  const isFaulted = isDiagnosed(state.analytics);

  const subsystems: SubsystemItem[] = [
    {
      id: 'propulsion',
      name: 'Propulsion Core',
      sublabel: 'Crankshaft & Combustion',
      physicsParam: 'RPM & MAP Balance',
      score: sub.propulsion,
      icon: <Cog className="w-4 h-4" />,
    },
    {
      id: 'fuel_system',
      name: 'Fuel Injection',
      sublabel: 'Dual Injection Lanes & Rail',
      physicsParam: 'Fuel Flow & Rail Pressure',
      score: sub.fuel_system,
      icon: <Fuel className="w-4 h-4" />,
    },
    {
      id: 'electrical',
      name: 'Electrical & FADEC',
      sublabel: 'Alternator & Dual ECU',
      physicsParam: 'Bus Voltage & Lane Skew',
      score: sub.electrical,
      icon: <Zap className="w-4 h-4" />,
    },
    {
      id: 'thermal',
      name: 'Thermal & Cooling',
      sublabel: 'CHT Heads & Oil Cooling',
      physicsParam: 'CHT 1-4 & Oil Temperature',
      score: sub.thermal,
      icon: <Flame className="w-4 h-4" />,
    },
    {
      id: 'mechanical',
      name: 'Drivetrain & Gearbox',
      sublabel: 'Reduction Gear & Clutch',
      physicsParam: 'Vibration RMS Harmonics',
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

  const getBarColor = (val: number) => {
    if (val < 0.5) return 'bg-critical';
    if (val < 0.8) return 'bg-warning';
    return 'bg-success';
  };

  const getStatusText = (val: number) => {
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
                formula={`Subsystem Score: H_sub = 1.0 - max(0, min(1.0, Σ w_j · |z_j| / z_crit))
Overall Health: H_engine = Σ (W_sub · H_sub) / Σ W_sub

Subsystem Weight Distribution:
  Propulsion: 0.25      Fuel System: 0.20
  Thermal & Cooling: 0.25   Electrical & FADEC: 0.15
  Mechanical & Gearbox: 0.15

Fault Impact Coupling: H_eff = H_engine · (1 - 0.20 · I_diagnosed_fault)`}
                calculationSteps={[
                  { label: 'Subsystem Partition', detail: 'Maps 14 telemetry channels into their 5 respective functional engine subsystems.' },
                  { label: 'Z-Score Penalty', detail: 'Applies monotonic penalty scaling based on normalized residual magnitude.' },
                  { label: 'Component Weighting', detail: 'Weights critical flight subsystems (Propulsion and Thermal: 25% each) higher than auxiliary circuits.' },
                  { label: 'Composite Health Index', detail: 'Yields the single unified health index reflected across the GCS master header and mission readiness gate.' },
                ]}
                sensorInputs={['RPM', 'MAP', 'Fuel Rail P', 'Fuel Flow', 'Bus Voltage', 'CHT 1..4', 'Oil P/T', 'Vib RMS']}
                thresholds="Nominal: ≥ 90% | Caution / Degraded: 75%–89% | Critical / Maintenance Required: < 75%"
                provenance="Rotax Maintenance Manual (ATA Chapters 24, 72, 73, 74, 79) & DRDO PS-26054"
              />
            </div>
            <p className="text-xs text-slate-500">Physics residuals &amp; anomaly autoencoder coupling</p>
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
          const pct = Math.max(0, Math.min(100, Math.round(item.score * 100)));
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
                  <span className="font-semibold font-mono text-white">{pct}%</span>
                </div>

                <div className="w-full bg-black/20 h-1.5 rounded-full overflow-hidden">
                  <div
                    className={`h-full rounded-full transition-all duration-300 ${getBarColor(item.score)}`}
                    style={{ width: `${pct}%` }}
                  />
                </div>

                <div className="text-xs text-slate-600 mt-1 truncate">
                  Coupled: {item.physicsParam}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
