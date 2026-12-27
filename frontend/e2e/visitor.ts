/* On a server with private simulations (ANUMAAN_ISOLATION=session) the test's own API calls and its pages must be the
   same visitor, or they look at different engines. A shared server ignores the id. */
import { test as base } from '@playwright/test';

export { expect, type APIRequestContext, type Page } from '@playwright/test';

export const VISITOR = 'e2e-visitor';

/** What a browser that has been here before has stored (same key as src/api/session.ts). */
export const visitorStorage = {
  cookies: [],
  origins: [{ origin: 'http://localhost:5173', localStorage: [{ name: 'anumaan_session_id', value: VISITOR }] }],
};

export const test = base.extend({
  request: async ({ playwright }, provide) => {
    const context = await playwright.request.newContext({ extraHTTPHeaders: { 'X-ANUMAAN-Session': VISITOR } });
    await provide(context);
    await context.dispose();
  },
});
