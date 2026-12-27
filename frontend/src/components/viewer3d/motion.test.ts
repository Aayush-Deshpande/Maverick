import { describe, expect, it } from 'vitest';
import { Object3D, Vector3 } from 'three';
import austro from '../../../../configs/components/austro_ae300.json';
import vrde from '../../../../configs/components/vrde_jayem_2_2l.json';
import { EngineMotion, partMatrix, type Motion } from './motion';

const THROW = 0.046, ROD = 0.15;
const base = { point: [0, 0, 0], axis: [1, 0, 0], up: [0, 1, 0], throw: THROW, rod: ROD };
const at = (m: Motion, angle: number, p: Vector3) => p.clone().applyMatrix4(partMatrix(m, angle));

describe('moving parts', () => {
  for (const pin of [1, -1]) {
    it(`keeps piston, rod and crank pin together all the way round (pin ${pin})`, () => {
      const crank: Motion = { kind: 'spin', point: [0, 0, 0], axis: [1, 0, 0], ratio: 1 };
      const crankPin = new Vector3(0, pin * THROW, 0);
      const pistonPin = new Vector3(0, pin * THROW + ROD, 0);
      for (let k = 0; k <= 24; k++) {
        const a = (k / 24) * 2 * Math.PI;
        expect(at({ ...base, kind: 'rod', pin }, a, crankPin).distanceTo(at(crank, a, crankPin))).toBeLessThan(1e-9);
        expect(at({ ...base, kind: 'rod', pin }, a, pistonPin).distanceTo(at({ ...base, kind: 'piston', pin }, a, pistonPin))).toBeLessThan(1e-9);
      }
      const travel = [0, Math.PI].map((a) => at({ ...base, kind: 'piston', pin }, a, pistonPin).y);
      expect(Math.abs(travel[0] - travel[1])).toBeCloseTo(2 * THROW, 9);
    });
  }

  it('stands still without an engine speed', () => {
    const root = new Object3D(); const part = new Object3D(); part.name = 'crank'; root.add(part);
    const m = new EngineMotion(root, new Map([['crank', { kind: 'spin', point: [0, 0, 0], axis: [1, 0, 0], ratio: 1 }]]));
    for (const rpm of [null, undefined, 0]) m.advance(rpm, 0.05);
    expect(part.matrix.equals(new Object3D().matrix)).toBe(true);
    m.advance(3000, 0.05);
    expect(part.matrix.equals(new Object3D().matrix)).toBe(false);
  });

  it('turns the propeller with the real reduction of each engine', () => {
    const ratio = (d: typeof austro | typeof vrde) => {
      const c = (d.components as { component_id: string; motion?: Record<string, { ratio?: number }> }[]).find((x) => x.component_id === 'prop_flange');
      return Math.abs(Object.values(c?.motion ?? {})[0]?.ratio ?? 0);
    };
    expect(1 / ratio(austro)).toBeCloseTo(1.69, 2);                     // EASA TCDS E.200
    expect(1 / ratio(vrde)).toBeCloseTo(1.65, 2);
  });
});
