/* One message to the copilot, answered as a stream of events (backend/server/copilot_api.py, D120). */
import type { CopilotNotice } from '../utils/copilotNotice';

export interface CopilotSource { document: string; edition?: string; page: number; section?: string }
export type CopilotAction = 'start_recording' | 'stop_recording' | 'acknowledge_alerts';

export type CopilotEvent =
  | { type: 'text'; text: string }
  | { type: 'working'; on: string[] }
  | { type: 'action'; action: CopilotAction; label: string }
  | { type: 'done'; text: string; by: string; notice: CopilotNotice | null; incomplete: boolean; looked_up: string[]; sources: CopilotSource[] }
  | { type: 'failed' };

/** The server refused the message: `status` is the HTTP status, `text` its explanation when it sent one. */
export class CopilotRefused extends Error {
  constructor(readonly status: number, readonly text: string | null) { super(`copilot refused (${status})`); }
}

/** Events from a text/event-stream body, whatever way the network cut it into pieces. */
export async function* readEvents(body: ReadableStream<Uint8Array>): AsyncGenerator<CopilotEvent> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let open = '';
  try {
    for (;;) {
      const { value, done } = await reader.read();
      open += decoder.decode(value, { stream: !done });
      const blocks = open.split('\n\n');
      open = blocks.pop() ?? '';
      for (const block of blocks) if (block.startsWith('data: ')) yield JSON.parse(block.slice(6)) as CopilotEvent;
      if (done) return;
    }
  } finally {
    void reader.cancel().catch(() => undefined);
  }
}

export async function* chat(serverUrl: string, body: { engine_id: string; message: string; conversation_id: string; spoken: boolean },
  signal: AbortSignal): AsyncGenerator<CopilotEvent> {
  const res = await fetch(`${serverUrl}/api/v1/copilot/chat`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body), signal,
  });
  if (!res.ok || !res.body) {
    const detail = await res.json().then((d: { detail?: { message?: string } }) => d.detail?.message ?? null).catch(() => null);
    throw new CopilotRefused(res.status, res.status === 429 ? detail : null);
  }
  yield* readEvents(res.body);
}

const COMMANDS: Record<CopilotAction, [path: string, body: unknown]> = {
  start_recording: ['/recording', { action: 'START' }],
  stop_recording: ['/recording', { action: 'STOP' }],
  acknowledge_alerts: ['/alerts/acknowledge', {}],
};

/** The operator pressed the button the copilot offered: the same command as anywhere else in the app. */
export async function runAction(serverUrl: string, engineId: string, action: CopilotAction): Promise<boolean> {
  const [path, body] = COMMANDS[action];
  const res = await fetch(`${serverUrl}/api/v1/engines/${encodeURIComponent(engineId)}${path}`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
  });
  return res.ok;
}
