import { expect, test } from '@playwright/test';

const API = 'http://127.0.0.1:8000';

for (const key of ['z', 'x']) {
  test(`3D twin: ${key.toUpperCase()} pressed before the server has answered still clears the fault`, async ({ page, request }) => {
    await page.goto('/?workspace=twin');
    await expect(page.getByRole('button', { name: /^1 / }).first()).toBeVisible({ timeout: 60_000 });
    const focus = (await (await request.get(`${API}/api/v1/focus`)).json()).engine_id;
    const active = async () => ((await (await request.get(`${API}/api/v1/engines/${focus}/state`)).json()).active_faults ?? []).length;
    let answered = false;
    await page.route('**/faults', async (route) => {
      if (route.request().method() !== 'POST') return route.continue();
      const reply = await route.fetch();
      await new Promise((r) => setTimeout(r, 1500));
      answered = true;
      return route.fulfill({ response: reply });
    });
    // both keys in one instant: neither the reply nor the live state is here yet
    await page.evaluate((k) => ['1', k].forEach((key) => window.dispatchEvent(new KeyboardEvent('keydown', { key }))), key);
    await expect.poll(() => answered).toBe(true);
    await page.waitForTimeout(1000);
    await expect.poll(active).toBe(0);
  });
}
