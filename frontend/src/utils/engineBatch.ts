/* Draws an engine in a few calls instead of one per part (D125). All parts that share a material are copied into one BatchedMesh
   (three r169, https://threejs.org/docs/#api/en/objects/BatchedMesh), so the graphics card gets one call per material.
   Every part stays in the scene under its own name, with its own box and matrix: highlights, X-ray, moving parts and the camera
   work on the parts as before. A part that gets another material (a lit fault, a clear housing) leaves its batch and is drawn by
   itself; when it gets its own material back it returns. When most parts change together (wireframe view, the film's X-ray) the
   batch changes with them. Part and batch read the same buffers, so nothing is stored twice. */
import { BatchedMesh, BufferGeometry, Group, Matrix4, Mesh, type Material, type Object3D, type Texture } from 'three';

type Part = { mesh: Mesh; id: number; toRoot: Matrix4; inside: boolean; seen: Material };
type Batch = { batch: BatchedMesh; base: Material; parts: Part[] };

export const isBatch = (o: Object3D): boolean => o.userData.isBatch === true;

/** Parts can share a batch when material, shadow flags and the layout of their points are the same. */
function kind(mesh: Mesh): string {
  const g = mesh.geometry;
  const layout = Object.entries(g.attributes).map(([name, a]) => `${name}${a.itemSize}${a.normalized}${a.array.constructor.name}`).sort();
  return [(mesh.material as Material).uuid, g.index ? 'indexed' : '', mesh.castShadow, mesh.receiveShadow, ...layout].join();
}

export class EngineBatch {
  readonly group = new Group();
  private batches: Batch[] = [];
  private readonly at = new Matrix4();

  constructor(private readonly root: Object3D) {
    root.updateWorldMatrix(true, true);
    const fromWorld = root.matrixWorld.clone().invert();
    const kinds = new Map<string, Mesh[]>();
    root.traverse((o) => {
      if (!(o instanceof Mesh) || Array.isArray(o.material) || o.material.transparent) return;
      const k = kind(o);
      kinds.set(k, [...(kinds.get(k) ?? []), o]);
    });
    for (const meshes of kinds.values()) this.batches.push(this.build(meshes, fromWorld));
    this.group.userData.isBatch = true;
    root.add(this.group);
    this.update();
  }

  get calls(): number { return this.batches.length; }

  private build(meshes: Mesh[], fromWorld: Matrix4): Batch {
    const base = meshes[0].material as Material;
    const points = meshes.reduce((n, m) => n + m.geometry.attributes.position.count, 0);
    const indices = meshes.reduce((n, m) => n + (m.geometry.index ? m.geometry.index.count : 0), 0);
    const batch = new BatchedMesh(meshes.length, points, indices, base);
    batch.userData.isBatch = true;
    batch.frustumCulled = false;                          // every part is checked by itself
    batch.castShadow = meshes[0].castShadow;
    batch.receiveShadow = meshes[0].receiveShadow;
    batch.raycast = () => {};
    let start = 0;
    const parts = meshes.map((mesh): Part => {
      const own = mesh.geometry;
      if (!own.boundingBox) own.computeBoundingBox();
      if (!own.boundingSphere) own.computeBoundingSphere();
      const id = batch.addInstance(batch.addGeometry(own));
      const count = own.index?.count ?? own.attributes.position.count;
      const shared = new BufferGeometry();                // the same buffers, only this part's stretch of them
      for (const [name, a] of Object.entries(batch.geometry.attributes)) shared.setAttribute(name, a);
      shared.setIndex(batch.geometry.index);
      shared.setDrawRange(start, count);
      shared.boundingBox = own.boundingBox;
      shared.boundingSphere = own.boundingSphere;
      start += count;
      mesh.geometry = shared;
      mesh.visible = false;
      const toRoot = mesh.parent ? fromWorld.clone().multiply(mesh.parent.matrixWorld) : new Matrix4();
      batch.setMatrixAt(id, this.at.multiplyMatrices(toRoot, mesh.matrix));
      return { mesh, id, toRoot, inside: true, seen: base };
    });
    for (const a of [...Object.values(batch.geometry.attributes), batch.geometry.index]) if (a && 'clearUpdateRanges' in a) a.clearUpdateRanges();
    this.group.add(batch);
    return { batch, base, parts };
  }

  /** Before each picture: which parts are in their batch, and where the moving ones stand. */
  update(): void {
    for (const { batch, base, parts } of this.batches) {
      let changed = false;
      for (const p of parts) {
        if (p.seen !== p.mesh.material) { p.seen = p.mesh.material as Material; changed = true; }
        if (!p.mesh.matrixAutoUpdate) batch.setMatrixAt(p.id, this.at.multiplyMatrices(p.toRoot, p.mesh.matrix));
      }
      if (!changed) continue;
      const count = new Map<Material, number>([[base, 0]]);
      for (const { seen } of parts) { const n = count.get(seen); count.set(seen, n === undefined ? 1 : n + 1); }
      const together = [...count].reduce((a, b) => (b[1] > a[1] ? b : a))[0];
      batch.material = together;
      for (const p of parts) {
        const inside = p.seen === together;
        if (inside !== p.inside) { batch.setVisibleAt(p.id, inside); p.inside = inside; }
        p.mesh.visible = !inside;
      }
    }
  }

  /** Frees the graphics memory. The model stays in main memory and is sent again when it is shown the next time. */
  release(): void {
    const seen = new Set<{ dispose: () => void }>();
    const material = (m: Material) => {
      seen.add(m);
      for (const value of Object.values(m)) if (value && typeof value === 'object' && (value as Texture).isTexture) seen.add(value as Texture);
    };
    this.root.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      seen.add(o.geometry);
      for (const m of [o.material, o.userData.thermalMat].flat()) if (m) material(m as Material);
    });
    for (const { batch, base } of this.batches) {
      material(base);
      if (batch.material !== base) material(batch.material as Material);
      const own = batch as unknown as Record<'_matricesTexture' | '_indirectTexture', Texture | null>;     // three has no public way to free only the graphics copy
      for (const t of [own._matricesTexture, own._indirectTexture]) if (t) seen.add(t);
    }
    seen.forEach((x) => x.dispose());
  }

  /** For good: the batches cannot be shown again. */
  dispose(): void {
    this.release();
    this.batches.forEach(({ batch }) => batch.dispose());
  }
}
