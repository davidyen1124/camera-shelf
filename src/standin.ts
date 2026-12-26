import * as THREE from 'three';
import type { Cam } from './cameras';
/** TEMPORARY: a plain box with the right node names, until the real model arrives. */
export function standin(c: Cam) {
  const g = new THREE.Group(), [w, h, d] = c.size, H = c.finder === 'glass' ? .1 : h;
  const add = (name: string, geo: THREE.BufferGeometry, mat: THREE.Material, x: number, y: number, z: number, p: THREE.Object3D = g) => { const o = new THREE.Group(); o.name = name; o.position.set(x, y, z); const m = new THREE.Mesh(geo, mat); o.add(m); p.add(o); return m; };
  const blk = new THREE.MeshStandardMaterial({ color: '#222', roughness: .5 }), sil = new THREE.MeshStandardMaterial({ color: '#aaa', roughness: .25, metalness: 1 });
  add('body', new THREE.BoxGeometry(w, H, d * .7), blk, 0, 0, 0); add('shutter', new THREE.CylinderGeometry(.006, .006, .004), sil, w * .34, H / 2 + .002, 0);
  add('wind', new THREE.CylinderGeometry(.01, .01, .006), sil, w * .4, H * .36, d * .36); add('lens', new THREE.CylinderGeometry(.02, .02, .02), sil, 0, 0, -d * .45).rotation.x = Math.PI / 2;
  const up = (geo: THREE.PlaneGeometry) => { const u = geo.attributes.uv as THREE.BufferAttribute; for (let i = 0; i < u.count; i++) u.setY(i, 1 - u.getY(i)); return geo; };
  if (c.finder === 'eye') { add('eyeglass', up(new THREE.PlaneGeometry(.014, .010)), blk, -w * .08, H * .33, d * .35 + .0006); const e = new THREE.Object3D(); e.name = 'eye'; e.position.set(-w * .08, H * .33, d * .35 + .0176); g.add(e); }
  if (c.finder === 'lcd') add('screen', up(new THREE.PlaneGeometry(.0406, .0305)), blk, -w * .12, -.002, d * .35 + .0006);
  if (c.finder === 'glass') { const m = add('screen', up(new THREE.PlaneGeometry(.056, .056)), blk, 0, H / 2 + .0006, 0); m.rotation.x = -Math.PI / 2; }
  add('counter', up(new THREE.PlaneGeometry(.008, .006)), blk, w * .25, H / 2 + .0006, 0).rotation.x = -Math.PI / 2;
  if (c.id === 'instant') { const s = new THREE.Object3D(); s.name = 'slot'; s.position.set(0, H / 2, -.005); g.add(s); }
  return g;
}
export function standShelf() {
  const g = new THREE.Group(), b = new THREE.Mesh(new THREE.BoxGeometry(1.7, .045, .24), new THREE.MeshStandardMaterial({ color: '#8a5a30' })), w = new THREE.Mesh(new THREE.PlaneGeometry(6, 4), new THREE.MeshStandardMaterial({ color: '#e8dfcf' })); b.position.y = -.0225; w.position.z = -.125; g.add(b, w);
  ['compact', 'instant', 'digital', 'twin', 'rangefinder', 'oneuse'].forEach((n, i) => { const o = new THREE.Object3D(); o.name = `at_${n}`; o.position.set((i - 2.5) * .26, 0, 0); o.rotation.y = [.12, -.08, .1, -.14, .06, -.1][i]; g.add(o); }); return g;
}
