import { describe, expect, it } from 'vitest';
import { askFailureText, noticeText } from './copilotNotice';

const now = new Date(2026, 11, 27, 12, 0, 0);
const notice = (retry_at: number | null) => ({ code: 'quota', text: 'Limit reached.', retry_at });

describe('copilot notices', () => {
  it('names the time only when it is known', () => {
    expect(noticeText(notice(null), now)).toBe('Limit reached.');
    expect(noticeText(notice(now.getTime() / 1000 + 30), now)).toContain('in a minute');
    expect(noticeText(notice(now.getTime() / 1000 + 3600), now)).toMatch(/back around (1:00\s?pm|13:00)\./i);
    expect(noticeText(notice(now.getTime() / 1000 + 86400), now)).toContain('tomorrow');
  });
  it('explains failures without codes or addresses', () => {
    for (const s of [null, 429, 422, 500, 503]) expect(askFailureText(s)).not.toMatch(/https?|\b(429|422|503)\b/i);
    expect(new Set([null, 429, 422, 500, 503].map(askFailureText)).size).toBe(5);
  });
});
