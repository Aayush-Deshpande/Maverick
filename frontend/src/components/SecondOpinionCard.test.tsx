import { describe, expect, it } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import type { SecondOpinion } from '../api/state';
import { SecondOpinionCard } from './SecondOpinionCard';

const base: SecondOpinion = {
  method: 'memory', familiar: true, agrees: true, learned_examples: 0,
  matches: [{ fault_id: 'F20', name: 'COOLANT_LOSS', kind: 'PROCESS', cylinder: null, channel: null, similarity: 0.9 }],
};
const html = (o: Partial<SecondOpinion>) => renderToStaticMarkup(<SecondOpinionCard opinion={{ ...base, ...o }} />);

describe('SecondOpinionCard', () => {
  it('says when both methods agree, differ, or the pattern is unfamiliar', () => {
    expect(html({})).toContain('Agrees with the diagnosis');
    expect(html({ agrees: false })).toContain('Check before acting');
    expect(html({ familiar: false, agrees: null })).toContain('Not a familiar pattern');
  });
  it('shows learned examples only when there are some, and nothing without a match', () => {
    expect(html({})).not.toContain('learned from');
    expect(html({ learned_examples: 1 })).toContain('1 example learned from signed-off repairs');
    expect(html({ matches: [] })).toBe('');
  });
});
