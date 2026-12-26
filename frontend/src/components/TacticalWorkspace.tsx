/* Tactical GCS workspace (Phase 2): the operator, propulsion, maintenance, copilot and replay tabs, fed by the same
   /ws/v1 socket and store as the engine console and 3D twin, on the shared focus engine. Commands go to /api/v1. */
import { lazy, useCallback, useState } from 'react';
import { Brain, Cpu, History, Radio, User, WifiOff, Wrench } from 'lucide-react';
import { useEngineRuntime } from '../hooks/useEngineRuntime';
import { useTacticalState } from '../hooks/useTacticalState';
import type { ControlCommand } from '../types/telemetry';
import { PanelErrorBoundary } from './PanelErrorBoundary';
import { LabelsContext, useFetchLabels } from '../utils/labels';

const EngineControls = lazy(() => import('./EngineControls').then((m) => ({ default: m.EngineControls })));
const FaultMatrix = lazy(() => import('./FaultMatrix').then((m) => ({ default: m.FaultMatrix })));
const ReadingsPanel = lazy(() => import('./ReadingsPanel').then((m) => ({ default: m.ReadingsPanel })));
const CalculationsPanel = lazy(() => import('./CalculationsPanel').then((m) => ({ default: m.CalculationsPanel })));
const MissionReadinessCard = lazy(() => import('./MissionReadinessCard').then((m) => ({ default: m.MissionReadinessCard })));
const SubsystemHealthCard = lazy(() => import('./SubsystemHealthCard').then((m) => ({ default: m.SubsystemHealthCard })));
const UnifiedCopilot = lazy(() => import('./UnifiedCopilot').then((m) => ({ default: m.UnifiedCopilot })));
const MissionReplayScrubber = lazy(() => import('./MissionReplayScrubber').then((m) => ({ default: m.MissionReplayScrubber })));
const PropulsionEngineerPanel = lazy(() => import('./PropulsionEngineerPanel').then((m) => ({ default: m.PropulsionEngineerPanel })));
const MaintenanceDashboardPanel = lazy(() => import('./MaintenanceDashboardPanel').then((m) => ({ default: m.MaintenanceDashboardPanel })));

export type TacticalTab = 'OPERATOR' | 'PROPULSION' | 'MAINTENANCE' | 'AI_COPILOT' | 'MISSION_REPLAY';

const TABS: { id: TacticalTab; label: string; icon: JSX.Element }[] = [
  { id: 'OPERATOR', label: 'Operator Flight Deck', icon: <User className="w-3.5 h-3.5" /> },
  { id: 'PROPULSION', label: 'Propulsion Engineer', icon: <Cpu className="w-3.5 h-3.5" /> },
  { id: 'MAINTENANCE', label: 'Maintenance & CBM', icon: <Wrench className="w-3.5 h-3.5" /> },
  { id: 'AI_COPILOT', label: 'Tactical AI Copilot', icon: <Brain className="w-3.5 h-3.5" /> },
  { id: 'MISSION_REPLAY', label: 'Mission Replay', icon: <History className="w-3.5 h-3.5" /> },
];

interface Props {
  serverUrl: string;
  activeTab: TacticalTab;
  onTab: (tab: TacticalTab) => void;
  onConfigure: () => void;
}

export default function TacticalWorkspace({ serverUrl, activeTab, onTab, onConfigure }: Props) {
  const runtime = useEngineRuntime(serverUrl);                       // the one /ws/v1 socket for this workspace
  const { state, engineId, isConnected, config } = useTacticalState(serverUrl, runtime.engineId);
  const [cmdError, setCmdError] = useState('');
  const { command } = runtime;
  const labels = useFetchLabels(runtime.api);

  /** A Tactical control as the same /api/v1 call the engine console makes; a rejection is shown, never swallowed. */
  const sendCommand = useCallback(async (cmd: ControlCommand) => {
    try {
      setCmdError('');
      switch (cmd.action) {
        case 'SET_FAULT':
          if (!cmd.fault_code) throw new Error('No fault selected');
          await command('/faults', 'POST', { fault_id: cmd.fault_code, cylinder: cmd.cylinder ?? null,
            channel: cmd.channel ?? null, severity: cmd.severity ?? null, ramp_s: cmd.ramp_duration_sec ?? null, source: 'gcs' });
          break;
        case 'CLEAR_FAULT': await command('/faults', 'DELETE'); break;
        case 'SET_THROTTLE': await command('/levers', 'POST', { throttle_pct: cmd.throttle }); break;
        case 'SET_ALTITUDE': await command('/levers', 'POST', { altitude_ft: cmd.altitude_ft }); break;
        case 'SET_OAT': await command('/levers', 'POST', { oat_c: cmd.oat_c }); break;
        case 'START_ENGINE': await command('/engine', 'POST', { command: 'START' }); break;
        case 'STOP_ENGINE': await command('/engine', 'POST', { command: 'STOP' }); break;
        default: throw new Error(`${cmd.action} is not a GCS command`);
      }
    } catch (cause) {
      setCmdError(cause instanceof Error ? cause.message : 'Command failed');
    }
  }, [command]);

  const missionCommand = useCallback(async (action: 'START' | 'ABORT', missionId?: string) => {
    try {
      setCmdError('');
      await command('/mission', 'POST', action === 'START' ? { action, mission_id: missionId } : { action });
    } catch (cause) {
      setCmdError(cause instanceof Error ? cause.message : 'Mission command failed');
    }
  }, [command]);

  return (
    <LabelsContext.Provider value={labels}>
      {!isConnected && (
        <div className="surface-panel surface-panel-critical p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-sm bg-critical-dim flex items-center justify-center text-critical shrink-0">
              <WifiOff className="w-5 h-5" />
            </div>
            <div>
              <h4 className="text-xs font-semibold text-critical font-mono">Telemetry Datalink Disconnected</h4>
              <p className="text-xs text-slate-400 mt-0.5 font-mono">
                Awaiting the engine state stream from <span className="font-medium text-slate-200">{serverUrl}</span>
                {runtime.error ? ` (${runtime.error})` : ''}
              </p>
            </div>
          </div>
          <button onClick={onConfigure}
            className="px-3.5 py-1.5 rounded-sm bg-critical-dim text-critical text-xs font-medium hover:bg-critical-dim/70 border border-critical-muted transition-colors font-mono self-end sm:self-auto">
            Configure host link
          </button>
        </div>
      )}

      <div className="flex items-center justify-between border-b border-surface-border pb-2 flex-wrap gap-2">
        <div className="flex items-center gap-1 p-1 rounded-sm bg-surface-card border border-surface-border overflow-x-auto max-w-full font-mono text-xs">
          {TABS.map((tab) => (
            <button key={tab.id} onClick={() => onTab(tab.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-sm text-xs font-medium transition-all duration-150 active:scale-95 whitespace-nowrap cursor-pointer ${
                activeTab === tab.id ? 'bg-accent text-white shadow-sm font-semibold' : 'text-slate-400 hover:text-white hover:bg-white/5'}`}>
              {tab.icon}
              <span>{tab.label}</span>
            </button>
          ))}
        </div>
        <div className="flex items-center gap-2 text-xs font-mono text-slate-400">
          <Radio className="w-3.5 h-3.5 text-accent animate-pulse" />
          <span>{runtime.profile?.display_name ?? engineId ?? 'NO ENGINE'}</span>
        </div>
      </div>

      {cmdError && (
        <div role="alert" className="surface-panel border-warning/50 p-3 text-xs font-mono text-warning flex items-center justify-between gap-3">
          <span>Command rejected: {cmdError}</span>
          <button onClick={() => setCmdError('')} className="text-slate-400 hover:text-white">Dismiss</button>
        </div>
      )}

      {!state ? (
        <div className="surface-panel p-8 text-center text-xs font-mono text-slate-400">
          NO DATA: waiting for the first state message of the focus engine
        </div>
      ) : (
        <>
          {activeTab === 'OPERATOR' && (
            <div className="space-y-4 animate-fade-in">
              <fieldset disabled={runtime.state?.link != null} className="min-w-0 grid grid-cols-1 lg:grid-cols-2 gap-4 disabled:opacity-60">
                <PanelErrorBoundary label="Engine controls">
                  <EngineControls state={state} onCommand={sendCommand} serverUrl={serverUrl}
                    mission={runtime.state?.mission ?? null} onMission={missionCommand}
                    leverRanges={config?.lever_ranges ?? null} />
                </PanelErrorBoundary>
                <PanelErrorBoundary label="Fault matrix">
                  <FaultMatrix state={state} onCommand={sendCommand} serverUrl={serverUrl} />
                </PanelErrorBoundary>
              </fieldset>
              <PanelErrorBoundary label="Live readings">
                <ReadingsPanel state={state} serverUrl={serverUrl} />
              </PanelErrorBoundary>
              <PanelErrorBoundary label="Detection logic">
                <CalculationsPanel state={state} />
              </PanelErrorBoundary>
              <PanelErrorBoundary label="Mission readiness">
                <MissionReadinessCard state={state} />
              </PanelErrorBoundary>
              <PanelErrorBoundary label="Subsystem health">
                <SubsystemHealthCard state={state} />
              </PanelErrorBoundary>
            </div>
          )}
          {activeTab === 'PROPULSION' && (
            <div className="animate-fade-in">
              <PanelErrorBoundary label="Propulsion engineer console">
                <PropulsionEngineerPanel state={state} serverUrl={serverUrl} />
              </PanelErrorBoundary>
            </div>
          )}
          {activeTab === 'MAINTENANCE' && (
            <div className="animate-fade-in">
              <PanelErrorBoundary label="Maintenance dashboard">
                <MaintenanceDashboardPanel state={state} serverUrl={serverUrl} />
              </PanelErrorBoundary>
            </div>
          )}
          {activeTab === 'AI_COPILOT' && (
            <div className="animate-fade-in">
              <PanelErrorBoundary label="Tactical AI copilot">
                <UnifiedCopilot state={state} serverUrl={serverUrl} />
              </PanelErrorBoundary>
            </div>
          )}
        </>
      )}
      {activeTab === 'MISSION_REPLAY' && (
        <div className="animate-fade-in">
          <PanelErrorBoundary label="Mission replay">
            <MissionReplayScrubber serverUrl={serverUrl} />
          </PanelErrorBoundary>
        </div>
      )}
    </LabelsContext.Provider>
  );
}
