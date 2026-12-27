import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { ENGINE_ENV_INTENSITY, disposeEnvironment, prepareEngineMaterials, studioEnvironment } from '../utils/engineMaterials';
import { X, RotateCw, Box, Maximize2, Minimize2, Sun, Moon } from 'lucide-react';

interface ModelViewerModalProps {
  isOpen: boolean;
  onClose: () => void;
  initialModel?: string;
}

/** Where the camera starts, [azimuth, elevation] in degrees, as in the application: the propeller side in front. */
const USUAL_VIEW: [number, number] = [39.5, 22];
const VIEWS: Record<string, [number, number]> = { austro_ae300: [245, 6], vrde_jayem: [228, 20] };
const DISTANCE = 3.1;
const SPAN = 1.8;                                   // the longest side of every model, in scene units
const BACKDROP = { light: 0xe9e6df, dark: 0x141415 };
const GRID = { light: [0xc9c5bb, 0xd9d5cb], dark: [0x3f3f46, 0x27272a] };

const AVAILABLE_MODELS = [
  { id: 'rotax_912is', name: 'Rotax 912 iS Sport', path: '/assets/models/rotax_912is.glb', spec: '1.35L Flat-4 Boxer · 100 hp · Dual FADEC Injection (Primary Ref)' },
  { id: 'rotax_914', name: 'Rotax 914 F Turbo', path: '/assets/models/rotax_914.glb', spec: '1.21L Turbocharged · 115 hp · Auto Wastegate TCU' },
  { id: 'rotax_915is', name: 'Rotax 915 iS Turbo', path: '/assets/models/rotax_915is.glb', spec: '1.35L Turbo Intercooled · 141 hp · High-Altitude Sprint' },
  { id: 'austro_ae300', name: 'Austro Engine AE300', path: '/assets/models/austro_ae300.glb', spec: '2.0L Turbo Diesel · 168 hp · Common-Rail Heavy Fuel' },
  { id: 'vrde_jayem', name: 'VRDE Jayem 2.2L', path: '/assets/models/vrde_jayem_2_2l.glb', spec: '2.2L CI Turbocharged · 180 hp · DRDO Indigenized' },
  { id: 'uav_predator', name: 'Predator-Class MALE Airframe', path: '/assets/models/uav_predator.glb', spec: 'Medium-Altitude Long-Endurance · Pusher Propulsion' },
];

export const ModelViewerModal: React.FC<ModelViewerModalProps> = ({ isOpen, onClose, initialModel = 'rotax_912is' }) => {
  const mountRef = useRef<HTMLDivElement>(null);
  const [selectedModel, setSelectedModel] = useState<string>(initialModel);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [wireframe, setWireframe] = useState<boolean>(false);
  const [autoRotate, setAutoRotate] = useState<boolean>(true);
  const [darkStudio, setDarkStudio] = useState<boolean>(false);
  const [isFullscreen, setIsFullscreen] = useState<boolean>(false);
  const [modelStats, setModelStats] = useState<{ meshes: number; triangles: number }>({ meshes: 0, triangles: 0 });

  const sceneRef = useRef<THREE.Scene | null>(null);
  const cameraRef = useRef<THREE.PerspectiveCamera | null>(null);
  const controlsRef = useRef<OrbitControls | null>(null);
  const currentObjectRef = useRef<THREE.Group | null>(null);
  const gridRef = useRef<THREE.GridHelper | null>(null);
  const floorRef = useRef(-0.6);

  useEffect(() => {
    setSelectedModel(initialModel);
  }, [initialModel]);

  // The studio: built once per opening, with the light of the application's 3D view
  useEffect(() => {
    const mount = mountRef.current;
    if (!isOpen || !mount) return;

    const scene = new THREE.Scene();
    sceneRef.current = scene;
    const camera = new THREE.PerspectiveCamera(42, mount.clientWidth / mount.clientHeight, 0.05, 100);
    cameraRef.current = camera;

    const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(mount.clientWidth, mount.clientHeight);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    mount.replaceChildren(renderer.domElement);

    const pmrem = new THREE.PMREMGenerator(renderer);
    const room = studioEnvironment(THREE);
    const environment = pmrem.fromScene(room, 0.04);
    scene.environment = environment.texture;
    scene.environmentIntensity = ENGINE_ENV_INTENSITY;
    disposeEnvironment(room);
    pmrem.dispose();
    const key = new THREE.DirectionalLight(0xffffff, 1.6);
    key.position.set(3, 4, 3);
    scene.add(key);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.autoRotateSpeed = 0.8;
    controls.minDistance = 0.6;
    controls.maxDistance = 9;
    controlsRef.current = controls;

    let frame = 0;
    const animate = () => {
      frame = requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    const resize = new ResizeObserver(() => {
      const w = mount.clientWidth, h = mount.clientHeight;
      if (!w || !h) return;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    });
    resize.observe(mount);

    return () => {
      cancelAnimationFrame(frame);
      resize.disconnect();
      controls.dispose();
      environment.dispose();
      renderer.dispose();
      renderer.domElement.remove();
      sceneRef.current = null;
    };
  }, [isOpen]);

  // Backdrop and grid
  useEffect(() => {
    const scene = sceneRef.current;
    if (!isOpen || !scene) return;
    scene.background = new THREE.Color(darkStudio ? BACKDROP.dark : BACKDROP.light);
    const [centre, lines] = darkStudio ? GRID.dark : GRID.light;
    const grid = new THREE.GridHelper(6, 24, centre, lines);
    grid.position.y = floorRef.current;
    scene.add(grid);
    gridRef.current = grid;
    return () => { scene.remove(grid); grid.geometry.dispose(); (grid.material as THREE.Material).dispose(); };
  }, [isOpen, darkStudio]);

  useEffect(() => {
    if (controlsRef.current) controlsRef.current.autoRotate = autoRotate;
  }, [isOpen, autoRotate]);

  // The chosen model. A model that arrives after another one was chosen is thrown away: only one is ever in the scene.
  useEffect(() => {
    const scene = sceneRef.current;
    if (!isOpen || !scene) return;
    let wanted = true;
    const download = new AbortController();      // a model clicked past must not slow down the one that is wanted
    let shown: THREE.Group | null = null;
    setIsLoading(true);

    const drop = (object: THREE.Group) => {
      scene.remove(object);
      object.traverse((child) => {
        const mesh = child as THREE.Mesh;
        if (!mesh.isMesh) return;
        mesh.geometry.dispose();
        for (const material of [mesh.material].flat()) {
          for (const value of Object.values(material)) if (value instanceof THREE.Texture) value.dispose();
          material.dispose();
        }
      });
    };

    const model = AVAILABLE_MODELS.find((m) => m.id === selectedModel) || AVAILABLE_MODELS[0];
    const draco = new DRACOLoader().setDecoderPath('/draco/');
    const loader = new GLTFLoader().setDRACOLoader(draco);
    fetch(model.path, { signal: download.signal }).then((answer) => {
      if (!answer.ok) throw new Error(`${model.path}: ${answer.status}`);
      return answer.arrayBuffer();
    }).then((bytes) => loader.parseAsync(bytes, '')).then((gltf) => {
      const object = gltf.scene;
      if (!wanted) { drop(object); return; }
      shown = object;
      const box = new THREE.Box3().setFromObject(object);
      const centre = box.getCenter(new THREE.Vector3());
      const size = box.getSize(new THREE.Vector3());
      const scale = SPAN / (Math.max(size.x, size.y, size.z) || 1);
      object.scale.setScalar(scale);
      object.position.copy(centre).multiplyScalar(-scale);
      floorRef.current = (-size.y * scale) / 2 - 0.004;
      if (gridRef.current) gridRef.current.position.y = floorRef.current;
      prepareEngineMaterials(object);

      let meshes = 0, triangles = 0;
      object.traverse((child) => {
        const mesh = child as THREE.Mesh;
        if (!mesh.isMesh) return;
        meshes++;
        triangles += (mesh.geometry.index ?? mesh.geometry.attributes.position).count / 3;
      });
      setModelStats({ meshes, triangles: Math.round(triangles) });

      const [azimuth, elevation] = VIEWS[model.id] ?? USUAL_VIEW;
      cameraRef.current?.position.setFromSphericalCoords(DISTANCE, THREE.MathUtils.degToRad(90 - elevation), THREE.MathUtils.degToRad(azimuth));
      controlsRef.current?.target.set(0, 0, 0);
      currentObjectRef.current = object;
      scene.add(object);
      setIsLoading(false);
    }).catch((error) => {
      if (!wanted) return;
      console.error('Error loading GLB:', error);
      setIsLoading(false);
    }).finally(() => draco.dispose());

    return () => {
      wanted = false;
      download.abort();
      if (shown) drop(shown);
      currentObjectRef.current = null;
    };
  }, [isOpen, selectedModel]);

  // Wireframe on the model that is shown, without loading it again
  useEffect(() => {
    currentObjectRef.current?.traverse((child) => {
      const mesh = child as THREE.Mesh;
      if (mesh.isMesh) for (const material of [mesh.material].flat()) (material as THREE.MeshStandardMaterial).wireframe = wireframe;
    });
  }, [wireframe, isLoading]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-stone-900/60 backdrop-blur-xs p-4 sm:p-6">
      <div
        className={`bg-white border border-stone-300 rounded-[2px] shadow-2xl flex flex-col overflow-hidden transition-all duration-200 ${
          isFullscreen ? 'w-full h-full' : 'w-full max-w-5xl h-[85vh]'
        }`}
      >
        {/* Modal Header */}
        <div className="flex items-center justify-between px-5 py-3 border-b border-stone-200 bg-stone-50 text-stone-900">
          <div className="flex items-center gap-3">
            <span className="flex h-2 w-2 rounded-full bg-blue-600 animate-pulse" />
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-mono text-xs font-semibold text-stone-900 uppercase tracking-wider">
                  3D Digital Twin Inspection View
                </h3>
                <span className="text-stone-300">|</span>
                <span className="text-xs text-stone-500 font-mono">Draco GLB Asset</span>
              </div>
              <p className="text-xs text-stone-500 mt-0.5">
                {AVAILABLE_MODELS.find((m) => m.id === selectedModel)?.spec}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setIsFullscreen(!isFullscreen)}
              className="p-1.5 text-stone-500 hover:text-stone-900 hover:bg-stone-200/70 rounded transition-colors"
              title={isFullscreen ? 'Exit Fullscreen' : 'Fullscreen'}
            >
              {isFullscreen ? <Minimize2 size={16} /> : <Maximize2 size={16} />}
            </button>
            <button
              onClick={onClose}
              className="p-1.5 text-stone-500 hover:text-stone-900 hover:bg-stone-200/70 rounded transition-colors"
              title="Close modal"
            >
              <X size={18} />
            </button>
          </div>
        </div>

        {/* Toolbar & Selector */}
        <div className="flex flex-wrap items-center justify-between gap-3 px-5 py-2.5 border-b border-stone-200 bg-white text-xs">
          <div className="flex items-center gap-1.5 flex-wrap">
            <span className="font-mono text-[11px] uppercase tracking-wider text-stone-400 mr-1">Platform:</span>
            {AVAILABLE_MODELS.map((model) => (
              <button
                key={model.id}
                onClick={() => setSelectedModel(model.id)}
                className={`px-2.5 py-1 font-mono text-[11px] uppercase tracking-wider rounded border transition-colors ${
                  selectedModel === model.id
                    ? 'bg-stone-900 text-white border-stone-900 font-semibold shadow-xs'
                    : 'bg-stone-50 text-stone-600 border-stone-200 hover:bg-stone-100 hover:text-stone-900'
                }`}
              >
                {model.name}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => setDarkStudio(!darkStudio)}
              className={`flex items-center gap-1.5 px-2.5 py-1 font-mono text-[11px] uppercase tracking-wider rounded border transition-colors ${
                darkStudio
                  ? 'bg-stone-800 text-amber-300 border-stone-700'
                  : 'bg-stone-50 text-stone-700 border-stone-200 hover:bg-stone-100'
              }`}
              title="Toggle Studio Lighting & Backdrop"
            >
              {darkStudio ? <Moon size={13} /> : <Sun size={13} />}
              <span>{darkStudio ? 'Dark Studio' : 'Light Studio'}</span>
            </button>

            <button
              onClick={() => setWireframe(!wireframe)}
              className={`flex items-center gap-1.5 px-2.5 py-1 font-mono text-[11px] uppercase tracking-wider rounded border transition-colors ${
                wireframe
                  ? 'bg-stone-900 text-white border-stone-900'
                  : 'bg-stone-50 text-stone-600 border-stone-200 hover:bg-stone-100'
              }`}
            >
              <Box size={13} />
              <span>{wireframe ? 'Solid' : 'Wireframe'}</span>
            </button>

            <button
              onClick={() => setAutoRotate(!autoRotate)}
              className={`flex items-center gap-1.5 px-2.5 py-1 font-mono text-[11px] uppercase tracking-wider rounded border transition-colors ${
                autoRotate
                  ? 'bg-stone-900 text-white border-stone-900'
                  : 'bg-stone-50 text-stone-600 border-stone-200 hover:bg-stone-100'
              }`}
            >
              <RotateCw size={13} />
              <span>{autoRotate ? 'Pause' : 'Rotate'}</span>
            </button>
          </div>
        </div>

        {/* 3D Canvas Viewport */}
        <div className={`relative flex-1 ${darkStudio ? 'bg-[#141415]' : 'bg-[#e9e6df]'} overflow-hidden`}>
          {isLoading && (
            <div className="absolute inset-0 flex flex-col items-center justify-center bg-stone-50/80 z-10 backdrop-blur-xs">
              <div className="size-6 border-2 border-stone-300 border-t-stone-800 rounded-full animate-spin" />
              <p className="mt-3 font-mono text-xs uppercase tracking-widest text-stone-500">
                Decompressing Draco Mesh...
              </p>
            </div>
          )}

          <div ref={mountRef} className="w-full h-full cursor-grab active:cursor-grabbing" />

          {/* Model Metrics Overlay */}
          <div className="absolute bottom-3 left-3 bg-white/95 border border-stone-300 px-3 py-1.5 rounded-[2px] font-mono text-[10px] text-stone-600 flex items-center gap-3 backdrop-blur-xs shadow-xs">
            <span>Meshes: <strong className="text-stone-900">{modelStats.meshes}</strong></span>
            <span>Triangles: <strong className="text-stone-900">{modelStats.triangles.toLocaleString()}</strong></span>
            <span className="text-stone-300">|</span>
            <span>Orbit: Click + Drag · Pan: Right-Click · Zoom: Scroll</span>
          </div>
        </div>
      </div>
    </div>
  );
};
