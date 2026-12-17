/* Shared request helpers for components that call /api/v1. Responses are `unknown` until the caller narrows them
   to the shape it reads (the generated StateMessage type covers the socket; REST payloads are narrowed locally). */
export type ApiFn = (path: string, method: string, body?: unknown) => Promise<unknown>;

/** Human-readable text for a caught value (fetch / JSON / validation errors). */
export function errorText(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}
