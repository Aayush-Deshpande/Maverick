/* What the voice says and which voice says it. */

/** Markdown and signs read aloud sound like a machine: keep the words. */
export function speakable(text: string): string {
  return text
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/\[([^\]]+)\]\([^)]*\)/g, '$1')
    .replace(/^\s*\|?[\s:|-]+\|?\s*$/gm, ' ')                 // the line under a table's head
    .replace(/^\s*(?:#+|[-*>]|\d+[.)])\s+/gm, '')
    .replace(/[*_`#|]/g, ' ')
    .replace(/°\s?C\b/g, ' degrees')
    .replace(/\s?%/g, ' percent')
    .replace(/\bkm\b/g, 'kilometres')
    .replace(/\bNO-GO\b/g, 'no go')
    .replace(/\s+/g, ' ')
    .trim();
}

/** Higher is more natural. The names are how browsers mark their better voices. */
function naturalness(v: SpeechSynthesisVoice): number {
  let n = 0;
  if (/natural|neural/i.test(v.name)) n += 8;               // Edge
  if (/premium|enhanced|siri/i.test(v.name)) n += 6;        // macOS, iOS
  if (/^google/i.test(v.name)) n += 4;                      // Chrome
  if (/^en-(IN|GB|US)/i.test(v.lang)) n += 1;
  if (/compact|espeak/i.test(v.name)) n -= 4;
  return n;
}

export function bestVoice(voices: readonly SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  const english = voices.filter((v) => /^en\b/i.test(v.lang));
  return english.reduce<SpeechSynthesisVoice | null>((best, v) => (!best || naturalness(v) > naturalness(best) ? v : best), null);
}

/** The accent to listen for: the browser's own English, else Indian English. */
export function listeningLanguage(languages: readonly string[]): string {
  return languages.find((l) => /^en-/i.test(l)) ?? 'en-IN';
}

const RANK: Record<string, number> = { GO: 0, ADVISORY: 1, CAUTION: 2, 'NO-GO': 3 };

/** What to say when the engine status changes, or null when it is not worth interrupting for. */
export function statusCall(before: string | undefined, now: string | undefined, reason: string | null): string | null {
  if (!before || !now || before === now || !(before in RANK) || !(now in RANK)) return null;
  if (now === 'GO') return 'Good news, the engine is back to go.';
  if (RANK[now] < RANK[before]) return `It has eased to ${now.toLowerCase()}.`;
  const start = now === 'NO-GO' ? 'Listen up, the status just went to NO-GO.' : now === 'CAUTION' ? 'Heads up, we just got a caution.' : 'Just so you know, there is an advisory.';
  return reason ? `${start} ${reason.replace(/[.\s]*$/, '.')}` : start;
}
