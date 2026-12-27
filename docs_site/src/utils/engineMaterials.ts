// Copy of frontend/src/utils/engineMaterials.ts, so the engines look the same here as in the application. Change both together.
import type * as THREE_NS from 'three';
import type { Material, MeshStandardMaterial, Object3D } from 'three';

/* One material treatment for every engine viewer (landing survey inset, console 3D view), matching the old
   apps/threejs_twin look: no stray baked glow, full reflections on metals, softer ones on paint/plastic so light
   parts keep their shading instead of washing out to white. */

const BAKED_WHITE_EMISSIVE = 0.35;   // near-white baked emissive without an emissive texture blows out the AE300/VRDE
const METALLIC = 0.4;                // above this a material is treated as metal
const METAL_ENV = 1.0;               // environment reflection strength on metals
const NON_METAL_ENV = 0.65;          // and on non-metals (old twin value)
export const ENGINE_ENV_INTENSITY = 1.0;    // scene.environmentIntensity used with the procedural studio

export function prepareEngineMaterials(root: Object3D): void {
  root.traverse((object) => {
    const mesh = object as Object3D & { isMesh?: boolean; material?: Material | Material[] };
    if (!mesh.isMesh || !mesh.material) return;
    for (const material of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) {
      const m = material as MeshStandardMaterial;
      if (!('envMapIntensity' in m)) continue;
      if (m.emissive && !m.emissiveMap && m.emissive.r > BAKED_WHITE_EMISSIVE && m.emissive.g > BAKED_WHITE_EMISSIVE
          && m.emissive.b > BAKED_WHITE_EMISSIVE) m.emissive.setHex(0x000000);
      m.envMapIntensity = m.metalness > METALLIC ? METAL_ENV : NON_METAL_ENV;
      m.needsUpdate = true;
    }
  });
}

const CEILING = 0.62, FLOOR_EDGE = 0.20, FLOOR = 0.10;   // brightness of the studio (linear)

/** Procedural photo studio for image-based lighting: grey walls that get lighter towards the ceiling, a darker floor, and
 *  soft boxes. Metal shows only what it reflects: a dark room made every engine black, a white one makes it white. Built
 *  in code, so no environment-map download or licence. Feed it to PMREMGenerator.fromScene. */
export function studioEnvironment(THREE: typeof THREE_NS): THREE_NS.Scene {
  const scene = new THREE.Scene();
  const walls = new THREE.BoxGeometry(12, 8, 12);
  const shade: number[] = [];
  for (let i = 0; i < walls.attributes.position.count; i++) {
    const level = walls.attributes.position.getY(i) > 0 ? CEILING : FLOOR_EDGE;
    shade.push(level, level * 1.02, level * 1.06);
  }
  walls.setAttribute('color', new THREE.Float32BufferAttribute(shade, 3));
  const room = new THREE.Mesh(walls, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide }));
  room.position.y = 2;
  scene.add(room);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(12, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color().setScalar(FLOOR) }));
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -1.9;
  scene.add(floor);
  // [width, height, x, y, z, radiance]: soft boxes like a product-photography set
  const panels: Array<[number, number, number, number, number, number]> = [
    [7, 5, 0, 5.9, 0, 7],       // overhead
    [4, 5, -5.9, 2.4, 2, 6],    // key, left front
    [3, 5, 5.9, 2.4, -2, 4.5],  // rim, right back
    [7, 1.6, 0, 2.2, -5.9, 3],  // back strip
    [5, 2.4, 1, 1.8, 5.9, 3],   // fill from the camera side
  ];
  for (const [w, h, x, y, z, radiance] of panels) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color().setScalar(radiance) }));
    m.position.set(x, y, z);
    m.lookAt(0, 0, 0);
    scene.add(m);
  }
  return scene;
}

/** Free the studio scene's geometry and materials once PMREM has baked it. */
export function disposeEnvironment(scene: THREE_NS.Scene): void {
  scene.traverse((o) => {
    const mesh = o as THREE_NS.Mesh;
    if (!mesh.isMesh) return;
    mesh.geometry.dispose();
    (mesh.material as THREE_NS.Material).dispose();
  });
}
