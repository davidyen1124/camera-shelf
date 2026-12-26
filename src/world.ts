import * as THREE from 'three';
import { Pass, bitmap, gl, light, none, phone, plain, renderer } from './gpu';

/** Where you are: a real place kept as light (Poly Haven HDR), or your own camera. */
export type Place = { id: string; name: string; yaw: number; pitch: number; ev: number; room: number };
export const PLACES: Place[] = [
  { id: 'christmas', name: 'Christmas room', yaw: 49, pitch: -4, ev: 7, room: 4 },
  { id: 'venice', name: 'Venice', yaw: 14, pitch: 0, ev: 10, room: 40 },
  { id: 'square', name: 'Night square', yaw: 60, pitch: 2, ev: 4, room: 25 },
  { id: 'street', name: 'London street', yaw: 50, pitch: 2, ev: 14, room: 40 },
  { id: 'park', name: 'Autumn park', yaw: 30, pitch: 3, ev: 13, room: 12 },
  { id: 'studio', name: "Painter's room", yaw: 38, pitch: 0, ev: 8, room: 3.5 },
];

const LAYERS = phone ? 14 : 24, TX = 16, TY = 8, SIZE = 1028;
const index = new Uint8Array(TX * TY * 4).fill(255);
const indexTex = new THREE.DataTexture(index, TX, TY); indexTex.needsUpdate = true;
let tiles: THREE.DataArrayTexture | null = null;
const slots: { key: string; used: number; x: number; y: number }[] = [];
const wanted = new Map<string, 'loading' | 'ready' | 'failed'>();

const WORLD = `
uniform sampler2D base,video,idx; uniform sampler2DArray tiles; uniform mat3 rot; uniform vec2 tanF,crop; uniform mat2 turn,quarter;
uniform float isVideo,lod,ss; uniform vec2 px;
vec3 raw(vec2 w){
  vec2 q=vec2(fract(w.x)*16.,clamp(w.y,0.,.99999)*8.), t=floor(q); vec4 i=texelFetch(idx,ivec2(t),0);
  if(lod<1.5&&i.r<.99) return textureLod(tiles,vec3(((q-t)*1024.+2.)/1028.,floor(i.r*255.+.5)),0.).rgb;
  return textureLod(base,w,max(lod-2.,0.)).rgb;
}
vec3 place(vec2 p){
  vec3 d=normalize(rot*vec3(p*tanF,-1.)); float u=atan(d.x,-d.z)/(2.*PI)+.5, v=acos(clamp(d.y,-1.,1.))/PI;
  vec3 e=raw(vec2(u,v)); float m=max(e.r,max(e.g,e.b));
  if(m>.8){ /* close to white the files have few steps left: smooth them, but never across an edge */
    vec3 a=e; float n=1.; float R=(lod<1.5?.0011:.0034);
    for(int k=1;k<=14;k++){ float f=float(k), g=f*2.39996; vec3 c=raw(vec2(u,v)+vec2(cos(g),2.*sin(g))*R*sqrt(f/14.)); vec3 d=c-e; float w=exp(-dot(d,d)*900.); a+=c*w; n+=w; }
    e=mix(e,a/n,smoothstep(.8,.88,m)); }
  return dec(e);
}
/* a phone or laptop has already made a contrasty picture of the light: take its contrast out, open the highlights up again */
vec3 seen(vec2 p){
  vec2 q=quarter*((turn*p)*crop); vec3 l=toLin(texture(video,vec2(.5+q.x*.5,.5-q.y*.5)).rgb);
  l=l/(1.-.78*pow(l,vec3(2.2))); return .18*pow(max(l,vec3(.0008))/.18,vec3(.80));
}
void main(){
  vec2 p=uv*2.-1.; vec3 s=vec3(0.);
  if(isVideo>.5) s=seen(p);
  else if(ss>.5){ for(int k=0;k<4;k++){ vec2 o=(vec2(float(k&1),float(k>>1))-.5)*.5; s+=place(p+o*2.*px); } s*=.25; }
  else s=place(p);
  O=vec4(min(s,vec3(200.)),1.);
}`;
const worldU = {
  base: { value: none as THREE.Texture }, video: { value: none as THREE.Texture }, idx: { value: indexTex }, tiles: { value: null as THREE.Texture | null },
  rot: { value: new THREE.Matrix3() }, tanF: { value: new THREE.Vector2(1, 1) }, crop: { value: new THREE.Vector2(1, 1) }, turn: { value: new Float32Array([1, 0, 0, 1]) }, quarter: { value: new Float32Array([1, 0, 0, 1]) },
  isVideo: { value: 0 }, lod: { value: 0 }, ss: { value: 0 }, px: { value: new THREE.Vector2() },
};
const worldPass = new Pass(WORLD, worldU);

/** Light from every side, for the camera in your hands. */
const skyU = { wb: { value: new THREE.Vector3(1, 1, 1) }, map: { value: none as THREE.Texture }, isVideo: { value: 0 }, gain: { value: 1 }, quarter: worldU.quarter };
const sky = new THREE.Scene();
sky.add(new THREE.Mesh(new THREE.BoxGeometry(10, 10, 10), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: skyU,
  vertexShader: 'varying vec3 d; void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 d; uniform sampler2D map; uniform float isVideo,gain; uniform vec3 wb; uniform mat2 quarter;
  void main(){ vec3 n=normalize(d); vec3 c;
    if(isVideo>.5){ float f=smoothstep(-1.,.9,abs(n.z)); vec2 q=quarter*clamp(n.xy/(abs(n.z)+.35)*.6,-1.,1.);
      c=texture2D(map,vec2(.5+q.x*.5,.5-q.y*.5)).rgb; c=pow(c,vec3(2.2)); c=c/(1.-.78*pow(c,vec3(2.2))); c=mix(vec3(.12),c,.35+.65*f); c*=1.+.5*max(n.y,0.); }
    else { vec2 u=vec2(atan(n.x,-n.z)/6.2831853+.5,acos(clamp(n.y,-1.,1.))/3.14159265); vec3 t=pow(textureLod(map,u,0.).rgb,vec3(2.2)); c=t/max(1.-t,.0075); }
    gl_FragColor=vec4(min(c*gain*wb,vec3(120.)),1.); }`,
})));
/** the light on the camera, half balanced to white the way a phone does it: silver stays silver in a room full of candles */
const tiny = document.createElement('canvas'); tiny.width = 16; tiny.height = 8;
const lum = new Float32Array(128); let isVid = false;
function balance(src: CanvasImageSource, video = false) {
  const c = tiny.getContext('2d', { willReadFrequently: true })!; c.imageSmoothingQuality = 'high'; c.drawImage(src, 0, 0, 16, 8); const d = c.getImageData(0, 0, 16, 8).data, s = [1e-4, 1e-4, 1e-4]; isVid = video;
  for (let i = 0; i < 128; i++) { const w = video ? 1 : Math.sin(((i >> 4) + .5) / 8 * Math.PI); for (let k = 0; k < 3; k++) { const t = (d[i * 4 + k] / 255) ** 2.2; const x = Math.min(60, t / Math.max(1 - t, .0075)); s[k] += w * t / Math.max(1 - t, .02); if (!k) lum[i] = 0; lum[i] += x * [.2126, .7152, .0722][k]; } }
  const l = .2126 * s[0] + .7152 * s[1] + .0722 * s[2]; skyU.wb.value.set((l / s[0]) ** .55, (l / s[1]) ** .55, Math.min(2.5, (l / s[2]) ** .55));
}
/** how much light falls on the back of the camera when you look along yaw: the sum over the half of the room behind you */
export function behind(yaw: number) {
  if (isVid) return lum.reduce((a, b) => a + b, 0) / 128; let sum = 0, all = 0;
  for (let i = 0; i < 128; i++) { const th = ((i >> 4) + .5) / 8 * Math.PI, ph = ((i % 16) + .5) / 16 * Math.PI * 2 - Math.PI, w = Math.sin(th), c = -Math.sin(th) * Math.cos(ph - yaw) * .97 + Math.cos(th) * .24; if (c > 0) { sum += lum[i] * w * c; all += w * c; } }
  return sum / all;
}
/** a camera starts with black frames: wait until there is a picture, or 1.5 seconds */
async function firstLight(v: HTMLVideoElement) {
  const c = tiny.getContext('2d', { willReadFrequently: true })!, end = performance.now() + 1500;
  while (performance.now() < end) { await new Promise(r => setTimeout(r, 60)); if (v.readyState < 2) continue; c.drawImage(v, 0, 0, 16, 8); const d = c.getImageData(0, 0, 16, 8).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] + d[i + 1] + d[i + 2]; if (s / 384 > 9) { await new Promise(r => setTimeout(r, 120)); return; } }
}
const pmrem = new THREE.PMREMGenerator(renderer);
let env: THREE.WebGLRenderTarget | null = null;

export type Look = { m: THREE.Matrix4; roll: number };
/** fovX/fovY: what lands on the film. A finder shows a little more (1 / fm). */
export type View = { fovX: number; fovY: number; roll: number; finder: boolean; fm: number };

/** Safari on an open iPhone Duo can forget a quarter turn (WebKit bugs 329983 and 333682: fixed in iOS 27.2.1, but it comes back after switching tabs).
 *  The Duo's cameras stand upright when it is open sideways, so on that screen a right picture never has the shape of the screen. Has it the same shape,
 *  then it still lies on its side: the back camera's picture needs a quarter to the left, the front camera's a quarter to the right.
 *  `screen` keeps the size of the outer display (466 x 678) on both, only the window follows a fold: 951 x 669 open, or half of that next to another window. */
const duo = /^Apple/.test(navigator.vendor) && navigator.maxTouchPoints > 0 && Math.min(screen.width, screen.height) < 740 && Math.max(screen.width, screen.height) / Math.min(screen.width, screen.height) < 1.6;
const wide = () => (screen.orientation?.type ?? (Math.abs(Number(window.orientation)) === 90 ? 'landscape' : 'portrait')).startsWith('landscape');
const open = () => Math.max(outerWidth, outerHeight) > 720 || (wide() && outerHeight > outerWidth);
const lying = (v: HTMLVideoElement) => duo && v.videoWidth !== v.videoHeight && open() && wide() === v.videoWidth > v.videoHeight;

class World {
  place = PLACES[0]; video: HTMLVideoElement | null = null; facing: 'user' | 'environment' = 'user';
  yaw = 0; pitch = 0; onEnv = (_: THREE.Texture) => {}; private baseTex: THREE.Texture | null = null; private tick = 0; private gen = 0; /** goes up when the picture changes to another place or camera */ source = 0;
  get isVideo() { return !!this.video; }
  /** the first picture on screen; the tiles follow */
  async go(p: Place) {
    const g = ++this.gen, root = `./places/${p.id}/`;
    const [b, e] = await Promise.all([bitmap(root + 'base.webp'), bitmap(root + 'env.webp')]);
    if (g !== this.gen) { b.close(); e.close(); return false; }
    this.source++; this.stopVideo(); this.place = p; this.yaw = p.yaw * Math.PI / 180; this.pitch = p.pitch * Math.PI / 180;
    index.fill(255); indexTex.needsUpdate = true; slots.length = 0; wanted.clear();
    this.baseTex?.dispose();
    const t = plain(new THREE.Texture(b as unknown as HTMLImageElement), true); t.wrapS = THREE.RepeatWrapping; this.baseTex = t; worldU.base.value = t; worldU.isVideo.value = 0;
    const et = plain(new THREE.Texture(e as unknown as HTMLImageElement)); et.wrapS = THREE.RepeatWrapping; skyU.map.value = et; skyU.isVideo.value = 0; balance(e); this.light(); et.dispose();
    return true;
  }
  light() {
    const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
    const n = pmrem.fromScene(sky, 0, .1, 100); renderer.toneMapping = tm;
    env?.dispose(); env = n; this.onEnv(n.texture);
  }
  async useCamera(facing: 'user' | 'environment') {
    const s = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: facing, width: { ideal: 2560 }, height: { ideal: 1440 } } });
    const v = document.createElement('video'); v.playsInline = true; v.muted = true; v.srcObject = s; await v.play();
    const t = new THREE.VideoTexture(v); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
    await firstLight(v); t.needsUpdate = true; renderer.initTexture(t);   // the place stays until your camera really sees something
    this.gen++; this.source++; this.stopVideo(); this.video = v; const real = s.getVideoTracks()[0].getSettings().facingMode; this.facing = (real as 'user') || facing;
    worldU.video.value = t; worldU.isVideo.value = 1; skyU.map.value = t; skyU.isVideo.value = 1; this.yaw = this.pitch = 0;
    this.upright(v); balance(v, true); this.light();
  }
  /** how the camera's picture has to be turned to stand upright; Safari may change its mind at any frame */
  private upright(v: HTMLVideoElement) { const Q = worldU.quarter.value, l = lying(v), s = this.facing === 'user' ? 1 : -1; Q[0] = Q[3] = l ? 0 : 1; Q[1] = l ? s : 0; Q[2] = l ? -s : 0; return l; }
  stopVideo() {
    if (!this.video) return;
    (this.video.srcObject as MediaStream).getTracks().forEach(t => t.stop()); (worldU.video.value as THREE.Texture).dispose(); worldU.video.value = none; this.video = null; worldU.isVideo.value = 0;
  }
  /** the light that falls on a frame: `look` is where the photographer faces */
  draw(to: THREE.WebGLRenderTarget, look: THREE.Matrix4, v: View, o: { mirror?: boolean; ss?: boolean; blur?: number } = {}) {
    const m = v.finder ? v.fm : 1, c = Math.cos(v.roll), s = Math.sin(v.roll);
    if (this.video) {
      const w = this.video.videoWidth || 1, h = this.video.videoHeight || 1, V = this.upright(this.video) ? h / w : w / h, A = v.fovX / v.fovY, up = Math.abs(s) > .5, a = up ? 1 / A : A;
      let cx = 1, cy = 1; if (a > V) cy = V / a; else cx = a / V;   // the frame inside the video, as it stands on the screen
      const k = v.finder ? 1 : v.fm; worldU.crop.value.set(cx * k * (o.mirror ? -1 : 1), cy * k);
      const T = worldU.turn.value; T[0] = c; T[1] = s; T[2] = -s; T[3] = c;
    }
    const R = new THREE.Matrix4().copy(look).multiply(new THREE.Matrix4().makeRotationZ(v.roll));
    if (o.mirror && !this.video) R.multiply(new THREE.Matrix4().makeScale(-1, 1, 1));
    worldU.rot.value.setFromMatrix4(R); worldU.tanF.value.set(Math.tan(v.fovX / 2) / m, Math.tan(v.fovY / 2) / m);
    const per = 16384 * (2 * Math.atan(worldU.tanF.value.x)) / (2 * Math.PI) / to.width;
    worldU.lod.value = Math.max(0, Math.log2(per)) + (o.blur || 0); worldU.ss.value = o.ss ? 1 : 0; worldU.px.value.set(1 / to.width, 1 / to.height);
    worldPass.run(to);
  }
  /** which sharp tiles a frame needs, nearest to the middle first */
  need(look: THREE.Matrix4, v: View) {
    const out = new Map<string, number>(), d = new THREE.Vector3(), R = new THREE.Matrix4().copy(look).multiply(new THREE.Matrix4().makeRotationZ(v.roll));
    const tx = Math.tan(v.fovX / 2), ty = Math.tan(v.fovY / 2);
    for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) {
      d.set(i / 4 * tx, j / 4 * ty, -1).transformDirection(R);
      const u = Math.atan2(d.x, -d.z) / (2 * Math.PI) + .5, w = Math.acos(Math.max(-1, Math.min(1, d.y))) / Math.PI;
      const k = `${Math.min(15, Math.floor(u * 16))}_${Math.min(7, Math.floor(w * 8))}`; out.set(k, Math.min(out.get(k) ?? 99, i * i + j * j));
    }
    return [...out.entries()].sort((a, b) => a[1] - b[1]).map(e => e[0]).slice(0, LAYERS);
  }
  stream(look: THREE.Matrix4, v: View) {
    if (this.video) return true;
    const n = this.need(look, v); this.tick++; let ok = true, busy = 0; for (const s of wanted.values()) if (s === 'loading') busy++;
    for (const k of n) {
      const st = wanted.get(k); const sl = slots.find(s => s.key === k); if (sl) sl.used = this.tick;
      if (st !== 'ready' && st !== 'failed') ok = false;
      if (!st && busy < 4) { busy++; void this.tile(k); }
    }
    return ok;
  }
  private async tile(k: string) {
    const g = this.gen; wanted.set(k, 'loading');
    try {
      const b = await bitmap(`./places/${this.place.id}/t/${k}.webp`); if (g !== this.gen) { b.close(); return; }
      if (!tiles) {
        tiles = new THREE.DataArrayTexture(null, SIZE, SIZE, LAYERS); tiles.format = THREE.RGBAFormat; tiles.type = THREE.UnsignedByteType; tiles.minFilter = tiles.magFilter = THREE.LinearFilter; tiles.generateMipmaps = false; tiles.source.dataReady = false; tiles.needsUpdate = true;
        renderer.initTexture(tiles); worldU.tiles.value = tiles;
      }
      let z = slots.length; if (z >= LAYERS) { z = slots.reduce((a, s, i) => s.used < slots[a].used ? i : a, 0); const o = slots[z]; wanted.delete(o.key); index[(o.y * TX + o.x) * 4] = 255; }
      const h = (renderer.properties.get(tiles) as { __webglTexture: WebGLTexture }).__webglTexture;
      renderer.state.activeTexture(gl.TEXTURE0); renderer.state.bindTexture(gl.TEXTURE_2D_ARRAY, h);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
      gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, z, SIZE, SIZE, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close();
      const [x, y] = k.split('_').map(Number); slots[z] = { key: k, used: this.tick, x, y }; index[(y * TX + x) * 4] = z; indexTex.needsUpdate = true; wanted.set(k, 'ready');
    } catch { if (g === this.gen) wanted.set(k, 'failed'); }
  }
}
export const world = new World();

/** The place behind the camera, a little out of focus. */
const bgA = light(4, 4), bgB = light(4, 4);
const blurPass = new Pass(`uniform sampler2D t; uniform vec2 d; void main(){ vec3 s=vec3(0.); float w=0.; for(int i=-6;i<=6;i++){ float g=exp(-float(i*i)/14.); s+=texture(t,uv+d*float(i)).rgb*g; w+=g; } O=vec4(s/w,1.); }`, { t: { value: none as THREE.Texture }, d: { value: new THREE.Vector2() } });
const showMat = new THREE.ShaderMaterial({
  depthTest: false, depthWrite: false, transparent: true, uniforms: { t: { value: none as THREE.Texture }, dim: { value: 1 }, alpha: { value: 1 } },
  vertexShader: 'varying vec2 u; void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `varying vec2 u; uniform sampler2D t; uniform float dim,alpha; void main(){ gl_FragColor=vec4(texture2D(t,u).rgb*dim,alpha);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb+=(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)-.5)/255.; }`,
});
const showScene = new THREE.Scene(); { const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), showMat); m.frustumCulled = false; showScene.add(m); }
const flat = new THREE.Camera();
export function backdrop(look: THREE.Matrix4, fovY: number, aspect: number, dim: number, mirror: boolean, fresh = true, alpha = 1) {
  const h = 420, w = Math.round(h * aspect); if (bgA.width !== w || bgA.height !== h) { bgA.setSize(w, h); bgB.setSize(w, h); fresh = true; }
  if (fresh) {
  world.draw(bgA, look, { fovX: 2 * Math.atan(Math.tan(fovY / 2) * aspect), fovY, roll: 0, finder: false, fm: 1 }, { mirror, blur: 1 });
  for (const s of [1, 2.2]) {
    blurPass.u.t.value = bgA.texture; blurPass.u.d.value.set(s / w, 0); blurPass.run(bgB);
    blurPass.u.t.value = bgB.texture; blurPass.u.d.value.set(0, s / h); blurPass.run(bgA);
  } }
  showMat.uniforms.t.value = bgA.texture; showMat.uniforms.dim.value = dim; showMat.uniforms.alpha.value = alpha;
  renderer.setRenderTarget(null); renderer.render(showScene, flat);
}
