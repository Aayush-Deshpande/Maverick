/* Makes the web copies of a finished engine model (D125).

   node scripts/assets/web_models/optimize.mjs [engine ...]          input: archive/web_models_raw/<engine>.glb (export_raw.py)
   assets/web/engines/<engine>.glb            the model every page shows: same parts, same triangles, nothing simplified

   Draco, not Meshopt: 2.5 times smaller on these models (912 iS 10.4 against 27.3 MB), and a new visitor waits for the download.
   Precision of the full model: points 14 bits (0.05 mm on the longest part), surface directions 10 bits (8 before: finer reflections). */
import { statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { NodeIO, Logger, PropertyType, Verbosity } from '@gltf-transform/core';
import { ALL_EXTENSIONS, KHRDracoMeshCompression } from '@gltf-transform/extensions';
import { dedup, prune, weld } from '@gltf-transform/functions';
import draco from 'draco3dgltf';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..', '..');
const ENGINES = ['rotax_912is', 'rotax_914', 'rotax_915is', 'austro_ae300', 'vrde_jayem_2_2l'];
const FULL = { POSITION: 14, NORMAL: 10, COLOR: 6, TEX_COORD: 11, GENERIC: 12 };           // colour: 40 shade levels are baked
const SHARED = { propertyTypes: [PropertyType.ACCESSOR, PropertyType.TEXTURE] };         // never materials or meshes: pages find them by name

const io = new NodeIO().setLogger(new Logger(Verbosity.WARN)).registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'draco3d.encoder': await draco.createEncoderModule() });

const primitives = (doc) => doc.getRoot().listMeshes().flatMap((m) => m.listPrimitives());
const triangles = (doc) => primitives(doc).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);

async function write(doc, path, quantizationBits) {
  // announce 32-bit point numbers: Draco may store more points than 16 bits can count, and readers believe the announcement
  for (const p of primitives(doc)) p.getIndices().setArray(new Uint32Array(p.getIndices().getArray()));
  doc.createExtension(KHRDracoMeshCompression).setRequired(true).setEncoderOptions({ method: KHRDracoMeshCompression.EncoderMethod.EDGEBREAKER, encodeSpeed: 0, decodeSpeed: 0, quantizationBits });
  writeFileSync(path, await io.writeBinary(doc));
  return statSync(path).size / 1e6;
}

async function full(engine) {
  const doc = await io.read(join(ROOT, 'archive/web_models_raw', `${engine}.glb`));
  const before = triangles(doc);
  await doc.transform(dedup(SHARED), prune({ keepAttributes: true, keepLeaves: true }), weld());
  if (triangles(doc) !== before) throw new Error(`${engine}: triangles changed`);
  return [before, await write(doc, join(ROOT, 'assets/web/engines', `${engine}.glb`), FULL)];
}

for (const engine of process.argv.length > 2 ? process.argv.slice(2) : ENGINES) {
  const [t, mb] = await full(engine);
  console.log(`${engine}: ${t} triangles, ${mb.toFixed(2)} MB`);
}
