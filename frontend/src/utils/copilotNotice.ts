/* What the operator reads when the copilot's language model, or the server, cannot answer. */

export interface CopilotNotice { code: string; text: string; retry_at: number | null }

/** The server's notice, with the time the AI writer should be back when it is known. */
export function noticeText(notice: CopilotNotice, now: Date = new Date()): string {
  if (notice.retry_at === null) return notice.text;
  const back = new Date(notice.retry_at * 1000);
  if (back.getTime() - now.getTime() < 90_000) return `${notice.text} Try again in a minute.`;
  const time = back.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  const day = back.toDateString() === now.toDateString() ? '' : ' tomorrow';
  return `${notice.text} The AI writer should be back around ${time}${day}.`;
}

/** Who worded the answer. A provider that was asked but could not answer is not credited. */
export function wordedBy(mode: string | undefined, provider: string | undefined): string {
  return mode === 'llm' && provider ? `Phrased by ${provider}` : 'Written from the live engine data (no AI)';
}

/** The question itself failed: `status` is the HTTP status, null when no reply came. */
export function askFailureText(status: number | null): string {
  if (status === null) return 'The copilot cannot be reached. Check your internet connection, then ask again.';
  if (status === 429) return 'Too many questions in a short time. Wait a few seconds, then ask again.';
  if (status === 422) return 'This question is too long. Keep it under 500 characters.';
  if (status === 502 || status === 503 || status === 504) return 'The engine server is starting. Ask again in about a minute.';
  return 'The copilot could not answer this question. Ask again in a moment.';
}
