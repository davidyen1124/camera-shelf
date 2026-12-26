import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import type { Cam } from './cameras';
import { fits, type Body } from './pose';
import { eyeMat, eyeU, glassMat, lcdMat } from './finder';
import { sheet, digits, dateCell } from './draw';

/** The camera models: load once, find the moving parts, press and wind them. */
type Meta = { wind?: { axis: [number, number, number]; angle: number } | null; shutter?: { axis: [number, number, number]; travel: number } | null };
export type Model = Body & {
  cam: Cam; root: THREE.Group; part: (n: string) => THREE.Object3D | null; press: number; wound: number; spin: number; meta: Meta;
  rest: Map<THREE.Object3D, { p: THREE.Vector3; q: THREE.Quaternion }>; face: THREE.Mesh | null; led: THREE.MeshStandardMaterial | null; dial: ReturnType<typeof sheet> | null; day: ReturnType<typeof sheet> | null;
};
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export const glb = (url: string) => loader.loadAsync(url);
let metas: Promise<Record<string, Meta>> | null = null; const models = new Map<string, Promise<Model>>();

/** glass: its reflections stay at full strength, only the glass itself is see-through */
export function clear(root: THREE.Object3D) {
  root.traverse(o => { const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined; if (!m || !m.transparent) return;
    if (m.name.includes('shadow')) { m.depthWrite = false; m.customProgramCacheKey = () => 'shadow'; m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'diffuseColor.a=1.-pow(max(1.-diffuseColor.a,0.),.4545);\n#include <opaque_fragment>'); }; return; }   // the screen mixes coded values, not light
    if (!m.name.includes('glass')) return; m.premultipliedAlpha = true; m.depthWrite = false; const jar = m.name.includes('jar'); m.customProgramCacheKey = () => jar ? 'jar' : 'glass';
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', (jar ? 'totalSpecular=min(totalSpecular*.04,vec3(.07,.075,.075)); totalDiffuse*=.25; diffuseColor.a*=.6;' : '') + 'gl_FragColor=vec4(totalDiffuse*diffuseColor.a+totalSpecular+totalEmissiveRadiance,min(1.,diffuseColor.a+.6*max(totalSpecular.r,max(totalSpecular.g,totalSpecular.b))));').replace('#include <premultiplied_alpha_fragment>', ''); }; });
}
/** the full model for your hands, or a lighter one for the shelf */
export function model(cam: Cam, small = false) {
  const k = cam.id + (small ? '_s' : ''); let m = models.get(k);
  if (!m) { m = load(cam, k); m.catch(() => models.delete(k)); models.set(k, m); if (!small) trim(k); }
  return m;
}
/** two full models at most: the pictures on them are big */
const kept: string[] = [];
function trim(k: string) { kept.push(k); if (kept.length < 3) return; const old = kept.shift()!; void models.get(old)?.then(m => { m.root.removeFromParent(); m.root.traverse(o => { const x = o as THREE.Mesh; if (!x.isMesh) return; x.geometry.dispose(); for (const a of [x.material].flat() as THREE.MeshStandardMaterial[]) if (a !== (eyeMat as unknown) && a !== (lcdMat as unknown) && a !== (glassMat as unknown)) { for (const t of [a.map, a.normalMap, a.roughnessMap, a.metalnessMap, a.aoMap]) t?.dispose(); a.dispose(); } }); }); models.delete(old); }
async function load(cam: Cam, file: string): Promise<Model> {
  metas ??= fetch('./m/cameras.json').then(r => r.json()).catch(() => ({}));
  const meta = (await metas)[cam.id] || {}, root = (await glb(`./m/${file}.glb`)).scene; clear(root);
  root.updateMatrixWorld(true);
  const part = (n: string) => root.getObjectByName(n) ?? null, mesh = (o: THREE.Object3D | null) => { let r: THREE.Mesh | null = null; o?.traverse(c => { if (!r && (c as THREE.Mesh).isMesh) r = c as THREE.Mesh; }); return r as THREE.Mesh | null; };
  const rest = new Map(); for (const n of ['shutter', 'wind']) { const o = part(n); if (o) rest.set(o, { p: o.position.clone(), q: o.quaternion.clone() }); }
  const face = mesh(part(cam.finder === 'eye' ? 'eyeglass' : 'screen')); const glass = new THREE.Vector3(); let hw = .02, hh = .015, eye = .017;
  if (face) {
    const b = new THREE.Box3().setFromObject(face), s = b.getSize(new THREE.Vector3()); b.getCenter(glass); hw = s.x / 2; hh = (cam.finder === 'glass' ? s.z : s.y) / 2;
    face.material = cam.finder === 'eye' ? eyeMat : cam.finder === 'lcd' ? lcdMat : glassMat;
  }
  const e = part('eye'); if (e) eye = e.getWorldPosition(new THREE.Vector3()).z - glass.z;
  let dial = null; const cm = mesh(part('counter')); if (cm) { dial = sheet(128, 96); dial.t.colorSpace = THREE.SRGBColorSpace; cm.material = new THREE.MeshStandardMaterial({ map: dial.t, roughness: .5 }); }
  const lm = mesh(part('led')); let led: THREE.MeshStandardMaterial | null = null; if (lm) { led = (lm.material as THREE.MeshStandardMaterial).clone(); lm.material = led; }
  let day = null; const win = cam.date && mesh(part('glass_lcd')); if (win) {   // today's date behind its little window
    const b = new THREE.Box3().setFromObject(win), s = b.getSize(new THREE.Vector3()); day = sheet(384, Math.round(384 * s.y / s.x)); day.t.colorSpace = THREE.SRGBColorSpace; day.t.flipY = true;
    const p = new THREE.Mesh(new THREE.PlaneGeometry(s.x, s.y), new THREE.MeshStandardMaterial({ map: day.t, roughness: .28 })); b.getCenter(p.position); p.position.z = b.max.z + .00004; root.add(p); win.visible = false;
  }
  const box = new THREE.Box3().setFromObject(part('body') ?? root);
  return { cam, root, part, press: 0, wound: 0, spin: 0, meta, rest, face, led, dial, day, box, glass, hw, hh, eye, lamp: cam.date, round: cam.finder === 'eye' && Math.abs(hw / hh - 1) < .04 };
}

const v = new THREE.Vector3(), q = new THREE.Quaternion();
/** press: 0…1, spin: 0…1 of one winding */
export function pose(m: Model) {
  const s = m.part('shutter'), w = m.part('wind');
  if (s) { const r = m.rest.get(s)!; const t = m.meta.shutter; s.position.copy(r.p).add(v.fromArray(t?.axis ?? [0, -1, 0]).multiplyScalar(m.press * (t?.travel ?? .0012))); }
  if (w && m.meta.wind) { const r = m.rest.get(w)!; w.quaternion.copy(r.q).multiply(q.setFromAxisAngle(v.fromArray(m.meta.wind.axis), m.meta.wind.angle * m.spin)); }
}
export function count(m: Model, n: number) {
  const d = m.dial; if (!d) return; const c = d.c, lcd = m.cam.id === 'compact';
  c.fillStyle = lcd ? '#8d9784' : m.cam.id === 'instant' ? '#141414' : '#e9e4d6'; c.fillRect(0, 0, d.w, d.h); c.fillStyle = lcd ? '#20241f' : m.cam.id === 'instant' ? '#f1efe8' : '#1a1a1a';
  if (lcd) digits(c, String(n).padStart(2, ' '), 26, 20, 54, 30, 8); else { c.font = '600 64px "Helvetica Neue",Arial,sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(String(n), d.w / 2, d.h / 2 + 4); }
  d.t.needsUpdate = true;
}
export function setDate(m: Model, on: boolean) { if (m.day) dateCell(m.day, on); }
/** which way the glass looks, for the picture behind it */
export function aim(m: Model, eye: THREE.Vector3, near: number, field: THREE.Vector2) {
  const g = v.copy(m.glass).applyMatrix4(m.root.matrixWorld).sub(eye), M = m.root.matrixWorld.elements;
  const x = g.x * M[0] + g.y * M[1] + g.z * M[2], y = g.x * M[4] + g.y * M[5] + g.z * M[6], z = -(g.x * M[8] + g.y * M[9] + g.z * M[10]), k = 1 - near;
  eyeU.ax.value.setFromMatrix4(m.root.matrixWorld); eyeU.aim.value.set(x / z * k, y / z * k); eyeU.near.value = near;
  // far away the whole picture still sits inside the glass
  const f = fits(m, field, z); eyeU.field.value.copy(field).multiplyScalar(f);
}
