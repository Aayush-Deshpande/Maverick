import { useState, useEffect, lazy, Suspense } from 'react';
import { useEngineStore } from './store/engineStore';
import { useServerUrl } from './hooks/useServerUrl';
import { useTacticalState } from './hooks/useTacticalState';
import { Header } from './components/Header';
import { LandingPage } from './components/landing/LandingPage';
import InfoTooltip from './components/InfoTooltip';
import LiveLinkBar from './components/LiveLinkBar';

// Lazy-load non-landing dashboards and consoles to ensure initial landing page bundle is ultralight
const TacticalWorkspace = lazy(() => import('./components/TacticalWorkspace'));
const TwinWorkspace = lazy(() => import('./components/TwinWorkspace'));
const EngineRuntimeConsole = lazy(() => import('./components/EngineRuntimeConsole').then((m) => ({ default: m.EngineRuntimeConsole })));
const ConnectionModal = lazy(() => import('./components/ConnectionModal').then((m) => ({ default: m.ConnectionModal })));
const RuntimeGuideModal = lazy(() => import('./components/RuntimeGuideModal').then((m) => ({ default: m.RuntimeGuideModal })));

const TacticalLoaderFallback = () => (
  // a full screen tall, so the footer is not seen first and then pushed away when the workspace arrives
  <div className="surface-panel min-h-screen p-8 flex items-start justify-center gap-3 font-mono text-xs text-slate-400">
    <div className="w-2.5 h-2.5 rounded-full bg-accent animate-ping" />
    <span>SUBSYSTEM INITIALIZATION IN PROGRESS // DRDO PS-26054</span>
  </div>
);
import { GCSRole } from './types/telemetry';
import type { TacticalTab } from './components/TacticalWorkspace';
import { Shield, Play, ArrowUpRight } from 'lucide-react';

export function App() {
  const [workspace, setWorkspace] = useState<'landing' | 'runtime' | 'twin' | 'tactical'>(() => {
    try {
      const p = new URLSearchParams(window.location.search).get('workspace');
      if (p === 'twin' || p === 'runtime' || p === 'tactical' || p === 'landing') return p;
      if (p === 'legacy') return 'tactical';
      const h = window.location.hash.replace('#', '');
      if (h === 'twin' || h === 'runtime' || h === 'tactical' || h === 'landing') return h;
      if (h === 'legacy') return 'tactical';
    } catch { /* no URL params (e.g. sandboxed frame): start on the landing page */ }
    return 'landing';
  });

  useEffect(() => { window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior }); }, [workspace]);

  // The address bar follows the workspace, so a refresh keeps the screen and Back/Forward move between screens
  useEffect(() => {
    try {
      const url = new URL(window.location.href);
      const current = url.searchParams.get('workspace');
      if (current === workspace) return;
      url.searchParams.set('workspace', workspace);
      url.hash = '';
      if (current) window.history.pushState({ workspace }, '', url);
      else window.history.replaceState({ workspace }, '', url);           // first load: no extra Back step
    } catch { /* sandboxed frame without history: the screen still switches */ }
  }, [workspace]);
  useEffect(() => {
    const onPop = () => {
      const p = new URLSearchParams(window.location.search).get('workspace');
      if (p === 'twin' || p === 'runtime' || p === 'tactical' || p === 'landing') setWorkspace(p);
    };
    window.addEventListener('popstate', onPop);
    return () => window.removeEventListener('popstate', onPop);
  }, []);

  // One backend URL for every workspace; each workspace runs the one /ws/v1 socket, the header reads the same store
  const { serverUrl, setServerUrl, onFallback } = useServerUrl();
  const commonSimulation = useEngineStore((st) => st.commonSimulation);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const { state, isConnected, dataAgeMs, rateHz } = useTacticalState(serverUrl);

  const [isGuideOpen, setIsGuideOpen] = useState(false);
  const [activeRole, setActiveRole] = useState<GCSRole>('OPERATOR');
  const [activeTab, setActiveTab] = useState<TacticalTab>('OPERATOR');

  // The role is a client-side view setting; it is never sent to the server (audit #42, M0-09).
  const handleSelectRole = (role: GCSRole) => {
    setActiveRole(role);
    if (role === 'OPERATOR') setActiveTab('OPERATOR');
    else if (role === 'PROPULSION_ENGINEER') setActiveTab('PROPULSION');
    else if (role === 'MAINTENANCE_CREW') setActiveTab('MAINTENANCE');
  };

  const handleTabClick = (tabId: typeof activeTab) => {
    setActiveTab(tabId);
    if (tabId === 'OPERATOR') {
      setActiveRole('OPERATOR');
    } else if (tabId === 'PROPULSION') {
      setActiveRole('PROPULSION_ENGINEER');
    } else if (tabId === 'MAINTENANCE') {
      setActiveRole('MAINTENANCE_CREW');
    }
  };


  if (workspace === 'landing') {
    return <LandingPage serverUrl={serverUrl} onLaunchConsole={(target) => setWorkspace(target === 'legacy' ? 'tactical' : (target || 'runtime'))} />;
  }

  return (
    <div className="workspace-shell min-h-screen bg-background text-[#101b20] flex flex-col selection:bg-accent selection:text-white">
      <Header
        state={state}
        isConnected={isConnected}
        dataAgeMs={dataAgeMs}
        rateHz={rateHz}
        activeRole={activeRole}
        onSelectRole={handleSelectRole}
        onOpenSettings={() => setIsModalOpen(true)}
        runtimeMode={workspace !== 'tactical'}
        showRoleSelector={false}
        onGoLanding={() => setWorkspace('landing')}
        onOpenGuide={() => setIsGuideOpen(true)}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto p-3 sm:p-4 md:p-6 space-y-4">
        {onFallback && (
          <p role="status" className="surface-panel px-3 py-2 text-sm text-slate-400">
            The main server is not answering, so you are on the backup server. The simulation started again and may run slower.
          </p>
        )}
        {commonSimulation && (
          <p role="status" className="surface-panel px-3 py-2 text-sm text-slate-400">
            Many people are here right now, so you share this engine with other visitors. Their faults and settings show up on your screen too.
          </p>
        )}
        <div className="flex items-center justify-between gap-3 flex-wrap">
          <div className="text-xs uppercase tracking-[0.18em] text-[#68757a] font-mono flex items-center gap-2">
            <span className="w-1.5 h-1.5 rounded-full bg-accent" />
            <span>ANUMAAN · GCS WORKSPACE</span>
            <InfoTooltip
              title="Workspace Modes"
              content="Switch between workspaces: Overview (editorial presentation), Engine Runtime (20 Hz live simulation across 5 engines), 3D Twin (keyboard-driven 3D engine CAD), or Tactical GCS (operator flight deck)."
              width={280}
            />
          </div>
          <div className="flex rounded-sm border border-surface-border bg-surface-card p-0.5 text-xs font-mono max-w-full overflow-x-auto no-scrollbar">
            <button
              onClick={() => setWorkspace('landing')}
              className="rounded-sm px-2.5 py-1 text-slate-400 hover:text-white active:scale-95 transition-all duration-150 flex items-center gap-1 shrink-0 whitespace-nowrap cursor-pointer"
              title="Return to Platform Overview"
            >
              <span className="text-xs">&larr;</span> Overview
            </button>
            <button
              onClick={() => setWorkspace('runtime')}
              aria-current={workspace === 'runtime' ? 'page' : undefined}
              className={`rounded-sm px-2.5 sm:px-3 py-1 transition-all duration-150 active:scale-95 shrink-0 whitespace-nowrap cursor-pointer ${
                workspace === 'runtime'
                  ? 'bg-accent text-white font-medium shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-surface-card-hover'
              }`}
            >
              Engine runtime
            </button>
            <button
              onClick={() => setWorkspace('twin')}
              aria-current={workspace === 'twin' ? 'page' : undefined}
              className={`rounded-sm px-2.5 sm:px-3 py-1 transition-all duration-150 active:scale-95 shrink-0 whitespace-nowrap cursor-pointer ${
                workspace === 'twin'
                  ? 'bg-accent text-white font-medium shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-surface-card-hover'
              }`}
            >
              3D twin
            </button>
            <button
              onClick={() => setWorkspace('tactical')}
              aria-current={workspace === 'tactical' ? 'page' : undefined}
              className={`rounded-sm px-2.5 sm:px-3 py-1 transition-all duration-150 active:scale-95 shrink-0 whitespace-nowrap cursor-pointer ${
                workspace === 'tactical'
                  ? 'bg-accent text-white font-medium shadow-sm'
                  : 'text-slate-400 hover:text-white hover:bg-surface-card-hover'
              }`}
            >
              Tactical GCS
            </button>
          </div>
        </div>

        <LiveLinkBar />
        <Suspense fallback={<TacticalLoaderFallback />}>
        {workspace === 'runtime' ? (
          <EngineRuntimeConsole serverUrl={serverUrl} />
        ) : workspace === 'twin' ? (
          // The 3D twin tab is only the engine (keyboard-driven): same store, same fault API, highlights from
          // state.highlights and the component manifests, so console, twin and GCS always agree.
          <TwinWorkspace serverUrl={serverUrl} onNavigateToRuntime={() => setWorkspace('runtime')} />
        ) : (
          <TacticalWorkspace serverUrl={serverUrl} activeTab={activeTab} onTab={handleTabClick}
            onConfigure={() => setIsModalOpen(true)} />
        )}
        </Suspense>
      </main>

      {workspace === 'tactical' ? <footer className="bg-surface/80 border-t border-surface-border py-3 px-4 mt-auto">
        <div className="max-w-7xl mx-auto flex flex-col gap-2.5 text-xs text-slate-500">
          <div className="flex items-center justify-between pb-2 border-b border-surface-border/50">
            <a
              href="https://youtu.be/L97JAlS9Z7c"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 text-red-500 hover:text-red-400 font-mono text-xs font-semibold transition-colors"
            >
              <span className="inline-flex items-center justify-center w-4 h-4 rounded-full bg-red-600 text-white"><Play size={9} fill="currentColor" /></span>
              <span>Watch Demonstration Video: ANUMAAN System Walkthrough (YouTube)</span>
              <ArrowUpRight size={12} />
            </a>
          </div>
          <div className="flex flex-col sm:flex-row items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <Shield className="w-3.5 h-3.5" />
              <span>DRDO / iDEX PS-26054 · MALE UAV propulsion digital twin</span>
            </div>
            <div>
              <span>
                Active Role: <span className="text-accent font-medium">{activeRole}</span>
              </span>
              <span className="mx-2 text-slate-700">·</span>
              <span>
                Engine: <span className="text-slate-300 font-medium">{state?.engine_id ?? 'NO DATA'}</span>
              </span>
            </div>
          </div>
        </div>
      </footer> : <footer className="bg-surface/80 border-t border-surface-border py-3 px-4 mt-auto text-xs text-slate-500">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2.5">
          <a
            href="https://youtu.be/L97JAlS9Z7c"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 text-red-500 hover:text-red-400 font-mono text-xs font-semibold transition-colors order-first"
          >
            <span className="inline-flex items-center justify-center w-4 h-4 rounded-full bg-red-600 text-white"><Play size={9} fill="currentColor" /></span>
            <span>Watch Demonstration Video: ANUMAAN Walkthrough (YouTube)</span>
            <ArrowUpRight size={12} />
          </a>
          <span>DRDO / iDEX PS-26054 · Simulation-backed multi-engine condition monitoring demonstrator</span>
        </div>
      </footer>}

      <Suspense fallback={null}>
        <ConnectionModal
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          serverUrl={serverUrl}
          onSave={setServerUrl}
          isConnected={isConnected}
        />
        {isGuideOpen && (
          <RuntimeGuideModal
            open={isGuideOpen}
            onClose={() => setIsGuideOpen(false)}
          />
        )}
      </Suspense>
    </div>
  );
}

export default App;

