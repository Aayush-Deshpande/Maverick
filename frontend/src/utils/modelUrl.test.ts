import { describe, expect, it } from 'vitest';
import { modelUrl } from './modelUrl';
import { ENGINE_MODELS } from '../components/survey/engineScene';

describe('modelUrl', () => {
  it('gives every cached model an address that changes with its content', () => {
    expect(modelUrl('/models/engine.glb')).toMatch(/^\/models\/engine\.glb\?v=\w+$/);
    for (const url of Object.values(ENGINE_MODELS)) expect(url).toMatch(/\.glb\?v=\w+$/);
  });
  it('leaves other addresses alone', () => {
    expect(modelUrl('/draco/draco_decoder.wasm')).toBe('/draco/draco_decoder.wasm');
  });
});
