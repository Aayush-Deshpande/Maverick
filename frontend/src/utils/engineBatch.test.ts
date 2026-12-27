import { describe, expect, it } from 'vitest';
import { BatchedMesh, Box3, BoxGeometry, Group, Mesh, MeshStandardMaterial, type Object3D } from 'three';
import { EngineBatch, isBatch } from './engineBatch';

function engine() {
  const steel = new MeshStandardMaterial(), rubber = new MeshStandardMaterial();
  const root = new Group();
  for (let i = 0; i < 6; i++) {
    const part = new Mesh(new BoxGeometry(1, 1 + i, 1), i < 4 ? steel : rubber);
    part.name = `part_${i}`;
    part.position.x = i * 3;
    root.add(part);
  }
  const boxes = root.children.map((o) => new Box3().setFromObject(o));
  const batch = new EngineBatch(root);
  const part = (i: number) => root.getObjectByName(`part_${i}`) as Mesh;
  const drawn = () => { let n = 0; root.traverse((o: Object3D) => { if (o instanceof Mesh && o.visible && !isBatch(o)) n++; }); return n; };
  const batches = batch.group.children as BatchedMesh[];
  return { root, batch, batches, part, drawn, boxes, steel };
}

describe('EngineBatch', () => {
  it('draws one batch per material and keeps every part, its name and its box', () => {
    const { batch, part, drawn, boxes } = engine();
    expect(batch.calls).toBe(2);
    expect(drawn()).toBe(0);
    boxes.forEach((box, i) => expect(new Box3().setFromObject(part(i)).equals(box)).toBe(true));
  });

  it('a lit part leaves its batch and returns with its own material', () => {
    const { batch, batches, part, drawn, steel } = engine();
    part(1).material = new MeshStandardMaterial();
    batch.update();
    expect(drawn()).toBe(1);
    expect(part(1).visible).toBe(true);
    expect(batches[0].getVisibleAt(1)).toBe(false);
    part(1).material = steel;
    batch.update();
    expect(drawn()).toBe(0);
    expect(batches[0].getVisibleAt(1)).toBe(true);
  });

  it('a view that changes every part keeps the batches', () => {
    const { batch, batches, root, drawn } = engine();
    const ghost = new MeshStandardMaterial({ transparent: true });
    root.traverse((o) => { if (o instanceof Mesh && !isBatch(o)) o.material = ghost; });
    batch.update();
    expect(drawn()).toBe(0);
    expect(batches.every((b) => b.material === ghost)).toBe(true);
  });

  it('moving parts move in the batch', () => {
    const { batch, batches, part } = engine();
    part(2).matrixAutoUpdate = false;
    part(2).matrix.makeTranslation(0, 9, 0);
    batch.update();
    const at = part(2).matrix.clone();
    batches[0].getMatrixAt(2, at);
    expect(at.elements[13]).toBe(9);
  });
});
