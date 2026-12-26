import { expect, test } from '@playwright/test';

const API = 'http://127.0.0.1:8000';

test('3D twin: a slow answer for the previous engine never replaces the engine on screen', async ({ page, request }) => {
  const list = await (await request.get(`${API}/api/v1/engines`)).json();
  const def = list.default_engine_id as string;
  const other = (list.engines as { engine_id: string }[]).map((e) => e.engine_id).find((id) => id !== def)!;
  await request.put(`${API}/api/v1/focus`, { data: { engine_id: def } });
  let late = false;
  await page.route(`**/engines/${def}/components`, async (route) => {
    await new Promise((r) => setTimeout(r, 6000));
    await route.continue().catch(() => undefined);
    late = true;
  });
  const models: string[] = [];
  page.on('request', (r) => { if (new URL(r.url()).pathname.endsWith('.glb')) models.push(r.url()); });
  // the default engine's request must be under way before the switch, or there is no late answer to test
  const asked = page.waitForRequest(`**/engines/${def}/components`);
  await page.goto('/?workspace=twin');
  await asked;
  await page.locator('select[aria-label="Powerplant"]').selectOption(other);
  await expect.poll(() => models.some((u) => u.includes(other))).toBe(true);
  await expect.poll(() => late).toBe(true);
  await page.waitForTimeout(1500);
  expect(models.filter((u) => !u.includes(other))).toEqual([]);
  await request.put(`${API}/api/v1/focus`, { data: { engine_id: def } });
});
