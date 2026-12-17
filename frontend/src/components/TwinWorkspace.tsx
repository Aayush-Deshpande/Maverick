import { useMemo, useState } from 'react';
import type { Reading, StateMessage } from '../api/state';
import { useEngineRuntime } from '../hooks/useEngineRuntime';
import { channelLabel, LabelsContext, useFetchLabels, useLabels } from '../utils/labels';
import { Activity, ArrowRight } from 'lucide-react';
import TwinStage from './TwinStage';
import { PanelInfoModal } from './PanelInfoModal';

type Props = {
  serverUrl: string;
  onNavigateToRuntime?: () => void;
};

const num = (v: number | null | undefined, digits = 2) =>
  v === null || v === undefined ? '-' : v.toFixed(digits);

export default function TwinWorkspace({ serverUrl, onNavigateToRuntime }: Props) {
  const runtime = useEngineRuntime(serverUrl);
  const labels = useFetchLabels(runtime.api);
  const [training, setTraining] = useState(true);

  return (
    <LabelsContext.Provider value={labels}>
      <div className="space-y-6">
        {/* 3D Engine Twin Viewport */}
        <TwinStage
          engineId={runtime.engineId ?? null}
          engines={runtime.engines ?? []}
          onSelectEngine={runtime.selectEngine}
          state={runtime.state}
          faults={runtime.faults}
          cylinders={runtime.profile?.cylinders ?? null}
          api={runtime.api}
          command={runtime.command}
          training={training}
          onTraining={setTraining}
          onNavigateToRuntime={onNavigateToRuntime}
        />

        {/* Live Multi-Physics Telemetry Section (Revealed when scrolling down) */}
        <section className="surface-panel rounded-sm p-4 sm:p-5 shadow-card" aria-label="Live Telemetry Bus">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-surface-border pb-3">
            <div>
              <div className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-success animate-pulse" />
                <h3 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-900">
                  Live 20 Hz Multi-Physics Telemetry Stream
                </h3>
                <PanelInfoModal
                  title="3D Twin Live Telemetry Bus & Physics Solution"
                  subtitle="20 Hz Differential Equation Engine & Virtual Sensor Bus"
                  description="Real-time multi-physics state estimation running in lockstep with the interactive 3D WebGL/Three.js engine model. Computes 1D thermodynamic differential equations for manifold intake, cylinder combustion, and thermal dissipation, updating visual heatmaps and component fault highlights."
                  formula={`Cylinder Thermal Balance: m_cyl · c_v · (dT_cyl/dt) = Q_combustion - Q_cooling - W_indicated
Cooling Heat Transfer: Q_cooling = h_air · A_fin · (T_cyl - T_amb)
Manifold Mass Flow: dm_air/dt = C_d · A_throttle · P_amb / √(R_air · T_amb) · Φ(P_map/P_amb)
Component Deformation: σ_vib = E · ε_strain(a_vib(t))`}
                  calculationSteps={[
                    { label: 'Kinematic Crankshaft Angle', detail: 'Tracks continuous angular position θ_crank and maps 4-stroke cycle phases.' },
                    { label: 'Thermodynamic ODE Integration', detail: 'Integrates thermal and pressure differential equations at 20 Hz.' },
                    { label: 'Virtual Sensor Synthesis', detail: 'Estimates internal temperatures and pressures at un-instrumented mechanical nodes.' },
                    { label: '3D Mesh Heatmap Mapping', detail: 'Interpolates component temperatures to drive dynamic shader vertex coloring in the Three.js viewport.' },
                  ]}
                  sensorInputs={['ENGINE_RPM', 'MAP', 'CHT_1..4', 'EGT_1..4', 'OIL_PRESS', 'OIL_TEMP', 'VIB_RMS']}
                  thresholds="Frame Rate: 20 Hz sync | Shader Update: 60 FPS interpolation"
                  provenance="Rotax 912 iSc 1D Lumped-Parameter ODE Model & Three.js WebGL Engine"
                />
              </div>
              <p className="mt-1 text-xs text-slate-500 font-mono">
                Real-time differential equation solutions for thermodynamic manifolds, combustion, and fluid dynamics.
                Injected faults directly alter physical engine parameters.
              </p>
            </div>

            {onNavigateToRuntime && (
              <button
                type="button"
                onClick={onNavigateToRuntime}
                className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-sm bg-accent px-3 py-1.5 text-xs font-mono font-medium text-white hover:bg-accent/90 transition-colors shadow-sm shrink-0 cursor-pointer"
              >
                <span>Full Engine Runtime & UKF Residuals</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            )}
          </div>

          <TelemetryGrid state={runtime.state} />
        </section>
      </div>
    </LabelsContext.Provider>
  );
}

function TelemetryGrid({ state }: { state: StateMessage | null | undefined }) {
  const labels = useLabels();
  const readings = useMemo(
    () => Object.entries(state?.readings ?? {}).sort(([a], [b]) => a.localeCompare(b)) as Array<[string, Reading]>,
    [state?.readings]
  );

  if (!readings.length) {
    return (
      <div className="py-8 text-center font-mono text-xs text-slate-500">
        Connecting to authoritative 20 Hz telemetry bus…
      </div>
    );
  }

  return (
    <div className="mt-4 space-y-4">
      {/* Primary Thermodynamic Gauges */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2.5">
        {readings.map(([name, r]) => {
          const isWarning = r.quality === 'SUSPECT' || r.quality === 'QUARANTINED';   // sensor not trusted
          return (
            <div
              key={name}
              className={`rounded-sm border p-2.5 font-mono transition-colors ${
                isWarning
                  ? 'border-warning/50 bg-warning/5 text-warning'
                  : 'border-surface-border bg-black/[0.02] text-slate-800'
              }`}
            >
              <div className="truncate text-[10px] uppercase tracking-wider text-slate-500" title={name}>
                {channelLabel(labels, name)}
              </div>
              <div className="mt-1 flex items-baseline justify-between">
                <span className="text-base font-semibold tabular-nums text-slate-900">
                  {num(r.value, r.value != null && r.value > 100 ? 0 : 2)}
                </span>
                <span className="text-[11px] text-slate-500">{r.unit}</span>
              </div>
              {r.quality && r.quality !== 'OK' && (
                <div className="mt-0.5 text-[9px] font-bold text-critical uppercase">{r.quality}</div>
              )}
            </div>
          );
        })}
      </div>

      {/* Physics Truth Proof Callout */}
      <div className="flex items-center justify-between rounded-sm border border-surface-border bg-surface-card px-3 py-2 text-xs font-mono text-slate-600">
        <span className="flex items-center gap-1.5">
          <Activity className="w-3.5 h-3.5 text-accent" />
          <span>Continuous Numerical Response: Watch temperatures (EGT/CHT) and manifold pressures react to injected faults in real time.</span>
        </span>
        <span className="text-[11px] text-slate-500 hidden sm:inline">SAMPLE RATE: 20 HZ</span>
      </div>
    </div>
  );
}
