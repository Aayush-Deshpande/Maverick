import { expect, test } from '@playwright/test';

const API = 'http://127.0.0.1:8000';

test('3D twin: a failed download is tried again, and the faulty part still lights up', async ({ page, request }) => {
  const def = (await (await request.get(`${API}/api/v1/engines`)).json()).default_engine_id as string;
  await request.put(`${API}/api/v1/focus`, { data: { engine_id: def } });
  let parts = 0;
  let model = 0;
  await page.route(`**/engines/${def}/components`, (route) => (++parts === 1 ? route.abort() : route.continue()));
  await page.route('**/models/*.glb*', (route) => (++model === 1 ? route.abort() : route.continue()));
  await page.goto('/?workspace=twin');
  await expect.poll(() => parts, { timeout: 20_000 }).toBeGreaterThan(1);
  await expect.poll(() => model, { timeout: 20_000 }).toBeGreaterThan(1);
  const fault = await request.post(`${API}/api/v1/engines/${def}/faults`, { data: { fault_id: 'F23', source: 'test' } });
  expect(fault.ok()).toBeTruthy();
  await expect(page.locator('[data-highlighted-nodes]').first()).not.toHaveAttribute('data-highlighted-nodes', '', { timeout: 30_000 });
  await expect(page.getByText(/3D model unavailable/)).toHaveCount(0);
  await request.delete(`${API}/api/v1/engines/${def}/faults`);
});
