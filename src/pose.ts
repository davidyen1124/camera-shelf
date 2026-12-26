import * as THREE from 'three';
import type { Finder } from './cameras';

/** Where the camera is in front of your face. No page, no GPU: Tools/check.mjs runs it in Node. */
export type Area = { ax: number; ay: number; cx: number; cy: number };   // the free part of the screen: half sizes and middle, −1…1
export type Body = { box: THREE.Box3; glass: THREE.Vector3; hw: number; hh: number; eye: number; round?: boolean; lamp?: boolean };   // finder glass: middle, half size; eye: distance behind it
export type Pose = { q: THREE.Quaternion; at: THREE.Vector3; d: number; tanY: number; down: number };   // `down`: how far your head is bent
export const ARM = .36;
const X = new THREE.Vector3(1, 0, 0), Z = new THREE.Vector3(0, 0, 1);
const turn = (roll: number, tilt: number) => new THREE.Quaternion().setFromAxisAngle(Z, roll).multiply(new THREE.Quaternion().setFromAxisAngle(X, tilt));
/** tilt is about the screen's own X axis, after the roll */
const hold = (roll: number, tilt: number) => new THREE.Quaternion().setFromAxisAngle(X, tilt).multiply(new THREE.Quaternion().setFromAxisAngle(Z, roll));

export function inHand(b: Body, roll: number, tilt: number, aspect: number, a: Area): Pose {
  const q = hold(roll, tilt), at = b.box.getCenter(new THREE.Vector3()), p = new THREE.Vector3(); let lo = -1, hi = 1, tanY = 0;
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i < 8; i++) { p.set(i & 1 ? b.box.max.x : b.box.min.x, i & 2 ? b.box.max.y : b.box.min.y, i & 4 ? b.box.max.z : b.box.min.z).sub(at).applyQuaternion(q); pts.push(p.clone()); }
  // the middle of what you see, not of the box
  lo = Math.min(...pts.map(v => v.y / (ARM - v.z))); hi = Math.max(...pts.map(v => v.y / (ARM - v.z)));
  const off = (lo + hi) / 2 * ARM; at.add(new THREE.Vector3(0, off, 0).applyQuaternion(q.clone().invert()));
  for (const v of pts) { const y = v.y - off, z = ARM - v.z; tanY = Math.max(tanY, Math.abs(y) / (z * a.ay), Math.abs(v.x) / (z * a.ax * aspect)); }
  return { q, at, d: ARM, tanY, down: tilt };
}

/** how much of the finder picture fits in its glass from distance z (1 = all of it): a round eyepiece has to hold the corners too */
export const fits = (b: Body, f: THREE.Vector2, z: number) => Math.min(1, b.round ? b.hw * .86 / z / f.length() : Math.min(b.hw * .985 / z / f.x, b.hh * .985 / z / f.y));
export function raised(b: Body, kind: Finder, roll: number, field: THREE.Vector2, aspect: number, a: Area): Pose {
  const up = Math.abs(Math.sin(roll)) > .5, fill = b.lamp && up ? .925 : .965;
  if (kind === 'eye') {
    const [x, y] = up ? [field.y, field.x] : [field.x, field.y];
    return { q: turn(roll, 0), at: b.glass.clone(), d: b.eye * fits(b, field, b.eye), tanY: Math.max(y / (fill * a.ay), x / (fill * a.ax * aspect)), down: 0 };
  }
  const d = kind === 'glass' ? .24 : .2, [x, y] = up ? [b.hh, b.hw] : [b.hw, b.hh], down = kind === 'glass' ? Math.PI / 2 : 0;
  return { q: hold(roll, down), at: b.glass.clone(), d, tanY: Math.max(y / (d * fill * a.ay), x / (d * fill * a.ax * aspect)), down };
}

const mixLog = (a: number, b: number, k: number) => Math.exp(Math.log(a) + (Math.log(b) - Math.log(a)) * k);
export const ease = (k: number) => k * k * k * (k * (k * 6 - 15) + 10);
/** from the hand to the eye: line up first, then close in */
export function between(h: Pose, r: Pose, k: number): Pose {
  const e = ease(k), early = ease(Math.min(1, k * 1.5));
  return { q: h.q.clone().slerp(r.q, early), at: h.at.clone().lerp(r.at, early), d: mixLog(h.d, r.d, e), tanY: mixLog(h.tanY, r.tanY, e), down: h.down + (r.down - h.down) * early };
}
/** the model's place in front of the head for a pose */
export function place(p: Pose, o: THREE.Object3D) { o.quaternion.copy(p.q); o.position.copy(p.at).applyQuaternion(p.q).multiplyScalar(-1); o.position.z -= p.d; }
export function lens(cam: THREE.PerspectiveCamera, tanY: number, aspect: number, a: Area) {
  const n = .003, f = 60; cam.near = n; cam.far = f; cam.aspect = aspect; cam.fov = 2 * Math.atan(tanY) * 180 / Math.PI; cam.updateProjectionMatrix();
  cam.projectionMatrix.elements[8] = -a.cx; cam.projectionMatrix.elements[9] = -a.cy; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
}
export const fov = (mm: number, focal: number) => 2 * Math.atan(mm / 2 / focal);
