import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { canvas, renderer } from './gpu';
import { CAMS, type Cam } from './cameras';
import { glb, model, type Model } from './hand';
import { lens, type Area } from './pose';
import { $ } from './ui';
import { standShelf } from './standin';

/** The oak shelf. Its light is baked; the cameras on it are lit by a picture of the same light. */
type Info = { lightmaps: Record<string, { file: string; range: number }>; slots?: string[] };
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(), slots = new Map<string, THREE.Object3D>(), models = new Map<string, Model>();
const free: Area = { ax: 1, ay: 1, cx: 0, cy: 0 }; let ready: Promise<void> | null = null, env: THREE.Texture | null = null, at = 0, want = 0, v = 0, drag = false, x1 = 0, moved = 0, tm = 0, tanY = .3;
const turnRound = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI);

function lit(m: THREE.Mesh, tex: THREE.Texture, range: number) {
  const mat = m.material = (m.material as THREE.MeshStandardMaterial).clone(); if (mat.map) mat.map.anisotropy = 8; mat.lightMap = tex; mat.lightMapIntensity = range * Math.PI;
  mat.customProgramCacheKey = () => 'shelf';
  mat.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `vec3 baked=texture2D(lightMap,vLightMapUv).rgb*lightMapIntensity; irradiance+=baked;
    #ifdef USE_ENVMAP
    radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*clamp(dot(baked,vec3(.33)),0.,1.3)*.6;
    #endif`); };
}
async function load() {
  let root: THREE.Object3D, info: Info = { lightmaps: {} };
  try {
    const [g, i, h] = await Promise.all([glb('./m/shelf.glb'), fetch('./m/shelf.json').then(r => r.json()), new HDRLoader().loadAsync('./m/shelf_env.hdr')]); root = g.scene; info = i;
    h.mapping = THREE.EquirectangularReflectionMapping; const p = new THREE.PMREMGenerator(renderer); env = p.fromEquirectangular(h).texture; p.dispose(); h.dispose(); scene.environment = env;
  } catch { root = standShelf(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment()).texture; env = scene.environment; }
  const tl = new THREE.TextureLoader();
  await Promise.all(Object.entries(info.lightmaps).map(async ([n, l]) => {
    const o = root.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(n)); if (!o) return; const t = await tl.loadAsync(`./${l.file.replace(/^\.?\/?(public\/)?/, '')}`); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.channel = 1;
    o.traverse(c => { if ((c as THREE.Mesh).isMesh) lit(c as THREE.Mesh, t, l.range); });
  }));
  scene.add(root); root.updateMatrixWorld(true); for (const c of CAMS) { const s = root.getObjectByName(`at_${c.id}`); if (s) { const g = new THREE.Group(); g.position.setFromMatrixPosition(s.matrixWorld); s.getWorldQuaternion(g.quaternion); scene.add(g); slots.set(c.id, g); } }
}
/** stand it in its place, front to the viewer */
function stand(m: Model) { const g = slots.get(m.cam.id); if (!g) return; const r = m.root; r.quaternion.copy(turnRound); r.scale.setScalar(1); r.position.set(0, -m.box.min.y, 0); g.add(r); models.set(m.cam.id, m); }
const X = (i: number) => slots.get(CAMS[i].id)?.position.x ?? 0;
const rel = new THREE.Matrix4(), pa = new THREE.Vector3(), qa = new THREE.Quaternion(), sc = new THREE.Vector3();

export const shelf = {
  onPick: (_: Cam) => {}, u: 0, busy: false, get env() { return env; }, get tanY() { return tanY; },
  async open(m: Model) {
    ready ??= load(); ready.catch(() => { ready = null; }); await ready; at = want = CAMS.findIndex(c => c.id === m.cam.id); v = 0; this.name(); this.busy = false;
    await Promise.all(CAMS.map(async c => { try { const x = await model(c, true); if (!models.has(c.id)) stand(x); x.root.visible = c.id !== m.cam.id; } catch { /* its place stays empty */ } }));
  },
  /** hide the one that is in your hands */
  show(id: string, on: boolean) { const x = models.get(id); if (x) x.root.visible = on; }, chosen: () => CAMS[want],
  name() { $('shelfname').textContent = CAMS[want].name; for (const b of $('dots').children) b.setAttribute('aria-current', String((b as HTMLElement).dataset.id === CAMS[want].id)); },
  go(d: number) { if (this.busy) return; this.to(Math.max(0, Math.min(CAMS.length - 1, want + d))); }, to(i: number) { want = i; this.name(); },
  /** where the camera stands, as the viewer sees it */
  seen(m: Model, p: THREE.Vector3, q: THREE.Quaternion) { const g = slots.get(m.cam.id)!; cam.updateMatrixWorld(true); g.updateMatrixWorld(true); rel.copy(cam.matrixWorld).invert().multiply(g.matrixWorld); rel.decompose(pa, qa, sc); q.copy(qa).multiply(turnRound); p.set(0, -m.box.min.y, 0).applyQuaternion(qa).add(pa); },
  draw(dt: number, aspect: number) {
    if (!drag) { const t = want; v += ((t - at) * 60 - v * 14) * dt; at += v * dt; if (Math.abs(t - at) < .0005 && Math.abs(v) < .002) { at = t; v = 0; } }
    const i = Math.max(0, Math.min(CAMS.length - 1.001, at)), f = Math.floor(i), x = X(f) + (X(Math.min(CAMS.length - 1, f + 1)) - X(f)) * (i - f) + (at - i) * .26;
    const wide = Math.min(1.25, Math.max(.45, .34 * aspect / .62)), z = 1.05; tanY = Math.min(.42, wide / 2 / z / aspect); const y = slots.values().next().value?.position.y ?? 0;
    cam.position.set(x, y + .16, z); cam.rotation.set(-.105, 0, 0); lens(cam, tanY, aspect, free); cam.updateMatrixWorld(true);
    renderer.toneMappingExposure = 1; renderer.setRenderTarget(null); renderer.clear(); renderer.render(scene, cam);
  },
};
$('dots').append(...CAMS.map((c, i) => { const b = document.createElement('button'); b.dataset.id = c.id; b.setAttribute('aria-label', c.name); b.onclick = () => { if (!shelf.busy) shelf.to(i); }; return b; }));
/* swipe, tap */
canvas.addEventListener('pointerdown', e => { if (!document.body.classList.contains('onshelf') || shelf.busy || !e.isPrimary) return; drag = true; x1 = e.clientX; moved = 0; tm = e.timeStamp; v = 0; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', e => { if (!drag) return; const d = e.clientX - x1, s = 2 * 1.05 * tanY * (innerWidth / innerHeight) / innerWidth / .26; x1 = e.clientX; moved += Math.abs(d); const dt = Math.max(.008, (e.timeStamp - tm) / 1000); tm = e.timeStamp; at -= d * s; v = v * .5 - d * s / dt * .5; at = Math.max(-.4, Math.min(CAMS.length - .6, at)); });
const ray = new THREE.Raycaster(), ptr = new THREE.Vector2();
canvas.addEventListener('pointerup', e => {
  if (!drag) return; drag = false; if (moved > 9) { shelf.to(Math.max(0, Math.min(CAMS.length - 1, Math.round(at + Math.max(-1, Math.min(1, v * .18)))))); return; }
  ptr.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(ptr, cam); let best = -1, near = 1e9; slots.forEach((g, id) => { const h = ray.intersectObject(g, true)[0]; if (h && h.distance < near) { near = h.distance; best = CAMS.findIndex(c => c.id === id); } });
  if (best < 0) return; if (best === want) shelf.onPick(CAMS[best]); else shelf.to(best);
});
canvas.addEventListener('pointercancel', () => { if (drag) { drag = false; shelf.to(Math.max(0, Math.min(CAMS.length - 1, Math.round(at)))); } });
