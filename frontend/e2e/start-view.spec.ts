import { expect, test } from './visitor';

const API = 'http://127.0.0.1:8000';

test('3D twin: the picture of the engine gives way to the live model, for every engine', async ({ page, request }) => {
  const errors: string[] = [];
  page.on('pageerror', (e) => errors.push(e.message));
  const list = await (await request.get(`${API}/api/v1/engines`)).json();
  await page.goto('/?workspace=twin');
  for (const { engine_id: id } of list.engines as { engine_id: string }[]) {
    await request.put(`${API}/api/v1/focus`, { data: { engine_id: id } });
    const picture = page.locator(`img[src*="/images/engines/${id}.webp"]`);
    await expect(picture).toHaveClass(/opacity-0/, { timeout: 40_000 });
    expect(await picture.evaluate((i: HTMLImageElement) => i.naturalWidth)).toBeGreaterThan(1000);
    await page.waitForTimeout(400);
    await page.screenshot({ path: `test-results/start-${id}.png` });
  }
  expect(errors).toEqual([]);
  await request.put(`${API}/api/v1/focus`, { data: { engine_id: list.default_engine_id } });
});
