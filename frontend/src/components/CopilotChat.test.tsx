import { describe, expect, it } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import CopilotChat from './CopilotChat';

describe('CopilotChat', () => {
  it('offers questions an operator asks and a free-text box', () => {
    const html = renderToStaticMarkup(<CopilotChat engineId="e" serverUrl="" />);
    for (const q of ['How is the engine doing?', 'Can I finish the mission?']) expect(html).toContain(q);
    expect(html).toContain('Ask anything about the engine');
  });
  it('cannot ask before an engine is selected', () => {
    const html = renderToStaticMarkup(<CopilotChat engineId={null} serverUrl="" />);
    expect((html.match(/disabled=""/g) ?? []).length).toBeGreaterThanOrEqual(5);
  });
});
