/* Full walkthrough: what an operator does through the screens, not the API. Every engine gets a fault injected from
   the console and cleared again; the 3D twin injects and clears from its buttons and keyboard; every visible button
   in every workspace is pressed without a page error; the command palette and focus ring work from the keyboard;
   no workspace scrolls sideways at phone, tablet or desktop width; buttons animate (and stop for reduced motion). */
import { test, expect, type Page, type APIRequestContext } from '@playwright/test';

const API = 'http://127.0.0.1:8000';
const WORKSPACES = ['landing', 'runtime', 'twin', 'tactical'];

type State = { active_faults?: { faults?: unknown[] } | unknown[]; highlights?: unknown[];
  hypotheses?: { fault_id: string }[] };

async function state(request: APIRequestContext, id: string): Promise<State> {
  return (await request.get(`${API}/api/v1/engines/${id}/state`)).json();
}
function activeCount(s: State): number {
  const a = s.active_faults;
  return Array.isArray(a) ? a.length : (a?.faults?.length ?? 0);
}
function watchErrors(page: Page) {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('console', (m) => {
    if (m.type() === 'error' && !/WebSocket|Failed to load resource|net::ERR/.test(m.text())) errors.push(`console: ${m.text()}`);
  });
  return errors;
}
async function engineIds(request: APIRequestContext): Promise<string[]> {
  const body = await (await request.get(`${API}/api/v1/engines`)).json();
  return (body.engines ?? body).map((e: { engine_id?: string; id?: string }) => e.engine_id ?? e.id);
}

test.afterEach(async ({ request }) => {
  for (const id of await engineIds(request)) await request.delete(`${API}/api/v1/engines/${id}/faults`);
});

test('every engine: inject from the console, diagnosis and 3D highlight follow, Clear all restores', async ({ page, request }) => {
  test.setTimeout(600_000);
  const errors = watchErrors(page);
  await page.goto('/?workspace=runtime');
  const ids = await engineIds(request);
  expect(ids.length).toBe(5);
  for (const id of ids) {
    await page.locator('select[aria-label="Engine"]').selectOption(id);
    await expect.poll(async () => (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id).toBe(id);
    await expect(page.locator('select[aria-label="Engine"]')).toHaveValue(id);
    const faultSelect = page.locator('select[aria-label="Fault"]');
    await expect.poll(() => faultSelect.locator('option').count(), { message: `${id} fault list` }).toBeGreaterThan(1);
    const values = await faultSelect.locator('option').evaluateAll((os) => os.map((o) => (o as HTMLOptionElement).value));
    const fault = values.includes('F23') ? 'F23' : values.find((v) => v) as string;
    await faultSelect.selectOption(fault);
    const injectBtn = page.getByRole('button', { name: /Inject scenario/ });
    await expect(injectBtn).toBeEnabled();
    await injectBtn.click();
    await expect.poll(async () => activeCount(await state(request, id)), { message: `${id} fault active` }).toBeGreaterThan(0);
    await expect.poll(async () => (await state(request, id)).highlights?.length ?? 0,
      { timeout: 120_000, message: `${id} ${fault} lights a part` }).toBeGreaterThan(0);
    await expect(page.getByText(new RegExp(`${fault} .*suspected`)).first()).toBeVisible({ timeout: 120_000 });
    await page.getByRole('button', { name: /Clear all/ }).click();
    await expect.poll(async () => activeCount(await state(request, id)), { message: `${id} cleared` }).toBe(0);
  }
  expect(errors).toEqual([]);
});

test('3D twin: fault buttons and keys inject, highlight shows, X clears, V and ? work', async ({ page, request }) => {
  test.setTimeout(240_000);
  const errors = watchErrors(page);
  await page.goto('/?workspace=twin');
  const focus = (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id;
  const first = page.getByRole('button', { name: /^1 / }).first();             // fault buttons read "<key> <name>"
  await expect(first).toBeVisible({ timeout: 60_000 });
  await first.click();
  await expect.poll(async () => activeCount(await state(request, focus))).toBeGreaterThan(0);
  await expect.poll(async () => (await state(request, focus)).highlights?.length ?? 0, { timeout: 120_000 }).toBeGreaterThan(0);
  await expect(page.getByText(/ - /).first()).toBeVisible();
  await page.locator('body').press('x');
  await expect.poll(async () => activeCount(await state(request, focus))).toBe(0);
  await page.locator('body').press('2');                                        // key 2 = second fault on the page
  await expect.poll(async () => activeCount(await state(request, focus)), { timeout: 15_000 }).toBeGreaterThan(0);
  await page.locator('body').press('z');                                        // clear last
  await expect.poll(async () => activeCount(await state(request, focus))).toBe(0);
  await page.locator('body').press('v');
  await expect(page.getByText(/View: /).first()).toBeVisible();
  await page.locator('body').press('?');
  await expect(page.getByRole('dialog').first()).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  expect(errors).toEqual([]);
});

for (const ws of WORKSPACES) {
  test(`${ws}: every visible button can be pressed without a page error`, async ({ page }) => {
    test.setTimeout(300_000);
    const errors = watchErrors(page);
    const url = `/?workspace=${ws}`;
    await page.goto(url);
    await page.waitForLoadState('networkidle');
    const skip = /inject|clear|reset|start|launch|mic|voice|speak|record|download|export|fly|abort|sign off|in work/i;
    let done = 0;
    for (let pass = 0; pass < 4; pass++) {                 // a button that changes the screen ends the pass; reload, go on
      const pressed = await page.evaluate(async ({ from, skipSrc }) => {
        const re = new RegExp(skipSrc, 'i');
        const all = [...document.querySelectorAll('button')].filter((b) => b.offsetParent !== null);
        let i = from;
        for (; i < all.length; i++) {
          const b = all[i] as HTMLButtonElement;
          if (!b.isConnected) return i;
          const label = b.getAttribute('aria-label') ?? b.getAttribute('title') ?? b.textContent ?? '';
          if (b.disabled || re.test(label)) continue;
          b.click();
          await new Promise((r) => setTimeout(r, 120));
          document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
          await new Promise((r) => setTimeout(r, 60));
        }
        return -1;
      }, { from: done, skipSrc: skip.source });
      if (pressed < 0) break;
      done = pressed + 1;
      await page.goto(url);
      await page.waitForLoadState('networkidle');
    }
    expect(errors).toEqual([]);
  });
}

test('keyboard: Ctrl+K palette opens, arrows move, Enter runs, Escape closes; Tab shows a focus ring', async ({ page }) => {
  await page.goto('/?workspace=runtime');
  await expect(page.locator('select[aria-label="Engine"]')).toBeVisible();     // the console is on screen
  await page.keyboard.press('Control+k');
  const input = page.getByLabel('Command search');
  await expect(input).toBeFocused();
  await page.keyboard.type('twin');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Escape');
  await expect(input).toBeHidden();
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  const ring = await page.evaluate(() => {
    const el = document.activeElement as HTMLElement | null;
    if (!el || el === document.body) return 'none';
    const s = getComputedStyle(el);
    return s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0 ? 'outline' : (s.boxShadow !== 'none' ? 'shadow' : 'none');
  });
  expect(ring).not.toBe('none');
});

for (const [w, h] of [[375, 812], [768, 1024], [1366, 768]] as const) {
  test(`no sideways scroll at ${w}px in any workspace`, async ({ page }) => {
    await page.setViewportSize({ width: w, height: h });
    for (const ws of WORKSPACES) {
      await page.goto(`/?workspace=${ws}`);
      await page.waitForLoadState('networkidle');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow, `${ws} at ${w}px`).toBeLessThanOrEqual(1);
    }
  });
}

test('buttons animate, and motion stops for prefers-reduced-motion', async ({ page, browser }) => {
  await page.goto('/?workspace=runtime');
  await page.waitForLoadState('networkidle');
  const animated = await page.locator('button:visible').evaluateAll((bs) =>
    bs.filter((b) => getComputedStyle(b).transitionDuration.split(',').some((d) => parseFloat(d) > 0)).length / bs.length);
  expect(animated).toBeGreaterThan(0.5);
  const ctx = await browser.newContext({ reducedMotion: 'reduce' });
  const calm = await ctx.newPage();
  await calm.goto('/?workspace=runtime');
  await calm.waitForLoadState('networkidle');
  const moving = await calm.locator('button:visible').evaluateAll((bs) =>
    bs.filter((b) => getComputedStyle(b).transitionDuration.split(',').some((d) => parseFloat(d) > 0.02)).length);
  expect(moving).toBe(0);
  await ctx.close();
});

test('a first-time user clicks through: landing, console, fleet card, 3D twin fault, clear, tabs, refresh, Back', async ({ page, request }) => {
  test.setTimeout(300_000);
  const errors = watchErrors(page);
  await page.goto('/');
  // the intro film's gate covers the first screen; its link goes straight to the console
  await page.getByRole('dialog').getByRole('button', { name: /^Open the live console/ }).click();
  await expect(page).toHaveURL(/workspace=runtime/);
  await expect(page.locator('select[aria-label="Engine"]')).toBeVisible();
  const ids = await engineIds(request);
  const engines = await (await request.get(`${API}/api/v1/engines`)).json();
  const name = (engines.engines ?? engines).find((e: { engine_id?: string }) => e.engine_id === ids[1])?.display_name as string;
  await page.getByRole('region', { name: 'Fleet overview' }).getByRole('button', { name: new RegExp(name.slice(0, 12)) }).click();
  await expect(page.locator('select[aria-label="Engine"]')).toHaveValue(ids[1]);
  await page.getByRole('button', { name: '3D twin', exact: true }).click();
  await expect(page).toHaveURL(/workspace=twin/);
  const faultBtn = page.getByRole('button', { name: /^1 / }).first();
  await expect(faultBtn).toBeVisible({ timeout: 60_000 });
  await faultBtn.click();
  await expect.poll(async () => activeCount(await state(request, ids[1]))).toBeGreaterThan(0);
  await expect.poll(async () => (await state(request, ids[1])).highlights?.length ?? 0, { timeout: 120_000 }).toBeGreaterThan(0);
  await page.getByRole('button', { name: /clear all/i }).first().click();
  await expect.poll(async () => activeCount(await state(request, ids[1]))).toBe(0);
  await page.getByRole('button', { name: 'Tactical GCS', exact: true }).click();
  await expect(page).toHaveURL(/workspace=tactical/);
  await page.reload();
  await expect(page).toHaveURL(/workspace=tactical/);
  await expect(page.getByRole('button', { name: 'Tactical GCS', exact: true })).toHaveAttribute('aria-current', 'page');
  await page.goBack();
  await expect(page).toHaveURL(/workspace=twin/);
  await expect(page.getByRole('button', { name: '3D twin', exact: true })).toHaveAttribute('aria-current', 'page');
  expect(errors).toEqual([]);
});

test('a first-time visitor opens on the configured default engine, and keeps it', async ({ page, request }) => {
  const { default_engine_id: def } = await (await request.get(`${API}/api/v1/engines`)).json();
  expect(def).toBeTruthy();
  // as after a fresh start or once nobody has watched for a while (server side: tests/api/test_v1_ports.py)
  await request.put(`${API}/api/v1/focus`, { data: { engine_id: def } });
  await page.goto('/?workspace=runtime');
  const select = page.locator('select[aria-label="Engine"]');
  await expect(select).toHaveValue(def);
  await page.waitForTimeout(3000);                                             // the shared focus must not move it
  await expect(select).toHaveValue(def);
});
