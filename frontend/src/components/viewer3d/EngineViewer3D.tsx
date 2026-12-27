import { Component, Suspense, useCallback, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import type { ApiFn } from '../../api/types';
import { Canvas, events as pointerEvents, useFrame, useThree } from '@react-three/fiber';
import { Bounds, ContactShadows, OrbitControls, useBounds, useGLTF } from '@react-three/drei';
import { Box3, Color, GreaterDepth, Mesh, MeshBasicMaterial, PMREMGenerator, Ray, Vector3, type BufferGeometry, type Material, type MeshStandardMaterial, type Object3D } from 'three';
import * as THREE from 'three';
import { Box, Flame, Radio, ScanLine } from 'lucide-react';
import type { Highlight } from '../../api/state';
import { LEVEL_COLOUR, focusNodes, highlightMap, type HighlightLevel } from './highlights';
import { modelUrl, pictureUrl } from '../../utils/modelUrl';
import { EngineBatch, isBatch } from '../../utils/engineBatch';
import { componentLabel, useLabels } from '../../utils/labels';
import { ENGINE_ENV_INTENSITY, disposeEnvironment, prepareEngineMaterials, studioEnvironment } from '../../utils/engineMaterials';
import {
  createClearHousingMaterial,
  createGlassCasingMaterial,
  createGhostOverlayMaterial,
  createSmokedCasingMaterial,
  createThermalHeatmapMaterial,
  updateThermalMaterial,
} from '../../utils/engineShaders';
import { classifyNode, findCylinderNumber } from '../../utils/engineComponents';
import { EngineMotion, type Motion } from './motion';
import { DPR, FrameBudget, restAfter, type DrawLevel } from './frameBudget';
import ThermalLegend, { cylinderReading, hottest, type RawReadingValue } from './ThermalLegend';
import InfoTooltip from '../InfoTooltip';

type Manifest = {
  model_url: string;
  representative_geometry: string | null;
  view?: { azimuth_deg: number; elevation_deg: number } | null;     // where the camera starts
  components: Array<{ component_id: string; nodes: string[]; subsystem?: string; cylinder?: number | null; glass?: boolean; motion?: Record<string, Motion> }>;
};

export type InjectedPart = { component_id: string; reason: string };
const EGT_COLD = 200;                   // lower end of the exhaust colour scale, deg C (a diesel cruises near 400)

export type EngineViewMode = 'solid' | 'glass' | 'thermal' | 'ghost';

type Props = {
  engineId: string | null;
  highlights: Highlight[] | undefined;
  injected?: InjectedPart[];                               // training mode only (D56): drawn as INJECTED
  api: ApiFn;
  fill?: boolean;                                          // 3D twin view: the engine fills its container
  focusSignal?: number;                                    // increments -> fly to the faulty part (keyboard F)
  bare?: boolean;                                          // canvas only (the 3D twin overlays its own header/legend)
  autoRotate?: boolean;                                    // default true: cinematic auto-rotation like docs_site
  readings?: Record<string, RawReadingValue> | null;
  viewMode?: EngineViewMode;
  onViewModeChange?: (mode: EngineViewMode) => void;
};

/** The library's pointer events, but safe when the view is closed while it is still starting: its element is gone then,
 *  and the library would call addEventListener on null (a page error on quick tab changes). */
export const safePointerEvents: typeof pointerEvents = (store) => {
  const manager = pointerEvents(store);
  return { ...manager, connect: (target) => { if (target) manager.connect?.(target); } };
};

const DRACO_PATH = '/draco/';                             // decoder files shipped in frontend/public/draco
const EMISSIVE_INTENSITY = 0.9;
const PULSE_PEAK = 2.2;                                  // peak glow of a highlighted part while it pulses
const HIDDEN_GLOW = 0.65;                                 // opacity of a highlighted part where other parts cover it
const PULSE_HZ = 1.2;                                    // highlighted parts breathe at this rate (P Part 6 X2)
const PULSE_MIN = 0.1;                                   // ...between this share of the peak glow and the peak
const ORBIT_DISTANCE = 2.2;                               // fault view: comfortable distance keeping the engine in view
const LOOK_AT = new Vector3(0, 0.05, 0);
const USUAL_START = new Vector3(1.65, 1.1, 2.0);
/** Where the camera starts: every engine shows its propeller side first. */
function startOf(view: Manifest['view']): Vector3 {
  if (!view) return USUAL_START;
  return new Vector3().setFromSphericalCoords(USUAL_START.distanceTo(LOOK_AT), THREE.MathUtils.degToRad(90 - view.elevation_deg), THREE.MathUtils.degToRad(view.azimuth_deg)).add(LOOK_AT);
}
const VIEW_DIRECTIONS = 16;
const ORBIT_LIFT = 0.35;                                 // ...seen slightly from above

/** Image-based lighting from the shared procedural studio (utils/engineMaterials; no HDR download). */
function RoomEnv() {
  const { gl, scene } = useThree();
  useEffect(() => {
    const pmrem = new PMREMGenerator(gl);
    const room = studioEnvironment(THREE);
    const env = pmrem.fromScene(room, 0.04).texture;
    scene.environment = env;
    scene.environmentIntensity = ENGINE_ENV_INTENSITY;
    disposeEnvironment(room);
    return () => { scene.environment = null; env.dispose(); pmrem.dispose(); };
  }, [gl, scene]);
  return null;
}

/** The loaded model, made ready once: scaled, with the shared engine material treatment, drawn in batches. */
function prepare(root: Object3D): EngineBatch {
  if (root.userData.engineBatch) return root.userData.engineBatch as EngineBatch;
  // Normalize scale and center to match docs_site / standard CAD presentation
  const box = new Box3().setFromObject(root);
  const center = box.getCenter(new Vector3());
  const size = box.getSize(new Vector3());
  const maxDim = Math.max(size.x, size.y, size.z);
  const scale = 1.30 / Math.max(maxDim, Number.EPSILON);

  root.scale.setScalar(scale);
  root.position.x = -center.x * scale + 0.14;
  root.position.y = -center.y * scale + 0.05;
  root.position.z = -center.z * scale;
  root.userData.floor = (box.min.y - center.y) * scale + 0.05 - 0.004;      // where the engine stands: its shadow
  root.updateWorldMatrix(true, true);

  root.traverse((o) => {
    if (!(o instanceof Mesh) || Array.isArray(o.material)) return;
    o.userData.baseMaterial = o.material;
  });
  prepareEngineMaterials(root);
  root.userData.engineBatch = new EngineBatch(root);
  return root.userData.engineBatch as EngineBatch;
}

/** The engine leaves the screen: its graphics memory is freed and every part gets its own material back. The last few engines
 *  stay decoded in main memory, so going back to one is quick; older ones are forgotten. */
const KEEP_DECODED = 2;
const leftBehind: string[] = [];
function putAway(url: string, root: Object3D): void {
  (root.userData.engineBatch as EngineBatch).release();
  root.traverse((o) => {
    if (!(o instanceof Mesh) || !o.userData.baseMaterial) return;
    o.material = o.userData.baseMaterial as Material;
    delete o.userData.isHighlight;
    delete o.userData.thermalMat;
    const ghost = o.userData.glowThrough as Mesh | undefined;
    if (ghost) ghost.visible = false;
  });
  leftBehind.push(url);
  while (leftBehind.length > KEEP_DECODED) useGLTF.clear(leftBehind.shift()!);
}

/** The cylinder's own CHT/EGT, else the hottest cylinder; null = NO DATA. */
function thermalTemp(readings: Record<string, RawReadingValue> | null | undefined, exhaust: boolean, cyl: number | null): number | null {
  const kind = exhaust ? 'egt' : 'cht';
  return (cyl ? cylinderReading(readings, kind, cyl) : null) ?? hottest(readings, kind);
}

type ThermalMeshTarget = {
  mesh: Mesh;
  mat: MeshStandardMaterial;
  isExhaust: boolean;
  cyl: number | null;
};

type FadingMeshTarget = {
  mesh: Mesh;
  mat: MeshStandardMaterial;
  base: Material;
};

/** From where the part is best seen: as few other parts as possible in between, and else from the side it is on. */
function clearestView(root: Object3D, names: Set<string>, part: Vector3, outward: Vector3): Vector3 {
  const others: Box3[] = [];
  root.traverse((o) => { if (o instanceof Mesh && !names.has(o.name) && !o.userData.isGlowThrough && !isBatch(o)) others.push(new Box3().setFromObject(o)); });
  let best = new Vector3(), bestScore = Infinity;
  for (let k = 0; k < VIEW_DIRECTIONS; k++) {
    const d = outward.clone().applyAxisAngle(new Vector3(0, 1, 0), (k / VIEW_DIRECTIONS) * 2 * Math.PI);
    const eye = new Vector3(0, 0.05 + ORBIT_LIFT, 0).addScaledVector(d, ORBIT_DISTANCE);
    const ray = new Ray(eye, part.clone().sub(eye).normalize());
    const reach = eye.distanceTo(part);
    const hit = new Vector3();
    const between = others.filter((b) => !b.containsPoint(part) && ray.intersectBox(b, hit) && hit.distanceTo(eye) < reach).length;
    const score = between + 3 * (1 - d.dot(outward));
    if (score < bestScore) { bestScore = score; best = eye; }
  }
  return best;
}

/** The same part drawn once more, only where something stands in front of it: a fault inside the engine stays visible. */
function glowThrough(mesh: Mesh, colour: string): MeshBasicMaterial {
  let ghost = mesh.userData.glowThrough as Mesh<BufferGeometry, MeshBasicMaterial> | undefined;
  if (!ghost) {
    ghost = new Mesh(mesh.geometry, new MeshBasicMaterial({ transparent: true, depthWrite: false, depthFunc: GreaterDepth, toneMapped: false }));
    ghost.userData.isGlowThrough = true;
    ghost.renderOrder = 10;
    ghost.raycast = () => {};
    mesh.userData.glowThrough = ghost;
    mesh.add(ghost);
  }
  ghost.material.color.set(colour);
  ghost.visible = true;
  return ghost.material;
}

/** Apply view mode materials and highlight colours; restore original materials otherwise. */
function applyMaterialsAndHighlights(
  root: Object3D,
  levels: Map<string, HighlightLevel>,
  viewMode: EngineViewMode,
  manifest: Manifest | null,
  readings?: Record<string, RawReadingValue> | null,
  sharedGlass?: Material,
  sharedSmoked?: Material,
  sharedGhost?: Material
): { lit: string[]; glowing: MeshStandardMaterial[]; hidden: MeshBasicMaterial[]; fading: FadingMeshTarget[]; thermalTargets: ThermalMeshTarget[] } {
  const lit: string[] = [];
  const glowing: MeshStandardMaterial[] = [];
  const hidden: MeshBasicMaterial[] = [];
  const fading: FadingMeshTarget[] = [];
  const thermalTargets: ThermalMeshTarget[] = [];

  // Build O(1) node -> component metadata lookup map
  const compMap = new Map<string, Manifest['components'][number]>();
  const namesItsGlass = manifest?.components.some((c) => c.glass) ?? false;     // models with real insides say which housings to look through
  if (manifest?.components) {
    for (const c of manifest.components) {
      for (const nodeName of c.nodes ?? []) {
        compMap.set(nodeName, c);
      }
    }
  }

  const paint = (obj: Object3D, inheritedLevel: HighlightLevel | undefined) => {
    if (obj.userData.isGlowThrough || isBatch(obj)) return;
    const here = levels.get(obj.name) ?? inheritedLevel;
    if (levels.has(obj.name)) lit.push(obj.name);

    if (obj instanceof Mesh) {
      const base = (obj.userData.baseMaterial ??= obj.material) as Material;
      const comp = compMap.get(obj.name);
      const category = classifyNode(obj.name, comp?.component_id, comp?.subsystem, comp?.cylinder);
      const cyl = findCylinderNumber(obj.name, comp?.component_id, comp?.cylinder);

      const ghost = obj.userData.glowThrough as Mesh | undefined;
      if (ghost) ghost.visible = false;
      if (here) {
        hidden.push(glowThrough(obj, LEVEL_COLOUR[here]));
        // Diagnosis/Anomaly highlight takes absolute visual precedence
        const m = (base as MeshStandardMaterial).clone();
        if ('emissive' in m) {
          m.emissive = new Color(LEVEL_COLOUR[here]);
          m.emissiveIntensity = EMISSIVE_INTENSITY;
          glowing.push(m);
        }
        if (obj.userData.isHighlight) (obj.material as Material).dispose();       // the glow of the level before
        obj.userData.isHighlight = true;
        obj.material = m;
      } else if (obj.userData.isHighlight && obj.material && 'emissive' in (obj.material as MeshStandardMaterial)) {
        // Smoothly fade out previously glowing fault highlight
        fading.push({ mesh: obj, mat: obj.material as MeshStandardMaterial, base });
      } else if (viewMode === 'solid') {
        if (obj.material !== base) obj.material = base;
      } else if (viewMode === 'glass') {
        if (namesItsGlass ? comp?.glass : category === 'casing') {
          obj.material = sharedGlass ?? base;
        } else {
          if (obj.material !== base) obj.material = base;
        }
      } else if (viewMode === 'thermal') {
        if (category === 'casing') {
          obj.material = sharedSmoked ?? base;
        } else if (category === 'internal') {
          const temp = thermalTemp(readings, false, cyl);
          if (temp === null) { obj.material = base; obj.children.forEach((c) => paint(c, here)); return; }   // NO DATA: plain metal, never an invented temperature
          const mat = (obj.userData.thermalMat ??= createThermalHeatmapMaterial(temp, 50, 140, false));
          updateThermalMaterial(mat, temp, 50, 140, false);
          obj.material = mat;
          thermalTargets.push({ mesh: obj, mat, isExhaust: false, cyl });
        } else if (category === 'exhaust') {
          const temp = thermalTemp(readings, true, cyl);
          if (temp === null) { obj.material = base; obj.children.forEach((c) => paint(c, here)); return; }
          const mat = (obj.userData.thermalMat ??= createThermalHeatmapMaterial(temp, EGT_COLD, 950, true));
          updateThermalMaterial(mat, temp, EGT_COLD, 950, true);
          obj.material = mat;
          thermalTargets.push({ mesh: obj, mat, isExhaust: true, cyl });
        } else {
          if (obj.material !== base) obj.material = base;
        }
      } else if (viewMode === 'ghost') {
        obj.material = sharedGhost ?? base;
      }
    }

    obj.children.forEach((c) => paint(c, here));
  };

  paint(root, undefined);
  return { lit, glowing, hidden, fading, thermalTargets };
}

function Model({
  url,
  levels,
  onLit,
  focusRequest,
  autoRotateEnabled,
  viewMode,
  manifest,
  readings,
  framed,
  onShown,
}: {
  url: string;
  levels: Map<string, HighlightLevel>;
  onLit: (n: string[]) => void;
  focusRequest: number;
  autoRotateEnabled: boolean;
  viewMode: EngineViewMode;
  manifest: Manifest | null;
  readings?: Record<string, RawReadingValue> | null;
  framed: { current: string };                             // what the camera already looks at: the full model must not move it again
  onShown: (floor: number) => void;                        // the model is in the picture; where it stands
}) {
  const { scene: root } = useGLTF(url, DRACO_PATH);
  const batch = useMemo(() => prepare(root), [root]);
  useEffect(() => {
    const again = leftBehind.indexOf(url);
    if (again >= 0) leftBehind.splice(again, 1);
    onShown(root.userData.floor as number);
    return () => putAway(url, root);
  }, [url, root, onShown]);
  const glowing = useRef<MeshStandardMaterial[]>([]);
  const hidden = useRef<MeshBasicMaterial[]>([]);
  const fading = useRef<FadingMeshTarget[]>([]);
  const thermalTargets = useRef<ThermalMeshTarget[]>([]);
  const rotateTimer = useRef<number | null>(null);
  const bounds = useBounds();
  const get = useThree((st) => st.get);

  // Shared singleton materials for performance
  const motion = useMemo(() => {
    const all = new Map<string, Motion>();
    for (const c of manifest?.components ?? []) for (const [node, m] of Object.entries(c.motion ?? {})) all.set(node, m);
    return new EngineMotion(root, all);
  }, [root, manifest]);
  const rpm = useRef<number | null>(null);
  useEffect(() => { const r = readings?.rpm; rpm.current = typeof r === 'number' ? r : r?.value ?? null; }, [readings]);
  const hasInsides = manifest?.components.some((c) => c.glass) ?? false;
  const glassMat = useMemo(() => (hasInsides ? createClearHousingMaterial() : createGlassCasingMaterial()), [hasInsides]);
  const smokedMat = useMemo(() => createSmokedCasingMaterial(), []);
  const ghostMat = useMemo(() => createGhostOverlayMaterial(), []);

  useEffect(() => {
    const r = applyMaterialsAndHighlights(root, levels, viewMode, manifest, readings, glassMat, smokedMat, ghostMat);
    glowing.current = r.glowing;
    hidden.current = r.hidden;
    fading.current = r.fading;
    thermalTargets.current = r.thermalTargets;
    onLit(r.lit);
    // readings left out on purpose: re-applying every material at 20 Hz is costly; thermal colours update per frame
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [root, levels, viewMode, manifest, glassMat, smokedMat, ghostMat, onLit]);

  // Update dynamic thermal shaders when live readings tick
  useEffect(() => {
    if (viewMode !== 'thermal') return;
    for (const t of thermalTargets.current) {
      const temp = thermalTemp(readings, t.isExhaust, t.cyl);
      if (temp === null) { t.mesh.material = (t.mesh.userData.baseMaterial as Material) ?? t.mesh.material; continue; }
      t.mesh.material = t.mat;
      updateThermalMaterial(t.mat, temp, t.isExhaust ? EGT_COLD : 50, t.isExhaust ? 950 : 140, t.isExhaust);
    }
  }, [readings, viewMode]);

  useFrame(({ clock }, delta) => {
    motion.advance(rpm.current, delta);
    // Pulse: the eye finds the faulty part at once
    const k = PULSE_MIN + (1 - PULSE_MIN) * (0.5 + 0.5 * Math.sin(clock.elapsedTime * 2 * Math.PI * PULSE_HZ));
    for (const m of glowing.current) m.emissiveIntensity = PULSE_PEAK * k;
    for (const m of hidden.current) m.opacity = HIDDEN_GLOW * Math.max(k, 0.3);

    // Smoothly decay unhighlighted materials back to baseline
    if (fading.current.length > 0) {
      const activeFading: FadingMeshTarget[] = [];
      for (const item of fading.current) {
        item.mat.emissiveIntensity = THREE.MathUtils.damp(item.mat.emissiveIntensity, 0, 7, delta);
        if (item.mat.emissiveIntensity > 0.02) {
          activeFading.push(item);
        } else {
          item.mat.dispose();
          item.mesh.material = item.base;
          delete item.mesh.userData.isHighlight;
        }
      }
      fading.current = activeFading;
    }
    batch.update();
  });

  const target = useMemo(() => focusNodes(levels).join('|'), [levels]);
  useEffect(() => {
    if (rotateTimer.current) {
      window.clearTimeout(rotateTimer.current);
      rotateTimer.current = null;
    }

    const view = `${manifest?.model_url}|${target}|${focusRequest}`;
    const move = framed.current !== view;
    const start = startOf(manifest?.view);
    // another engine: the camera is at its place at once, as in the picture shown before
    if (!framed.current.startsWith(`${manifest?.model_url}|`)) get().camera.position.copy(start);
    framed.current = view;
    const names = new Set(target ? target.split('|') : []);
    const box = new Box3();
    root.traverse((o) => { if (names.has(o.name)) box.expandByObject(o); });
    const controls = get().controls as unknown as { autoRotate: boolean; autoRotateSpeed: number; target: Vector3 } | null;

    if (box.isEmpty()) {
      // Clear/Reset/Nominal state:
      // Pause rotation while camera smoothly flies back to overview
      if (controls) {
        controls.autoRotate = false;
        if (autoRotateEnabled) {
          rotateTimer.current = window.setTimeout(() => {
            if (controls) {
              controls.autoRotate = true;
              controls.autoRotateSpeed = 0.8;
            }
          }, 950);
        }
      }
      // Smoothly animate back to default hero overview framing, looking at engine center
      if (move) bounds.moveTo(start).lookAt({ target: [0, 0.05, 0] });
    } else {
      // Fault injected:
      // Position camera along the vector facing the faulty part, looking towards the engine center
      // so the rotation axis stays concentric with the engine center of mass (just like docs_site!)
      const part = box.getCenter(new Vector3());
      const out = part.clone().sub(new Vector3(0, 0.05, 0));
      out.y = 0;
      if (out.lengthSq() < 1e-9) out.set(1, 0, 1);
      out.normalize();
      if (move) bounds.moveTo(clearestView(root, names, part, out)).lookAt({ target: [0, 0.05, 0] });

      if (controls) {
        controls.autoRotate = false;
        if (autoRotateEnabled) {
          rotateTimer.current = window.setTimeout(() => {
            if (controls) {
              controls.autoRotate = true;
              controls.autoRotateSpeed = 0.5; // gentle inspection rotation around central axis
            }
          }, 1200);
        }
      }
    }
    return () => {
      if (rotateTimer.current) {
        window.clearTimeout(rotateTimer.current);
        rotateTimer.current = null;
      }
    };
  }, [target, focusRequest, root, bounds, autoRotateEnabled, get, manifest, framed]);

  useEffect(() => {
    const controls = get().controls as unknown as { autoRotate: boolean; autoRotateSpeed: number } | null;
    if (controls) {
      controls.autoRotate = autoRotateEnabled;
      controls.autoRotateSpeed = 0.8;
    }
  }, [autoRotateEnabled, get]);

  return (
    <primitive object={root} />
  );
}

/** Watches the frame time and keeps the page responsive on computers without a usable graphics card (frameBudget.ts).
 *  PACED: the canvas loop is off (frameloop "never") and each frame is drawn from here, with a rest after it. */
function FramePacer({ level, onLevel }: { level: DrawLevel; onLevel: (l: DrawLevel) => void }) {
  const get = useThree((st) => st.get);
  const budget = useRef<FrameBudget | null>(null);
  budget.current ??= new FrameBudget(level);
  const last = useRef<number | null>(null);

  useFrame(() => {
    if (level === 'PACED') return;
    const now = performance.now();
    const next = last.current === null ? null : budget.current!.add(now - last.current);
    last.current = now;
    if (next) onLevel(next);
  });

  useEffect(() => {
    last.current = null;
    budget.current!.reset();
    if (level !== 'PACED') return;
    let timer = 0, raf = 0, stopped = false, drawnAt = performance.now(), clock = 0;
    const draw = () => {
      const start = performance.now();
      clock += (start - drawnAt) / 1000;
      drawnAt = start;
      get().advance(clock);
      // the browser hands out the second animation frame only after this picture is on the screen
      raf = requestAnimationFrame(() => { raf = requestAnimationFrame(() => {
        if (stopped) return;
        const cost = performance.now() - start;
        const next = budget.current!.add(cost);
        if (next) onLevel(next);
        else timer = window.setTimeout(draw, restAfter(cost));
      }); });
    };
    draw();
    return () => { stopped = true; window.clearTimeout(timer); cancelAnimationFrame(raf); };
  }, [level, get, onLevel]);

  return null;
}

/** Waits before a failed download is tried again: a short network gap, or a server that is still waking up. */
const RETRY_MS = [1000, 3000, 8000, 20000];

class ModelBoundary extends Component<{ children: ReactNode; resetKey: string }, { error: string | null; tries: number }> {
  state = { error: null as string | null, tries: 0 };
  timer: number | undefined;
  static getDerivedStateFromError(e: Error) { return { error: e.message }; }
  componentDidCatch() {
    const wait = RETRY_MS[this.state.tries];
    window.clearTimeout(this.timer);
    if (wait !== undefined) this.timer = window.setTimeout(() => this.again(this.state.tries + 1), wait);
  }
  componentDidUpdate(prev: { resetKey: string }) {
    if (prev.resetKey === this.props.resetKey) return;
    window.clearTimeout(this.timer);
    if (this.state.error || this.state.tries) this.setState({ error: null, tries: 0 });
  }
  componentWillUnmount() { window.clearTimeout(this.timer); }
  again(tries: number) {
    useGLTF.clear(modelUrl(this.props.resetKey));          // the loader remembers failures too
    this.setState({ error: null, tries });
  }
  render() {
    if (!this.state.error) return this.props.children;
    if (RETRY_MS[this.state.tries] !== undefined) return <div className="p-4 text-xs font-mono text-slate-300">The 3D model did not arrive. Trying again...</div>;
    return (
      <div className="p-4 text-xs font-mono text-slate-300">
        3D model unavailable: {this.state.error}. Readings and alerts are unaffected.{' '}
        <button type="button" className="underline" onClick={() => this.again(0)}>Try again</button>
      </div>
    );
  }
}

/** 3D engine view (M6-05, UX-01): loads the engine's web model named by the component manifest and lights exactly the
 *  nodes listed in state.highlights, in the colour of their level. Highlights come from diagnosis + status (D5).
 *  Supports multi-mode rendering: Solid CAD PBR, Physical X-Ray Glass, Dynamic FLIR Thermal Heatmaps, and Twin Ghost. */
export default function EngineViewer3D({
  engineId,
  highlights: detected,
  injected,
  api,
  fill,
  focusSignal = 0,
  bare,
  autoRotate: propAutoRotate,
  readings,
  viewMode: controlledViewMode,
  onViewModeChange,
}: Props) {
  const [internalMode, setInternalMode] = useState<EngineViewMode>('solid');
  const viewMode = controlledViewMode ?? internalMode;
  const setMode = onViewModeChange ?? setInternalMode;

  const [loaded, setLoaded] = useState<{ engineId: string; manifest: Manifest } | null>(null);
  const manifest = engineId ? loaded?.manifest ?? null : null;       // the engine before stays on screen until the next one's part list is here
  const current = loaded?.engineId === engineId;
  const framed = useRef('');
  const [error, setError] = useState('');
  const [lit, setLit] = useState<string[]>([]);
  const [focusRequest, setFocusRequest] = useState(0);
  const [internalAutoRotate, setInternalAutoRotate] = useState(true);
  const autoRotate = propAutoRotate !== undefined ? propAutoRotate : internalAutoRotate;
  const setAutoRotate = setInternalAutoRotate;
  const labels = useLabels();
  // draw only while the stage is on screen and the tab is visible: the auto-rotation otherwise burns a frame per vsync
  const stageRef = useRef<HTMLDivElement>(null);
  const [onScreen, setOnScreen] = useState(true);
  const [drawLevel, setDrawLevel] = useState<DrawLevel>('FULL');
  const [tabVisible, setTabVisible] = useState(() => typeof document === 'undefined' || document.visibilityState !== 'hidden');
  useEffect(() => {
    const el = stageRef.current;
    if (!el || typeof IntersectionObserver === 'undefined') return;
    const io = new IntersectionObserver(([entry]) => setOnScreen(entry.isIntersecting));
    io.observe(el);
    return () => io.disconnect();
  }, []);
  useEffect(() => {
    const onVis = () => setTabVisible(document.visibilityState !== 'hidden');
    document.addEventListener('visibilitychange', onVis);
    return () => document.removeEventListener('visibilitychange', onVis);
  }, []);

  const highlights = useMemo<Highlight[]>(() => {
    const nodesOf = new Map((manifest?.components ?? []).map((c) => [c.component_id, c.nodes]));
    const training = (injected ?? []).map((p) => ({
      component_id: p.component_id,
      level: 'INJECTED' as const,
      nodes: nodesOf.get(p.component_id) ?? [],
      reason: p.reason,
    }));
    return [...(detected ?? []), ...training];
  }, [detected, injected, manifest]);

  const levels = useMemo(() => highlightMap(current ? highlights : []), [current, highlights]);

  useEffect(() => {
    setError(''); setLit([]);
    if (!engineId) return;
    let wanted = true;                                      // a slow answer for the previous engine must not win
    let timer: number | undefined;
    const load = (tries: number) => api(`/api/v1/engines/${encodeURIComponent(engineId)}/components`, 'GET')
      .then((m) => { if (wanted) { setError(''); setLoaded({ engineId, manifest: m as Manifest }); } })
      .catch((e) => {
        if (!wanted) return;
        setError(String(e?.message ?? e));
        timer = window.setTimeout(() => { void load(tries + 1); }, RETRY_MS[Math.min(tries, RETRY_MS.length - 1)]);
      });
    void load(0);
    return () => { wanted = false; window.clearTimeout(timer); };
  }, [engineId, api]);

  const [shown, setShown] = useState({ url: '', floor: 0, count: 0 });
  const modelPath = manifest?.model_url ?? '';
  const onShown = useCallback((floor: number) => setShown((s) => ({ url: modelPath, floor, count: s.count + 1 })), [modelPath]);

  const missing = (highlights ?? []).filter((h) => !h.nodes?.length);

  return (
    <section data-draw-level={drawLevel} className={bare ? 'h-full' : `surface-panel p-4 sm:p-5 rounded-sm ${fill ? 'h-full flex flex-col' : ''}`} data-highlighted-nodes={lit.join(',')}>
      {!bare && (
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <div className="flex items-center gap-2">
            <h3 className="text-sm font-semibold text-white tracking-tight">3D engine digital twin</h3>
            <InfoTooltip
              title="Interactive 3D Engine Twin"
              content="A realistic 3D CAD digital twin of the selected aircraft engine. Switch between Solid PBR, X-Ray Glass, Thermal FLIR, and Holographic Ghost. When a diagnostic fault is detected, affected physical components automatically illuminate."
              width={300}
            />
          </div>
          <div className="flex items-center gap-2">
            {manifest?.representative_geometry && <span className="text-xs font-mono text-slate-400">{manifest.representative_geometry}</span>}
            <button
              type="button"
              onClick={() => setAutoRotate((r) => !r)}
              className="rounded-sm border border-surface-border px-2 py-1 text-xs font-mono text-slate-300 hover:text-white hover:border-surface-border-strong transition-colors"
              title={autoRotate ? 'Pause automated 3D rotation' : 'Resume automated 3D rotation'}
            >
              {autoRotate ? 'Pause rotation' : 'Auto-rotate'}
            </button>
            {lit.length > 0 && (
              <button
                type="button"
                onClick={() => setFocusRequest((n) => n + 1)}
                className="rounded-sm border border-surface-border px-2 py-1 text-xs text-slate-200 hover:border-surface-border-strong"
              >
                Focus fault
              </button>
            )}
          </div>
        </div>
      )}

      <div ref={stageRef} className={`relative overflow-hidden ${bare ? 'h-full' : `mt-3 rounded-sm border border-surface-border bg-black/20 ${fill ? 'flex-1 min-h-0' : 'h-[min(60vh,420px)]'}`}`}>
        {/* View Mode Segmented HUD Toolbar (rendered in non-bare embed, e.g. standalone console card) */}
        {!bare && (
          <div className="surface-panel absolute right-2 sm:right-3 top-2 sm:top-3 z-10 flex items-center gap-1 rounded-sm border border-surface-border bg-[#f7f6f0] p-1 shadow-xs text-xs font-mono">
            <button
              type="button"
              onClick={() => setMode('solid')}
              className={`px-2 py-1 rounded-xs transition-colors flex items-center gap-1.5 cursor-pointer ${
                viewMode === 'solid' ? 'bg-accent text-white font-semibold shadow-xs' : 'text-slate-700 hover:text-slate-900 hover:bg-black/5'
              }`}
              title="Solid: Full physical engine CAD surface"
            >
              <Box className="w-3.5 h-3.5 text-slate-700" />
              <span className="hidden md:inline">SOLID</span>
            </button>
            <button
              type="button"
              onClick={() => setMode('glass')}
              className={`px-2 py-1 rounded-xs transition-colors flex items-center gap-1.5 cursor-pointer ${
                viewMode === 'glass' ? 'bg-accent text-white font-semibold shadow-xs' : 'text-slate-700 hover:text-slate-900 hover:bg-black/5'
              }`}
              title="X-Ray: Optical glass casing revealing reciprocating internal assemblies"
            >
              <ScanLine className="w-3.5 h-3.5 text-cyan-600" />
              <span className="hidden md:inline">X-RAY</span>
            </button>
            <button
              type="button"
              onClick={() => setMode('thermal')}
              className={`px-2 py-1 rounded-xs transition-colors flex items-center gap-1.5 cursor-pointer ${
                viewMode === 'thermal' ? 'bg-accent text-white font-semibold shadow-xs' : 'text-slate-700 hover:text-slate-900 hover:bg-black/5'
              }`}
              title="Thermal: Live dynamic vertex incandescence pyrometry"
            >
              <Flame className="w-3.5 h-3.5 text-rose-600" />
              <span className="hidden md:inline">THERMAL</span>
            </button>
            <button
              type="button"
              onClick={() => setMode('ghost')}
              className={`px-2 py-1 rounded-xs transition-colors flex items-center gap-1.5 cursor-pointer ${
                viewMode === 'ghost' ? 'bg-accent text-white font-semibold shadow-xs' : 'text-slate-700 hover:text-slate-900 hover:bg-black/5'
              }`}
              title="Wireframe: Holographic structural reference model"
            >
              <Radio className="w-3.5 h-3.5 text-indigo-600" />
              <span className="hidden md:inline">WIREFRAME</span>
            </button>
          </div>
        )}

        {/* Dynamic Thermal FLIR Overlay */}
        {viewMode === 'thermal' && (
          <div className={`absolute left-2 sm:left-3 ${bare ? 'bottom-24' : 'bottom-2 sm:bottom-3'} z-10 max-w-[calc(100%-1rem)] sm:max-w-md pointer-events-auto`}>
            <ThermalLegend readings={readings} />
          </div>
        )}

        {error ? (
          <div className="p-4 text-xs font-mono text-slate-300">{error}</div>
        ) : !manifest ? (
          <div className="p-4 text-xs font-mono text-slate-400">Loading component manifest…</div>
        ) : (
          <ModelBoundary resetKey={manifest.model_url}>
            <Canvas events={safePointerEvents} camera={{ position: [1.65, 1.1, 2.0], fov: 42 }} dpr={DPR[drawLevel]} frameloop={onScreen && tabVisible && drawLevel !== 'PACED' ? 'always' : 'never'}>
              {onScreen && tabVisible && <FramePacer level={drawLevel} onLevel={setDrawLevel} />}
              <RoomEnv />
              <directionalLight position={[3, 4, 3]} intensity={1.6} />
              <Bounds maxDuration={0.9}>
                <Suspense key={manifest.model_url} fallback={null}>
                  <Model
                    url={modelUrl(manifest.model_url)}
                    levels={levels}
                    onLit={setLit}
                    focusRequest={focusRequest + focusSignal}
                    autoRotateEnabled={autoRotate}
                    viewMode={viewMode}
                    manifest={manifest}
                    readings={readings}
                    framed={framed}
                    onShown={onShown}
                  />
                </Suspense>
              </Bounds>
              {/* one shadow for all engines, drawn once more for each: a new one per engine never gave its textures back */}
              <group visible={viewMode === 'solid' && shown.url === manifest.model_url}>
                <ContactShadows position={[0, shown.floor, 0]} scale={3.2} blur={2.2} opacity={0.4} far={0.8} resolution={512} frames={shown.count} />
              </group>
              <OrbitControls
                makeDefault
                target={[0, 0.05, 0]}
                enableDamping
                dampingFactor={0.05}
                autoRotate={autoRotate}
                autoRotateSpeed={0.8}
                maxPolarAngle={Math.PI / 2 + 0.15}
                minPolarAngle={0.15}
                minDistance={1.0}
                maxDistance={12}
              />
            </Canvas>
            <img
              src={pictureUrl(manifest.model_url)}
              alt=""
              aria-hidden
              className={`pointer-events-none absolute left-1/2 top-0 h-full max-w-none -translate-x-1/2 transition-opacity duration-300 ${shown.url === manifest.model_url ? 'opacity-0' : 'opacity-100'}`}
            />
          </ModelBoundary>
        )}
      </div>

      {!bare && (
        <ul className="mt-2 space-y-0.5 text-xs font-mono">
          {(highlights ?? []).length === 0 && <li className="text-slate-500">No part highlighted: no confident diagnosis.</li>}
          {(highlights ?? []).map((h, i) => (
            <li key={`${h.component_id}-${i}`} className="flex items-center gap-2 text-slate-300">
              <span className="inline-block w-2.5 h-2.5 rounded-sm" style={{ background: LEVEL_COLOUR[h.level as HighlightLevel] }} />
              <span>{h.level === 'INJECTED' ? 'INJECTED (training)' : h.level}</span>
              <span>{componentLabel(labels, h.component_id)}</span>
              <span className="text-slate-500">{h.reason}</span>
              {h.marker_for && <span className="text-slate-500">· part not in the model: {h.marker_for}</span>}
            </li>
          ))}
          {missing.length > 0 && <li className="text-slate-500">{missing.length} highlighted component(s) have no node in this model.</li>}
        </ul>
      )}
    </section>
  );
}
