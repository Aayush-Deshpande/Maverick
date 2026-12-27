// Models are cached by the browser for a year, so the address carries a hash of the model files (vite.config.ts):
// a changed model gets a new address, and nobody keeps an old model whose part names no longer match the highlights.
declare const __MODEL_VERSION__: string;

/** A picture of the engine as the 3D view first shows it: same camera, same light. On screen until the model has arrived (D125). */
export const pictureUrl = (path: string): string => `${path.replace(/^\/models\/(.*)\.glb$/, '/images/engines/$1.webp')}?v=${__MODEL_VERSION__}`;

export const modelUrl = (path: string): string => (path.startsWith('/models/') ? `${path}?v=${__MODEL_VERSION__}` : path);
