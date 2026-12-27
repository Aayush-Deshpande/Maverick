/* The one conversation with the copilot. Every screen shows the same one, and it survives changing the tab. */
import { useStore } from 'zustand';
import { createStore } from 'zustand/vanilla';
import { chat, CopilotRefused, runAction, type CopilotAction, type CopilotSource } from '../api/copilot';
import { newConversationId } from '../api/session';
import { askFailureText, noticeText } from '../utils/copilotNotice';

export interface CopilotMessage {
  id: number;
  from: 'operator' | 'copilot';
  text: string;
  state: 'writing' | 'done' | 'stopped' | 'failed';
  working?: string[];                                   // what it is looking up right now
  lookedUp?: string[];
  sources?: CopilotSource[];
  withoutModel?: boolean;
  notice?: string;
  actions?: { action: CopilotAction; label: string; state: 'offered' | 'done' | 'failed' }[];
}

export interface CopilotState {
  messages: CopilotMessage[];
  writing: boolean;
  /** Sends a message; a running answer is stopped first. onText gets the answer piece by piece. True when it was completed. */
  send: (serverUrl: string, engineId: string, text: string, opts?: { spoken?: boolean; onText?: (piece: string) => void }) => Promise<boolean>;
  stop: () => void;
  clear: () => void;
  /** Something the copilot says by itself, for example a change of the engine status. */
  tell: (text: string) => void;
  confirm: (serverUrl: string, engineId: string, messageId: number, action: CopilotAction) => Promise<void>;
}

export const createCopilotStore = () => {
  let conversation = newConversationId();
  let running: AbortController | null = null;
  let nextId = 1;

  return createStore<CopilotState>((set, get) => {
    const change = (id: number, f: (m: CopilotMessage) => Partial<CopilotMessage>) =>
      set((s) => ({ messages: s.messages.map((m) => (m.id === id ? { ...m, ...f(m) } : m)) }));

    return {
      messages: [],
      writing: false,

      send: async (serverUrl, engineId, text, { spoken = false, onText } = {}) => {
        get().stop();
        const abort = running = new AbortController();
        const id = nextId + 1;
        set((s) => ({ writing: true, messages: [...s.messages, { id: nextId, from: 'operator', text, state: 'done' }, { id, from: 'copilot', text: '', state: 'writing' }] }));
        nextId += 2;
        let completed = false;
        try {
          for await (const e of chat(serverUrl, { engine_id: engineId, message: text, conversation_id: conversation, spoken }, abort.signal)) {
            if (abort.signal.aborted) break;
            if (e.type === 'text') {
              change(id, (m) => ({ text: m.text + e.text, working: undefined }));
              onText?.(e.text);
            } else if (e.type === 'working') {
              change(id, () => ({ working: e.on }));
            } else if (e.type === 'action') {
              change(id, (m) => ({ actions: [...(m.actions ?? []), { action: e.action, label: e.label, state: 'offered' }] }));
            } else if (e.type === 'done') {
              completed = true;
              change(id, () => ({ state: e.incomplete ? 'stopped' : 'done', working: undefined, lookedUp: e.looked_up, sources: e.sources,
                withoutModel: e.by === 'data', notice: e.notice ? noticeText(e.notice) : undefined }));
            }
          }
          if (!completed && !abort.signal.aborted) throw new CopilotRefused(500, null);        // the stream ended early
        } catch (cause) {
          if (!abort.signal.aborted) {
            const why = cause instanceof CopilotRefused ? cause.text ?? askFailureText(cause.status) : askFailureText(null);
            change(id, (m) => ({ state: 'failed', working: undefined, notice: why, text: m.text }));
          }
        } finally {
          if (running === abort) { running = null; set({ writing: false }); }
        }
        return completed;
      },

      stop: () => {
        if (!running) return;
        running.abort();
        running = null;
        set((s) => ({ writing: false, messages: s.messages.map((m) => (m.state === 'writing' ? { ...m, state: 'stopped', working: undefined } : m)) }));
      },

      clear: () => {
        get().stop();
        conversation = newConversationId();                                    // the server starts without the old context
        set({ messages: [] });
      },

      tell: (text) => set((s) => ({ messages: [...s.messages, { id: nextId++, from: 'copilot', text, state: 'done' }] })),

      confirm: async (serverUrl, engineId, messageId, action) => {
        const ok = await runAction(serverUrl, engineId, action).catch(() => false);
        change(messageId, (m) => ({ actions: m.actions?.map((a) => (a.action === action ? { ...a, state: ok ? 'done' : 'failed' } : a)) }));
      },
    };
  });
};

export const copilotStore = createCopilotStore();
export const useCopilot = () => useStore(copilotStore);
