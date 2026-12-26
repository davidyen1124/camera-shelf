import * as THREE from 'three';
import { ease } from './pose';
import { none } from './gpu';
/** An instant photo: comes out of the slot upside down, wide border first, turns round and develops in the light. */
const W = .054, H = .086, PW = .046, PH = .062, TOP = .007;
const age = { value: 0 }, pic = { value: none as THREE.Texture };
const mat = new THREE.MeshStandardMaterial({ color: '#f1efe9', roughness: .55, toneMapped: false }), shine = { value: 1 };
mat.onBeforeCompile = s => {
  s.uniforms.shine = shine; s.uniforms.age = age; s.uniforms.pic = pic; s.vertexShader = 'varying vec2 vq;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vq=position.xy;');
  s.fragmentShader = 'varying vec2 vq; uniform float age,shine; uniform sampler2D pic; float wet=0.;\n' + s.fragmentShader.replace('#include <map_fragment>', `
   vec2 k=vec2(vq.x/${PW}+.5,(vq.y-(${(H / 2 - TOP - PH).toFixed(4)}))/${PH}); 
   if(vNormal.z>-2.&&k.x>0.&&k.x<1.&&k.y>0.&&k.y<1.){ vec3 p=texture2D(pic,k).rgb; p=pow(p,vec3(2.2)); float n=.06*(sin(k.x*7.+k.y*3.)+sin(k.y*9.-k.x*4.)); float a=clamp(age+n*age*(1.-age)*4.,0.,1.);
     vec3 fog=mix(vec3(.50,.55,.47),vec3(.34,.40,.42),smoothstep(0.,.25,a)); vec3 g=smoothstep(vec3(.12,.18,.34),vec3(.82,.88,1.),vec3(a)); float l=dot(p,vec3(.3,.6,.1)); vec3 q=mix(vec3(l)*vec3(.8,.95,1.05),p,smoothstep(.25,.85,a)); diffuseColor.rgb=mix(fog,q,g); wet=1.; }`)
    .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n if(wet>.5) roughnessFactor=.16;')
    /* you hold it to the light to see it: even light on the paper, the room only as a sheen */
    .replace('#include <opaque_fragment>', `float turnd=clamp(normal.z,0.,1.); vec3 sheen=reflectedLight.indirectSpecular*shine; sheen/=1.+sheen; outgoingLight=diffuseColor.rgb*(.55+.42*turnd)+sheen*(wet>.5?.30:.12);
    #include <opaque_fragment>`);
};
const geo = new THREE.BoxGeometry(W, H, .0006), mesh = new THREE.Mesh(geo, [new THREE.MeshStandardMaterial({ color: '#d9d6cd' }), null!, null!, null!, mat, new THREE.MeshStandardMaterial({ color: '#0d0d0d', roughness: .4 })].map((m, i, a) => m ?? a[0])); mesh.visible = false;
const out = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), flip = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), Math.PI);
export const instant = {
  mesh, shine, t: -1, ready: false, away: -1, done: () => {},
  start() { this.t = 0; this.ready = false; this.away = -1; age.value = 0; mesh.visible = true; },
  show(c: HTMLCanvasElement) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; (pic.value as THREE.Texture).dispose(); pic.value = t; this.ready = true; },
  put() { if (this.t >= 0 && this.away < 0) this.away = 0; },
  get out() { return this.t > 1.7 && this.away < 0; },
  /** `slot` is the exit in the world, `head` the viewer; `size`: metres of view height at 1 m */
  step(dt: number, slot: THREE.Object3D | null, head: THREE.PerspectiveCamera, tanY: number, aspect: number, area: { ax: number; ay: number; cx: number; cy: number }) {
    if (this.t < 0) return false; this.t += dt; if (this.ready && this.t > 1.9) age.value = Math.min(1, age.value + dt / 12);
    const o = ease(Math.min(1, this.t / 1.35)), k = ease(Math.min(1, Math.max(0, (this.t - 1.75) / .95)));
    if (slot) { slot.getWorldPosition(out); slot.getWorldQuaternion(qa); } a.set(0, (o - 1) * H * .5 + o * H * .28 - H * .02, 0).applyQuaternion(qa).add(out); qa.multiply(flip);
    const d = .24, th = tanY * d, fit = Math.max(H / 2 / (th * area.ay * .90), W / 2 / (th * aspect * area.ax * .84)); b.set(0, 0, -d * fit).applyQuaternion(head.quaternion); qb.copy(head.quaternion);
    mesh.position.copy(a).lerp(b, k); mesh.quaternion.copy(qa).slerp(qb, k); mesh.scale.setScalar(1);
    if (this.away >= 0) { this.away += dt / .45; const e = ease(Math.min(1, this.away)); b.set(-th * aspect * fit * .75, -th * fit * 1.5, -d * fit).applyQuaternion(head.quaternion); mesh.position.lerp(b, e); mesh.scale.setScalar(1 - .75 * e); if (this.away >= 1) { this.t = -1; mesh.visible = false; this.done(); } }
    if (this.t > 17 && this.away < 0) this.put();
    return true;
  },
};
