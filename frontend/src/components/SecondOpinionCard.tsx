/* The fly-inspired fault memory beside the diagnosis (D92, backend/diagnose/fly_memory.py). Advice only: it says whether a
   second method recognises the same fault, a different one, or nothing it knows. */
import type { SecondOpinion } from '../api/state';
import InfoTooltip from './InfoTooltip';

const plain = (v: string) => v.replace(/_/g, ' ').toLowerCase().replace(/^./, (c) => c.toUpperCase());

export function SecondOpinionCard({ opinion }: { opinion: SecondOpinion }) {
  const top = opinion.matches?.[0];
  if (!top) return null;
  const where = top.cylinder ? ` · cyl ${top.cylinder}` : top.channel ? ` · ${top.channel}` : '';
  const answer = `${top.fault_id} ${plain(top.name)}${where}`;
  const text = !opinion.familiar
    ? { tone: 'text-slate-300', head: 'Not a familiar pattern', body: `Closest memory: ${answer}, but it is a weak match. Inspect before acting.` }
    : opinion.agrees
    ? { tone: 'text-success', head: 'Agrees with the diagnosis', body: `It recognises ${answer}.` }
    : { tone: 'text-warning', head: 'Check before acting', body: `It recognises ${answer} instead.` };
  const lessons = opinion.learned_examples;
  return (
    <div className="mt-3 border-t border-surface-border pt-2.5 text-xs" data-second-opinion={opinion.familiar ? (opinion.agrees ? 'agrees' : 'differs') : 'unfamiliar'}>
      <div className="flex items-center justify-between font-mono text-slate-200">
        <span>Second opinion <span className="font-normal text-slate-500">(fly-inspired memory)</span></span>
        <InfoTooltip
          title="Fly-Inspired Second Opinion"
          content="Works like a fruit fly recognising a smell: the pattern of all readings lights up a small set of simulated neurons, and that set is compared with remembered faults. It learns one more example whenever a repair is signed off. It never changes the status, alarms or work orders."
          width={300}
        />
      </div>
      <div className={`mt-1 font-medium ${text.tone}`}>{text.head}</div>
      <div className="text-slate-400">{text.body}</div>
      {lessons != null && lessons > 0 && <div className="text-slate-500">{lessons === 1 ? '1 example' : `${lessons} examples`} learned from signed-off repairs</div>}
    </div>
  );
}
