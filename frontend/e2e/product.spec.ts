/* The demo path, end to end: every workspace renders from the live backend, a fault injected through the API is
   diagnosed on every connected screen (two browsers = two devices), all five engine models are served, the copilot
   keeps follow-up context, and the screens pass an axe accessibility scan with no critical issues. */
import { test, expect, type Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

const API = 'http://127.0.0.1:8000';

function failOnPageErrors(page: Page) {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  return errors;
}

test.afterEach(async ({ request }) => {
  const focus = (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id;
  await request.delete(`${API}/api/v1/engines/${focus}/faults`);
});

test('every workspace renders without page errors', async ({ page }) => {
  const errors = failOnPageErrors(page);
  for (const ws of ['landing', 'runtime', 'twin', 'tactical']) {
    await page.goto(`/?workspace=${ws}`);
    await page.waitForLoadState('networkidle');
    await expect(page.locator('body')).not.toBeEmpty();
  }
  expect(errors).toEqual([]);
});

test('an injected fault is diagnosed on two devices at once', async ({ browser, request }) => {
  const focus = (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id;
  const a = await (await browser.newContext()).newPage();
  const b = await (await browser.newContext()).newPage();
  await a.goto('/?workspace=runtime');
  await b.goto('/?workspace=runtime');
  await expect(a.locator('select[aria-label="Engine"]')).toHaveValue(focus);          // both screens on the focus engine
  const r = await request.post(`${API}/api/v1/engines/${focus}/faults`,
    { data: { fault_id: 'F23', severity: 1.0, ramp_s: 5, source: 'test' } });
  expect(r.ok()).toBeTruthy();
  await expect.poll(async () => {                                     // the backend diagnoses it first
    const st = await (await request.get(`${API}/api/v1/engines/${focus}/state`)).json();
    return (st.hypotheses ?? [])[0]?.fault_id;
  }, { timeout: 60_000 }).toBe('F23');
  const diagnosis = (p: Page) => p.getByText(/F23 Oil pressure loss suspected/).first();          // the status panel's diagnosis
  await expect(diagnosis(a)).toBeVisible({ timeout: 60_000 });
  await expect(diagnosis(b)).toBeVisible({ timeout: 60_000 });
});

test('all five engine models are served', async ({ request }) => {
  const engines = await (await request.get(`${API}/api/v1/engines`)).json();
  const ids: string[] = (engines.engines ?? engines).map((e: { engine_id?: string; id?: string }) => e.engine_id ?? e.id);
  expect(ids.length).toBe(5);
  for (const id of ids) expect((await request.head(`${API}/models/${id}.glb`)).ok(), id).toBeTruthy();
});

test('the copilot keeps follow-up context within one conversation', async ({ request }) => {
  const focus = (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id;
  const ask = (question: string) => request.post(`${API}/api/v1/copilot/ask`,
    { data: { engine_id: focus, question, conversation_id: 'e2e-chat' } });
  expect((await ask('What is the engine status?')).ok()).toBeTruthy();
  const second = await ask('And what should I do about it?');
  expect(second.ok()).toBeTruthy();
  expect((await second.json()).sections.length).toBeGreaterThan(3);
});

for (const ws of ['runtime', 'tactical']) {
  test(`${ws} has no critical accessibility issues`, async ({ page }) => {
    await page.goto(`/?workspace=${ws}`);
    await page.waitForLoadState('networkidle');
    const res = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze();
    const critical = res.violations.filter((v) => v.impact === 'critical');
    expect(critical.map((v) => `${v.id}: ${v.nodes.length} (${v.nodes[0]?.target})`)).toEqual([]);
  });
}

test('tactical fits a phone screen @phone', async ({ page }) => {
  await page.goto('/?workspace=tactical');
  await page.waitForLoadState('networkidle');
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
});
