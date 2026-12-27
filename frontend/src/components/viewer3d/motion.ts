/* Moving parts of an engine (D122): crankshaft, pistons, rods, camshafts, gears, propeller flange. The part list says how each
   one moves (configs/components, "motion"), written by the model builder that knows every axis. All angles follow from one
   crank angle, so gears mesh and pistons stay on their rods. Shown much slower than real: at 5,000 rpm nothing could be seen. */
import { Matrix4, Object3D, Quaternion, Vector3 } from 'three';

export type Motion =
  | { kind: 'spin'; point: number[]; axis: number[]; ratio: number }
  | { kind: 'piston' | 'rod'; point: number[]; axis: number[]; up: number[]; throw: number; rod: number; pin: number };

type Mover = { object: Object3D; motion: Motion; rest: Matrix4 };

export const SLOWER_THAN_REAL = 60;
const v = (a: number[]) => new Vector3(a[0], a[1], a[2]);

/** The transform of a part at a crank angle (radians), relative to how it stands in the model. */
export function partMatrix(m: Motion, crank: number): Matrix4 {
  const axis = v(m.axis);
  const p = v(m.point);
  if (m.kind === 'spin') {
    const turn = new Matrix4().makeRotationAxis(axis, crank * m.ratio);
    return new Matrix4().makeTranslation(p.x, p.y, p.z).multiply(turn).multiply(new Matrix4().makeTranslation(-p.x, -p.y, -p.z));
  }
  const up = v(m.up);
  const side = axis.clone().cross(up);
  const lift = m.pin * m.throw * Math.cos(crank);                         // crank pin above the shaft, and beside it
  const off = m.pin * m.throw * Math.sin(crank);
  const reach = Math.sqrt(m.rod * m.rod - off * off);                     // from the crank pin up to the piston pin
  if (m.kind === 'piston') {
    const d = up.clone().multiplyScalar(lift + reach - (m.pin * m.throw + m.rod));
    return new Matrix4().makeTranslation(d.x, d.y, d.z);
  }
  const from = p.clone().addScaledVector(up, m.pin * m.throw);
  const to = p.clone().addScaledVector(up, lift).addScaledVector(side, off);
  const lean = new Quaternion().setFromAxisAngle(axis, Math.asin(-off / m.rod));
  return new Matrix4().makeTranslation(to.x, to.y, to.z).multiply(new Matrix4().makeRotationFromQuaternion(lean))
    .multiply(new Matrix4().makeTranslation(-from.x, -from.y, -from.z));
}

export class EngineMotion {
  private movers: Mover[] = [];
  private crank = 0;

  constructor(root: Object3D, motions: Map<string, Motion>) {
    root.traverse((object) => {
      const motion = motions.get(object.name);
      if (!motion) return;
      object.updateMatrix();
      object.matrixAutoUpdate = false;
      this.movers.push({ object, motion, rest: object.matrix.clone() });
    });
  }

  get count(): number { return this.movers.length; }

  /** Turns the engine on by `seconds` at `rpm`. No speed reading, or an engine that stands: nothing moves. */
  advance(rpm: number | null | undefined, seconds: number): void {
    if (!this.movers.length || !rpm || rpm <= 0) return;
    this.crank = (this.crank + (rpm / 60 / SLOWER_THAN_REAL) * 2 * Math.PI * Math.min(seconds, 0.1)) % (2 * Math.PI * 1e4);
    for (const { object, motion, rest } of this.movers) {
      object.matrix.copy(partMatrix(motion, this.crank)).multiply(rest);
      object.matrixWorldNeedsUpdate = true;
    }
  }
}
