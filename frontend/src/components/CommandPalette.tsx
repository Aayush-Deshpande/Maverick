import React, { useState, useEffect, useRef, useMemo } from 'react';
import {
  Search,
  Cpu,
  Eye,
  AlertTriangle,
  Sliders,
  RotateCcw,
  Radio,
  QrCode,
  X,
  CornerDownLeft,
  Flame,
} from 'lucide-react';

export interface CommandItem {
  id: string;
  category: 'Engines' | '3D Views' | 'Faults' | 'Controls' | 'Avionics' | 'Sorties' | 'Tools';
  title: string;
  subtitle: string;
  badge?: string;
  icon: React.ReactNode;
  action: () => void;
}

export interface PaletteEngine {
  engine_id: string;
  display_name?: string;
  manufacturer?: string;
  induction?: string;
  fuel_system?: string;
  cylinders?: number;
}

/** Registry fault as GET /api/v1/faults?engine= lists it (only the faults that apply to the selected engine). */
export interface PaletteFault {
  id: string;
  name: string;
  description?: string;
  scope?: 'ENGINE' | 'CYLINDER' | 'CHANNEL';
}

interface Props {
  isOpen: boolean;
  engines: PaletteEngine[];
  faults?: PaletteFault[];
  onClose: () => void;
  selectedEngineId: string | null;
  onSelectEngine: (engineId: string) => void;
  onSelectViewMode: (mode: 'solid' | 'glass' | 'thermal' | 'ghost') => void;
  onOpenCanInspector: () => void;
  onOpenConnectionModal: () => void;
  onToggleVoice: () => void;
  onInjectFault?: (faultId: string, severity?: number) => void;
  onClearFaults?: () => void;
  onSetThrottle?: (pct: number) => void;
  onEngineCommand?: (cmd: 'START' | 'STOP' | 'RESET') => void;
}

export default function CommandPalette({
  isOpen,
  engines,
  faults = [],
  onClose,
  selectedEngineId,
  onSelectEngine,
  onSelectViewMode,
  onOpenCanInspector,
  onOpenConnectionModal,
  onInjectFault,
  onClearFaults,
  onSetThrottle,
  onEngineCommand,
}: Props) {
  const [query, setQuery] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);

  // focus goes back where it was when the palette closes (or to the palette button when Ctrl+K came from nowhere),
  // so a keyboard user is never left on the page body after Escape
  const returnFocus = useRef<HTMLElement | null>(null);
  const wasOpen = useRef(false);
  useEffect(() => {
    if (isOpen) {
      wasOpen.current = true;
      const active = document.activeElement;
      returnFocus.current = active instanceof HTMLElement && active !== document.body ? active : null;
      setQuery('');
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 50);
      return;
    }
    if (!wasOpen.current) return;                       // first render, closed: nothing to hand back
    wasOpen.current = false;
    const back = returnFocus.current?.isConnected ? returnFocus.current
      : document.querySelector<HTMLElement>('[data-command-palette-trigger]');
    returnFocus.current = null;
    back?.focus();
  }, [isOpen]);

  const commands = useMemo<CommandItem[]>(() => {
    return [
      // 1. Powerplants: the engines the backend runs (GET /api/v1/engines), never a list written here
      ...engines.map((e): CommandItem => ({
        id: `engine-${e.engine_id}`,
        category: 'Engines',
        title: e.display_name ?? e.engine_id,
        subtitle: [e.manufacturer, e.induction, e.fuel_system, e.cylinders ? `${e.cylinders} cylinders` : null]
          .filter(Boolean).join(' · '),
        badge: selectedEngineId === e.engine_id ? 'ACTIVE' : undefined,
        icon: <Cpu className="w-4 h-4 text-emerald-700" />,
        action: () => { onSelectEngine(e.engine_id); onClose(); },
      })),

      // 2. 3D Render Modes
      {
        id: 'view-solid',
        category: '3D Views',
        title: 'Solid CAD Surface',
        subtitle: 'Certified engineering CAD geometry with baked ambient occlusion',
        badge: 'SOLID',
        icon: <Eye className="w-4 h-4 text-slate-700" />,
        action: () => { onSelectViewMode('solid'); onClose(); },
      },
      {
        id: 'view-glass',
        category: '3D Views',
        title: 'X-Ray Internal View',
        subtitle: 'Physical transmission casing revealing reciprocating pistons & valves',
        badge: 'X-RAY',
        icon: <Eye className="w-4 h-4 text-cyan-700" />,
        action: () => { onSelectViewMode('glass'); onClose(); },
      },
      {
        id: 'view-thermal',
        category: '3D Views',
        title: 'Thermal Pyrometry Heatmap',
        subtitle: 'Live Planck blackbody incandescence pyrometry (CHT 50-140°C, EGT 400-950°C)',
        badge: 'THERMAL',
        icon: <Flame className="w-4 h-4 text-accent" />,
        action: () => { onSelectViewMode('thermal'); onClose(); },
      },
      {
        id: 'view-ghost',
        category: '3D Views',
        title: 'Wireframe Structural Overlay',
        subtitle: 'Holographic reference model for structural inspection and anomaly comparison',
        badge: 'WIREFRAME',
        icon: <Eye className="w-4 h-4 text-indigo-700" />,
        action: () => { onSelectViewMode('ghost'); onClose(); },
      },

      // 3. Engine Controls & Levers
      {
        id: 'ctrl-takeoff',
        category: 'Controls',
        title: 'Throttle 100%',
        subtitle: 'Advance power lever to maximum rated climb throttle',
        badge: '100%',
        icon: <Sliders className="w-4 h-4 text-emerald-700" />,
        action: () => { onSetThrottle?.(100); onClose(); },
      },
      {
        id: 'ctrl-cruise',
        category: 'Controls',
        title: 'Throttle 75%',
        subtitle: 'Set power lever to standard long-endurance cruise setting',
        badge: '75%',
        icon: <Sliders className="w-4 h-4 text-emerald-700" />,
        action: () => { onSetThrottle?.(75); onClose(); },
      },
      {
        id: 'ctrl-idle',
        category: 'Controls',
        title: 'Throttle 20%',
        subtitle: 'Retard throttle to minimum flight descent stop',
        badge: 'IDLE',
        icon: <Sliders className="w-4 h-4 text-slate-700" />,
        action: () => { onSetThrottle?.(20); onClose(); },
      },
      {
        id: 'ctrl-reset-engine',
        category: 'Controls',
        title: 'Reset & Restart Engine',
        subtitle: 'Acknowledge alert latches and reset simulation state',
        icon: <RotateCcw className="w-4 h-4 text-slate-700" />,
        action: () => { onEngineCommand?.('RESET'); onClose(); },
      },

      // 4. Fault Scenarios
      // engine-wide registry faults of this engine (cylinder and channel faults need a target: use the fault panel);
      // severity and ramp are the registry defaults
      ...faults.filter((f) => (f.scope ?? 'ENGINE') === 'ENGINE').map((f): CommandItem => ({
        id: `fault-${f.id}`,
        category: 'Faults',
        title: f.name,
        subtitle: f.description ?? '',
        badge: f.id,
        icon: <AlertTriangle className="w-4 h-4 text-accent" />,
        action: () => { onInjectFault?.(f.id); onClose(); },
      })),
      {
        id: 'fault-clear-all',
        category: 'Faults',
        title: 'Clear All Active Faults',
        subtitle: 'Reset injected perturbations and return all physical subsystems to nominal',
        icon: <RotateCcw className="w-4 h-4 text-emerald-700" />,
        action: () => { onClearFaults?.(); onClose(); },
      },

      // 5. Avionics & Connectivity
      {
        id: 'av-open-can',
        category: 'Avionics',
        title: 'Open Avionics CAN Bus & FADEC Hub',
        subtitle: 'Inspect live 20 Hz SAE J1939 telemetry stream and test security IDS',
        icon: <Radio className="w-4 h-4 text-cyan-800" />,
        action: () => { onOpenCanInspector(); onClose(); },
      },
      {
        id: 'av-switch-can',
        category: 'Avionics',
        title: 'Telemetry Source: Switch to CAN Bus Link',
        subtitle: 'Route telemetry through 29-bit J1939 DBC quantization and sequence counters',
        icon: <Radio className="w-4 h-4 text-accent" />,
        action: () => { onOpenCanInspector(); onClose(); },
      },
      {
        id: 'tool-qr',
        category: 'Tools',
        title: 'Mobile Cockpit Pairing (QR Code)',
        subtitle: 'Pair smartphone or tablet as secondary tactical flight deck over Wi-Fi',
        icon: <QrCode className="w-4 h-4 text-slate-700" />,
        action: () => { onOpenConnectionModal(); onClose(); },
      },
    ];
  }, [selectedEngineId, onSelectEngine, onSelectViewMode, onOpenCanInspector, onOpenConnectionModal, onInjectFault, onClearFaults, onSetThrottle, onEngineCommand, onClose, faults, engines]);

  const filteredCommands = useMemo(() => {
    if (!query.trim()) return commands;
    const q = query.toLowerCase().trim();
    return commands.filter(
      (c) =>
        c.title.toLowerCase().includes(q) ||
        c.subtitle.toLowerCase().includes(q) ||
        c.category.toLowerCase().includes(q) ||
        (c.badge && c.badge.toLowerCase().includes(q))
    );
  }, [commands, query]);

  useEffect(() => {
    setSelectedIndex(0);
  }, [query]);

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      onClose();
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev + 1) % Math.max(1, filteredCommands.length));
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex((prev) => (prev - 1 + filteredCommands.length) % Math.max(1, filteredCommands.length));
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (filteredCommands[selectedIndex]) {
        filteredCommands[selectedIndex].action();
      }
    }
  };

  if (!isOpen) return null;

  return (
    <div
      id="command-palette-backdrop"
      className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-black/60 backdrop-blur-sm animate-fade-in font-sans"
      onClick={onClose}
    >
      <div
        className="surface-panel w-full max-w-xl overflow-hidden rounded-sm border border-surface-border-strong text-slate-800 bg-[#f7f6f0] shadow-card-lg flex flex-col"
        role="dialog"
        aria-modal="true"
        aria-label="Command palette"
        onClick={(e) => e.stopPropagation()}
        onKeyDown={handleKeyDown}
      >
        {/* Search Input Bar */}
        <div className="flex items-center px-4 py-3 border-b border-surface-border bg-black/[0.02]">
          <Search className="w-4 h-4 text-slate-500 mr-2.5 shrink-0" />
          <input
            ref={inputRef}
            type="text"
            aria-label="Command search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Type a command or search (engines, views, faults, throttle)..."
            className="w-full bg-transparent text-sm text-slate-900 placeholder:text-slate-500 focus:outline-none font-sans"
          />
          {query ? (
            <button
              onClick={() => setQuery('')}
              aria-label="Clear search"
              className="p-1 rounded-sm text-slate-400 hover:text-slate-800 transition-colors"
            >
              <X className="w-4 h-4" />
            </button>
          ) : (
            <kbd className="hidden sm:inline-block px-1.5 py-0.5 text-[10px] text-slate-600 rounded-sm border border-surface-border bg-white font-mono shadow-xs">
              ESC
            </kbd>
          )}
        </div>

        {/* Command List */}
        <div className="max-h-[55vh] overflow-y-auto p-2 space-y-1">
          {filteredCommands.length > 0 ? (
            filteredCommands.map((item, idx) => {
              const isSelected = idx === selectedIndex;
              return (
                <div
                  key={item.id}
                  onClick={() => item.action()}
                  onMouseEnter={() => setSelectedIndex(idx)}
                  className={`flex items-center justify-between px-3 py-2 rounded-sm cursor-pointer transition-colors ${
                    isSelected
                      ? 'bg-black/[0.07] border-l-2 border-accent text-slate-950 font-medium'
                      : 'text-slate-800 hover:bg-black/[0.03]'
                  }`}
                >
                  <div className="flex items-center gap-3 min-w-0">
                    <div className="w-7 h-7 rounded-sm bg-white border border-surface-border flex items-center justify-center shrink-0 shadow-xs">
                      {item.icon}
                    </div>
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-slate-900 truncate">{item.title}</span>
                        {item.badge && (
                          <span
                            className={`px-1.5 py-0.2 rounded-sm text-[10px] font-mono font-medium ${
                              item.badge === 'ACTIVE'
                                ? 'bg-emerald-100 text-emerald-800 border border-emerald-300'
                                : 'bg-black/5 text-slate-700 border border-surface-border'
                            }`}
                          >
                            {item.badge}
                          </span>
                        )}
                      </div>
                      <div className="text-[11px] text-slate-600 truncate mt-0.5">{item.subtitle}</div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2 shrink-0 ml-3">
                    <span className="text-[10px] font-mono text-slate-500 uppercase tracking-wider">{item.category}</span>
                    {isSelected && <CornerDownLeft className="w-3.5 h-3.5 text-accent" />}
                  </div>
                </div>
              );
            })
          ) : (
            <div className="py-10 text-center text-slate-500 text-xs font-mono">
              No matching commands found for &quot;{query}&quot;
            </div>
          )}
        </div>

        {/* Footer shortcuts */}
        <div className="flex items-center justify-between px-4 py-2.5 border-t border-surface-border bg-black/[0.02] text-[11px] text-slate-600 font-mono">
          <div className="flex items-center gap-3">
            <span>
              <kbd className="px-1.5 py-0.5 rounded-sm border border-surface-border bg-white text-[10px] shadow-xs mr-1">↑</kbd>
              <kbd className="px-1.5 py-0.5 rounded-sm border border-surface-border bg-white text-[10px] shadow-xs mr-1">↓</kbd>
              Navigate
            </span>
            <span>
              <kbd className="px-1.5 py-0.5 rounded-sm border border-surface-border bg-white text-[10px] shadow-xs mr-1">↵</kbd>
              Select
            </span>
          </div>
          <span className="text-slate-500">Ctrl+K Palette</span>
        </div>
      </div>
    </div>
  );
}
