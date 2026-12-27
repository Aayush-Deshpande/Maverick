/* The conversation with the copilot, typed or spoken: the same one on every screen (store/copilotStore.ts). */
import { useCallback, useEffect, useRef, useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { AudioLines, BookOpen, Check, Loader2, MessageSquareText, Mic, RotateCcw, Send, Square, Volume2 } from 'lucide-react';
import type { StateMessage } from '../api/state';
import { useVoice } from '../hooks/useVoice';
import { useCopilot, type CopilotMessage } from '../store/copilotStore';
import { useEngineStore } from '../store/engineStore';
import { channelLabel, reasonText, useLabels } from '../utils/labels';
import { statusCall } from '../utils/voice';
import InfoTooltip from './InfoTooltip';

const WORKING: Record<string, string> = {
  search_documents: 'Looking in the manuals', other_engine: 'Looking at the other engine', fault_information: 'Checking the fault list',
  reading_history: 'Looking at the last minutes', propose_action: 'Getting that ready',
};
const LOOKED: Record<string, string> = {
  search_documents: 'manuals', other_engine: 'other engine', fault_information: 'fault list', reading_history: 'last minutes',
};
const WHEN_HEALTHY = ['How is the engine doing?', 'Can I finish the mission?', 'What should I keep an eye on?', 'How do you detect a fault?'];
const WHEN_NOT = ['What is going on?', 'Why is this happening?', 'What should I do now?', 'How long do I have?', 'How do I fix it?'];
const CALL_GAP_MS = 15_000;                // status changes closer together than this are not all called out

function Answer({ m, onAction, onRead }: { m: CopilotMessage; onAction: (m: CopilotMessage, i: number) => void; onRead?: (text: string) => void }) {
  const looked = [...new Set(m.lookedUp ?? [])].map((x) => LOOKED[x]).filter(Boolean);
  return (
    <div className="max-w-[92%] sm:max-w-[80%] space-y-2 rounded-sm border border-surface-border bg-surface-card px-3.5 py-2.5">
      {m.text && <div className="assistant-markdown text-sm [&>*:last-child]:mb-0"><ReactMarkdown remarkPlugins={[remarkGfm]}>{m.text}</ReactMarkdown></div>}
      {m.state === 'writing' && !m.text && (
        <p className="flex items-center gap-2 text-sm text-slate-400">
          <Loader2 size={14} className="animate-spin text-accent" />{m.working ? `${WORKING[m.working[0]] ?? 'Looking that up'}…` : 'Thinking…'}
        </p>
      )}
      {m.actions?.map((a, i) => (
        <button key={a.action} type="button" disabled={a.state === 'done'} onClick={() => onAction(m, i)}
          className="mr-2 inline-flex items-center gap-1.5 rounded-sm bg-accent px-3 py-1.5 text-xs font-medium text-white transition-transform active:scale-95 disabled:opacity-60">
          {a.state === 'done' && <Check size={13} />}{a.state === 'done' ? `${a.label}: done` : a.state === 'failed' ? `${a.label}: try again` : a.label}
        </button>
      ))}
      {!!m.sources?.length && (
        <ul className="flex flex-wrap gap-1.5" aria-label="Sources">
          {m.sources.map((s) => (
            <li key={`${s.document}-${s.page}`} title={[s.section, s.edition].filter(Boolean).join(', ')}
              className="inline-flex items-center gap-1 rounded-sm border border-surface-border px-2 py-0.5 text-xs text-slate-400">
              <BookOpen size={11} />{s.document}, page {s.page}
            </li>
          ))}
        </ul>
      )}
      {m.notice && <p role="status" className={`text-xs ${m.state === 'failed' ? 'text-critical' : 'text-slate-400'}`}>{m.notice}</p>}
      {m.state === 'stopped' && <p className="text-xs text-slate-400">Stopped here.</p>}
      {m.state === 'done' && (looked.length > 0 || m.withoutModel || onRead) && (
        <div className="flex items-center gap-3 text-xs text-slate-400">
          {looked.length > 0 && <span>Looked at: {looked.join(', ')}</span>}
          {m.withoutModel && !m.notice && <span>From the live engine data, without AI</span>}
          {onRead && <button type="button" onClick={() => onRead(m.text)} className="ml-auto inline-flex items-center gap-1 hover:text-white" aria-label="Read aloud"><Volume2 size={13} /></button>}
        </div>
      )}
    </div>
  );
}

export default function CopilotChat({ serverUrl, engineId }: { serverUrl: string; engineId: string | null }) {
  const { messages, writing, send, stop, clear, tell, confirm } = useCopilot();
  const live = useEngineStore((s) => (engineId ? s.engines[engineId]?.state : undefined)) as StateMessage | undefined;
  const status = live?.status;
  const labels = useLabels();
  const [text, setText] = useState('');
  const list = useRef<HTMLDivElement>(null);

  const ask = useCallback(async (question: string, spoken: boolean) => {
    if (!engineId || !question.trim()) return;
    voiceRef.current.begin();
    await send(serverUrl, engineId, question.trim().slice(0, 500), { spoken, onText: spoken ? voiceRef.current.say : undefined });
    voiceRef.current.end();
  }, [engineId, serverUrl, send]);
  const voice = useVoice(useCallback((heard: string) => { void ask(heard, true); }, [ask]));
  const voiceRef = useRef(voice);
  useEffect(() => { voiceRef.current = voice; });

  useEffect(() => { list.current?.scrollTo({ top: list.current.scrollHeight, behavior: 'smooth' }); }, [messages]);

  // in a hands-free conversation the copilot speaks up when the status changes
  const first = status?.reasons?.[0];
  const reason = first ? reasonText(first, (id) => channelLabel(labels, id), (id) => live?.readings?.[id]?.unit ?? '') : null;
  const before = useRef<{ engine: string | null; level?: string; at: number }>({ engine: null, at: 0 });
  useEffect(() => {
    const last = before.current;
    const call = last.engine === engineId ? statusCall(last.level, status?.level, reason) : null;
    const now = Date.now();
    const speak = call && voice.handsFree && !writing && now - last.at > CALL_GAP_MS;
    before.current = { engine: engineId, level: status?.level, at: speak ? now : last.at };
    if (speak) { tell(call); voice.begin(); voice.say(call); voice.end(); }
  }, [engineId, status?.level, reason, voice, writing, tell]);

  const submit = () => { const q = text; setText(''); void ask(q, false); };
  const ideas = !status || status.level === 'GO' ? WHEN_HEALTHY : WHEN_NOT;
  const stopAll = () => { stop(); voice.interrupt(); };
  const active = voice.state !== 'idle' || voice.handsFree;

  return (
    <section aria-label="Engine copilot" className="surface-panel rounded-sm p-4 sm:p-5">
      <header className="flex flex-wrap items-center gap-2 border-b border-surface-border pb-3">
        <MessageSquareText size={16} className="text-accent" />
        <h3 className="text-sm font-semibold text-white">Maverick, your engine copilot</h3>
        <InfoTooltip title="How the copilot works" width={320}
          content="It sees what you see: status, diagnosis, readings, trends, the mission and open work orders, and it can search the engine manuals. Every sentence is checked: a number that is not in the live data or a manual is not shown. It gives advice only: it cannot move controls, and any button it offers does nothing until you press it. It does not know which fault was injected for training. The wording comes from an AI model (Google Gemini on the public site, or a model on your own computer). Talking uses the voice of your browser; Microsoft Edge has the most natural ones." />
        <div className="ml-auto flex items-center gap-2">
          {voice.canListen && voice.canSpeak && (
            <button type="button" aria-pressed={voice.handsFree} disabled={!engineId} onClick={() => voice.setConversation(!voice.handsFree)}
              className={`inline-flex items-center gap-1.5 rounded-sm border px-2.5 py-1.5 text-xs transition-colors disabled:opacity-50 ${voice.handsFree ? 'border-accent bg-accent text-white' : 'border-surface-border text-slate-300 hover:text-white'}`}>
              <AudioLines size={13} />{voice.handsFree ? 'End conversation' : 'Talk'}
            </button>
          )}
          {messages.length > 0 && (
            <button type="button" onClick={() => { voice.setConversation(false); clear(); }} aria-label="New conversation" title="New conversation"
              className="rounded-sm border border-surface-border p-1.5 text-slate-400 hover:text-white"><RotateCcw size={13} /></button>
          )}
        </div>
      </header>

      {messages.length > 0 && (
        <div ref={list} role="log" aria-live="polite" className="mt-3 max-h-[420px] space-y-3 overflow-y-auto pr-1">
          {messages.map((m) => m.from === 'operator'
            ? <div key={m.id} className="flex justify-end"><p className="max-w-[85%] whitespace-pre-wrap rounded-sm bg-accent px-3.5 py-2 text-sm text-white">{m.text}</p></div>
            : <Answer key={m.id} m={m} onRead={voice.canSpeak && !active ? (t) => { voice.begin(); voice.say(t); voice.end(); } : undefined}
                onAction={(msg, i) => { const a = msg.actions?.[i]; if (a && engineId) void confirm(serverUrl, engineId, msg.id, a.action); }} />)}
        </div>
      )}

      {active && (
        <div className="mt-3 flex items-center gap-2.5 rounded-sm border border-surface-border bg-surface-card px-3 py-2 text-sm text-slate-300" aria-live="polite">
          {voice.state === 'listening' ? <Mic size={15} className="animate-pulse text-success" /> : voice.state === 'speaking' ? <Volume2 size={15} className="text-accent" /> : <Loader2 size={15} className="animate-spin text-accent" />}
          <span className="min-w-0 flex-1 truncate">{voice.state === 'listening' ? voice.heard || 'Listening…' : voice.state === 'speaking' ? 'Speaking. Tap to cut in.' : writing ? 'One moment…' : 'Ready'}</span>
          {voice.state === 'speaking' && <button type="button" onClick={stopAll} className="rounded-sm border border-surface-border px-2.5 py-1 text-xs hover:text-white">Cut in</button>}
        </div>
      )}
      {voice.problem && <p role="alert" className="mt-2 text-xs text-critical">{voice.problem}</p>}

      <div className="mt-3 flex flex-wrap gap-2">
        {ideas.map((q) => (
          <button key={q} type="button" disabled={!engineId || writing} onClick={() => void ask(q, voice.handsFree)}
            className="rounded-sm border border-surface-border px-3 py-1.5 text-xs text-slate-300 transition-colors hover:border-surface-border-strong hover:text-white disabled:opacity-50">{q}</button>
        ))}
      </div>

      <form className="mt-2 flex gap-2" onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <input value={text} onChange={(e) => setText(e.target.value)} maxLength={500} disabled={!engineId} aria-label="Message to the copilot"
          placeholder="Ask anything about the engine or the mission"
          className="min-w-0 flex-1 rounded-sm border border-surface-border bg-transparent px-3 py-2 text-sm text-white outline-none focus:border-accent disabled:opacity-50" />
        {voice.canListen && !voice.handsFree && (
          <button type="button" disabled={!engineId} onClick={voice.state === 'listening' ? voice.finishListening : voice.listen}
            aria-label={voice.state === 'listening' ? 'Send what I said' : 'Speak a message'}
            className={`rounded-sm border px-3 py-2 disabled:opacity-50 ${voice.state === 'listening' ? 'border-success text-success' : 'border-surface-border text-slate-300 hover:text-white'}`}><Mic size={15} /></button>
        )}
        {writing
          ? <button type="button" onClick={stopAll} aria-label="Stop" className="rounded-sm border border-surface-border px-3.5 py-2 text-slate-300 hover:text-white"><Square size={15} /></button>
          : <button type="submit" disabled={!engineId || !text.trim()} aria-label="Send" className="rounded-sm bg-accent px-3.5 py-2 text-white transition-transform active:scale-95 disabled:opacity-40"><Send size={15} /></button>}
      </form>
    </section>
  );
}
