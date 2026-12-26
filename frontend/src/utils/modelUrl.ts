// Models are cached by the browser for a year, so the address carries a hash of the model files (vite.config.ts):
// a changed model gets a new address, and nobody keeps an old model whose part names no longer match the highlights.
declare const __MODEL_VERSION__: string;

export const modelUrl = (path: string): string => (path.startsWith('/models/') ? `${path}?v=${__MODEL_VERSION__}` : path);
