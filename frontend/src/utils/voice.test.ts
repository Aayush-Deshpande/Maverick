import { describe, expect, it } from 'vitest';
import { bestVoice, listeningLanguage, speakable, statusCall } from './voice';

const v = (name: string, lang: string) => ({ name, lang }) as SpeechSynthesisVoice;

describe('voice', () => {
  it('reads words, not signs', () => {
    expect(speakable('**Oil** is at 82 % and 130 °C.\n\n1. Check `the pump`\n- see [page 53](x)')).toBe('Oil is at 82 percent and 130 degrees. Check the pump see page 53');
    expect(speakable('| A | B |\n|---|---|\n| 1 | 2 |')).toBe('A B 1 2');
    expect(speakable('---')).toBe('');
  });
  it('takes the most natural English voice', () => {
    expect(bestVoice([v('Microsoft David', 'en-US'), v('Microsoft Neerja Online (Natural)', 'en-IN'), v('Google US English', 'en-US')])?.name).toContain('Neerja');
    expect(bestVoice([v('Microsoft David', 'en-US'), v('Google Deutsch', 'de-DE'), v('Google US English', 'en-US')])?.name).toBe('Google US English');
    expect(bestVoice([v('Google Deutsch', 'de-DE')])).toBeNull();
  });
  it('listens in the accent of the browser', () => {
    expect(listeningLanguage(['hi', 'en-GB', 'en'])).toBe('en-GB');
    expect(listeningLanguage(['hi', 'en'])).toBe('en-IN');
  });
  it('speaks up only when the status changes', () => {
    expect(statusCall('GO', 'NO-GO', 'Oil pressure is low')).toMatch(/NO-GO.*Oil pressure is low\.$/);
    expect(statusCall('CAUTION', 'GO', null)).toContain('back to go');
    expect(statusCall('NO-GO', 'CAUTION', 'x')).toContain('eased');
    for (const [a, b] of [['GO', 'GO'], [undefined, 'NO-GO'], ['GO', undefined], ['ENGINE_OFF', 'GO']]) expect(statusCall(a, b, null)).toBeNull();
  });
});
