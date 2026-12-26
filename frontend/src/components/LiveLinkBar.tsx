import type { StateMessage } from '../api/state';
import { useEngineStore } from '../store/engineStore';

type Link = NonNullable<StateMessage['link']>;

export function linkText(l: Link): { head: string; detail: string; tone: string } {
  if (l.state === 'WAITING') return { head: 'Waiting for the engine', detail: 'Nothing has arrived on the bus yet.', tone: 'text-slate-500' };
  if (l.state === 'STALE') return { head: 'Engine link lost', detail: `No complete message${l.age_s == null ? '' : ` for ${Math.round(l.age_s)} s`}. Readings are withdrawn until it returns.`, tone: 'text-warning' };
  if (l.state === 'LEARNING') return { head: 'Learning this engine', detail: l.error ? `Starting again: ${l.error}`
    : `${l.learned_frames} of ${l.needed_frames} healthy readings. Engine limits are already watched.`, tone: 'text-accent' };
  return { head: 'Live engine', detail: `${l.frames} readings received${l.incomplete ? `, ${l.incomplete} with a missing message` : ''}.`, tone: 'text-success' };
}

/** State of the live engine link; nothing is drawn for the simulator inside the server. */
export default function LiveLinkBar() {
  const link = useEngineStore((s) => (s.focusEngineId ? s.engines[s.focusEngineId]?.state.link : null) ?? null);
  if (!link) return null;
  const { head, detail, tone } = linkText(link);
  return (
    <div role="status" data-testid="live-link" className="surface-panel rounded-sm px-4 py-2 text-xs flex flex-wrap items-center gap-x-3 gap-y-1">
      <span className={`font-semibold ${tone}`}>{head}</span>
      <span className="text-slate-400">{detail}</span>
      <span className="text-slate-500">{link.simulated_engine ? 'The sender is a simulated engine.' : link.simulated_engine === false ? 'The sender is a real engine.' : ''} This screen only listens; faults and levers are set on the engine.</span>
    </div>
  );
}
