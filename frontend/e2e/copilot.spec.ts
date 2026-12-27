/* The copilot as an operator uses it, on the real backend without an AI model: typed, spoken, interrupted, and the same
   conversation on every screen. The browser's speech service is replaced by a scripted one (a test has no microphone). */
import { expect, test, type Page } from './visitor';

const API = 'http://127.0.0.1:8000';

/** Speech in: window.hear(text). Speech out: window.spoken lists it; window.finishSpeaking() ends the current sentences. */
async function scriptedSpeech(page: Page) {
  await page.addInitScript(() => {
    const w = window as unknown as Record<string, unknown>;
    const spoken: string[] = [];
    let queue: { onend?: () => void }[] = [];
    let listening: { onresult?: (e: unknown) => void; onend?: () => void; onstart?: () => void } | null = null;
    const hold = (r: typeof listening) => { listening = r; };
    class Rec {
      onstart?: () => void; onresult?: (e: unknown) => void; onend?: () => void; onerror?: () => void;
      start() { hold(this); setTimeout(() => this.onstart?.(), 0); }
      stop() { listening = null; this.onend?.(); }
      abort() { listening = null; }
    }
    w.webkitSpeechRecognition = Rec;
    w.SpeechRecognition = Rec;
    w.SpeechSynthesisUtterance = class { constructor(public text: string) {} };
    Object.defineProperty(window, 'speechSynthesis', { value: {
      getVoices: () => [], speak: (u: { text: string; onend?: () => void }) => { spoken.push(u.text); queue.push(u); }, cancel: () => { queue = []; },
    } });
    w.spoken = spoken;
    w.isListening = () => listening !== null;
    w.finishSpeaking = () => { const q = queue; queue = []; q.forEach((u) => u.onend?.()); };
    w.hear = (text: string) => { const r = listening; r?.onresult?.({ results: [Object.assign([{ transcript: text }], { isFinal: true })] }); listening = null; r?.onend?.(); };
  });
}
const listening = (page: Page) => expect.poll(() => page.evaluate(() => (window as unknown as { isListening: () => boolean }).isListening()));

test.afterEach(async ({ request }) => {
  const { engine_id: id } = await (await request.get(`${API}/api/v1/focus`)).json();
  await request.delete(`${API}/api/v1/engines/${id}/faults`);
});

test('a typed conversation, the same on the console and in the tactical view', async ({ page }) => {
  await page.goto('/?workspace=runtime');
  const chat = page.getByRole('region', { name: 'Engine copilot' });
  await chat.getByLabel('Message to the copilot').fill('What is the engine status?');
  await chat.getByLabel('Send').click();
  await expect(chat.getByRole('log')).toContainText('The status is');
  await chat.getByLabel('Message to the copilot').fill('How high is the oil pressure?');
  await chat.getByLabel('Send').click();
  await expect(chat.getByRole('log')).toContainText(/Oil pressure is [\d.]+ bar/);
  await page.getByRole('button', { name: /tactical/i }).first().click();
  await page.getByRole('button', { name: 'Copilot', exact: true }).click();
  await expect(page.getByRole('region', { name: 'Engine copilot' }).getByRole('log')).toContainText('What is the engine status?');
});

test('a hands-free conversation: listen, answer aloud, cut in, listen again, and speak up when the status changes', async ({ page, request }) => {
  await scriptedSpeech(page);
  await page.goto('/?workspace=runtime');
  const chat = page.getByRole('region', { name: 'Engine copilot' });
  const spoken = () => page.evaluate(() => (window as unknown as { spoken: string[] }).spoken.join(' '));
  await chat.getByRole('button', { name: 'Talk' }).click();
  await expect(chat).toContainText('Listening');
  await page.evaluate(() => (window as unknown as { hear: (t: string) => void }).hear('how is the engine doing'));
  await expect(chat.getByRole('log')).toContainText('how is the engine doing');
  await expect.poll(spoken).toContain('The status is');
  await chat.getByRole('button', { name: 'Cut in' }).click();
  await listening(page).toBe(true);

  const { engine_id: id } = await (await request.get(`${API}/api/v1/focus`)).json();
  const fault = await request.post(`${API}/api/v1/engines/${id}/faults`, { data: { fault_id: 'F23', severity: 1.0, ramp_s: 5, source: 'test' } });
  expect(fault.ok()).toBeTruthy();
  await expect.poll(spoken, { timeout: 60_000 }).toMatch(/caution|no-go|no go|advisory/i);
  await page.evaluate(() => (window as unknown as { finishSpeaking: () => void }).finishSpeaking());
  await listening(page).toBe(true);
  await chat.getByRole('button', { name: 'End conversation' }).click();
  await listening(page).toBe(false);
});

test('the copilot fits a phone @phone', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/?workspace=runtime');
  const chat = page.getByRole('region', { name: 'Engine copilot' });
  await chat.getByRole('button', { name: 'How do you detect a fault?' }).click();
  await expect(chat.getByRole('log')).toContainText(/page \d+/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1);
});
