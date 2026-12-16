/* M6-07 end-to-end tests (Playwright 1.66, https://playwright.dev/docs/test-webserver). Boots the real backend (one
   simulation owner, shared mode, deterministic copilot) and the Vite dev server, then drives a real browser. */
import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  timeout: 120_000,
  expect: { timeout: 30_000 },
  fullyParallel: false,
  workers: 1,
  reporter: [['list']],
  use: { baseURL: 'http://localhost:5173', trace: 'retain-on-failure' },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'phone', use: { ...devices['Pixel 7'] }, grep: /@phone/ },
  ],
  webServer: [
    {
      command: 'python -m uvicorn backend.server.main:app --port 8000',
      cwd: '..',
      url: 'http://127.0.0.1:8000/ready',
      timeout: 240_000,
      reuseExistingServer: !process.env.CI,
      env: { ANUMAAN_LLM_PROVIDER: 'none', ANUMAAN_ISOLATION: 'shared', PYTHONUTF8: '1' },
    },
    { command: 'npm run dev', url: 'http://localhost:5173', timeout: 120_000, reuseExistingServer: !process.env.CI },
  ],
});
