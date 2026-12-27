/* M6-07 end-to-end tests (Playwright 1.66, https://playwright.dev/docs/test-webserver). Boots the real backend (one
   simulation owner, shared mode, deterministic copilot) and the Vite dev server, then drives a real browser. */
import { defineConfig, devices } from '@playwright/test';
import { visitorStorage } from './e2e/visitor';

// headless Chromium draws WebGL in software (SwiftShader) by default, so the 3D views starve the page far beyond what a
// user's browser does; on Windows use the real GPU through ANGLE/D3D11 (https://chromium.googlesource.com/chromium/src/+/main/docs/gpu/using-gpu-hardware-in-headless-chrome.md)
const gpu = process.platform === 'win32' ? { launchOptions: { args: ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist'] } } : {};

export default defineConfig({
  testDir: './e2e',
  timeout: 120_000,
  expect: { timeout: 30_000 },
  fullyParallel: false,
  workers: 1,
  reporter: [['list']],
  use: { baseURL: 'http://localhost:5173', storageState: visitorStorage, trace: 'retain-on-failure' },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'], ...gpu } },
    { name: 'phone', use: { ...devices['Pixel 7'], ...gpu }, grep: /@phone/ },
  ],
  webServer: [
    {
      command: 'python -m uvicorn backend.server.main:app --port 8000',
      cwd: '..',
      url: 'http://127.0.0.1:8000/ready',
      timeout: 240_000,
      reuseExistingServer: !process.env.CI,
      env: { ANUMAAN_LLM_PROVIDER: 'none', ANUMAAN_ISOLATION: process.env.E2E_ISOLATION ?? 'shared', ANUMAAN_OVERFLOW: 'common', PYTHONUTF8: '1' },
    },
    { command: 'npm run dev', url: 'http://localhost:5173', timeout: 120_000, reuseExistingServer: !process.env.CI },
  ],
});
