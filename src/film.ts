import * as THREE from 'three';
import { Pass, light, none, picture, plain, renderer } from './gpu';

/** What a lens and a body do to the light before the film sees it. */
export type Lens = {
  bend: number;      // barrel distortion at the corner
  fringe: number;    // colour fringes at the corner, fraction of the frame
  soft: number;      // blur in the middle, mm on the film
  edge: number;      // extra blur in the corner, mm
  dark: number;      // corner darkening, stops
  glow: number;      // veil from dust and simple glass
  leak: number;      // chance of a light leak
};
export type FilmInfo = { grain: number[][]; iso: number; res: number };
export type Film = { id: string; info: FilmInfo; a: THREE.Data3DTexture; b: THREE.Data3DTexture; g: THREE.DataTexture };

const N = 33; let infos: Promise<Record<string, FilmInfo>> | null = null; const films = new Map<string, Promise<Film>>();
function map3(px: Uint16Array) {
  const t = new THREE.Data3DTexture(px, N, N, N); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter;
  t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
export function film(id: string) {
  let f = films.get(id);
  if (!f) {
    f = (async () => {
      infos ??= fetch('./film/films.json').then(r => r.json());
      const [info, r] = await Promise.all([infos, fetch(`./film/${id}.bin`)]);
      if (!r.ok || !r.body) throw new Error(`film ${id}: ${r.status}`);
      const raw = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), n = N * N * N * 3, half = new Uint16Array(4096);
      for (let i = 0; i < 4096; i++) half[i] = THREE.DataUtils.toHalfFloat(i / 4095);
      const [a, b] = [0, 1].map(k => {
        const o = new Uint16Array(N * N * N * 4), at = k * n * 2;
        for (let c = 0; c < 3; c++) for (let row = 0; row < N * N; row++) {
          let v = 0; for (let x = 0; x < N; x++) { const i = (c * N * N + row) * N + x; v = (v + (raw[at + i] | raw[at + n + i] << 8)) & 0xffff; o[(row * N + x) * 4 + c] = half[v]; }
        }
        return map3(o);
      });
      const gc = new Float32Array(64); for (let i = 0; i < 16; i++) for (let c = 0; c < 4; c++) gc[i * 4 + c] = info[id].grain[Math.min(c, 2)][i];
      const h = new Uint16Array(64); gc.forEach((v, i) => { h[i] = THREE.DataUtils.toHalfFloat(v); });
      const g = new THREE.DataTexture(h, 16, 1, THREE.RGBAFormat, THREE.HalfFloatType); g.minFilter = g.magFilter = THREE.LinearFilter; g.needsUpdate = true;
      return { id, info: info[id], a, b, g };
    })();
    f.catch(() => films.delete(id)); films.set(id, f);
  }
  return f;
}

/** Silver clumps: bell-curve noise, wrapped, slightly clumped. */
const noise = (() => {
  const S = 512, a = new Uint16Array(S * S * 4), r = () => { let u = 0; while (!u) u = Math.random(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(6.2831853 * Math.random()); };
  for (let i = 0; i < a.length; i++) a[i] = THREE.DataUtils.toHalfFloat(r());
  const t = new THREE.DataTexture(a, S, S, THREE.RGBAFormat, THREE.HalfFloatType); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
})();

/* 1. the lens: bend, fringes, soft corners, dark corners, flash, the date lamp, leaks */
const lensPass = new Pass(`
uniform sampler2D t,stamp; uniform vec2 size; uniform float bend,fringe,soft,edge,dark,expo,flash,room,leak,seed,isVideo; uniform mat3 rot; uniform vec2 tanF; uniform vec4 stampBox; uniform float stampOn;
vec3 at(vec2 q){return texture(t,q).rgb;}
vec3 leaks(vec2 p){ float s=h12(vec2(seed,3.)), side=s<.5?-1.:1.; vec2 q=vec2(p.x*side,p.y);
  float y=h12(vec2(seed,7.))*1.6-.8, w=.25+h12(vec2(seed,9.))*.5; float a=exp(-pow((q.y-y)/w,2.))*exp((q.x-1.)*mix(3.,7.,h12(vec2(seed,11.))));
  float b=exp(-pow((q.y-y-.1)/(w*.5),2.))*exp((q.x-1.)*9.); return vec3(3.2,.75,.08)*a+vec3(6.,3.4,.9)*b; }
void main(){
  vec2 p=uv*2.-1.; float asp=size.x/size.y, r2=dot(p*vec2(asp,1.),p*vec2(asp,1.))/(asp*asp+1.);
  vec2 q=p*(1.+bend*(r2-1.)*1.); q=q*.5+.5;
  float R=soft+edge*r2*r2; vec3 s=vec3(0.); float w=0.; vec2 e=(q-.5)*fringe*r2;
  for(int i=0;i<14;i++){ float f=float(i)+.5, a=f*2.399963, g=sqrt(f/14.); vec2 o=vec2(cos(a),sin(a))*g*R*vec2(1./asp,1.); float k=1.-.5*g;
    s+=vec3(at(q+o+e).r,at(q+o).g,at(q+o-e).b)*k; w+=k; }
  s/=w;
  if(flash>0.){ /* light falls with distance squared: the ground near your feet, then the room */
    vec3 d=normalize(rot*vec3(p*tanF,-1.)); float D=room; if(isVideo>.5) D=1.3+1.4*r2; else if(d.y<-.02) D=min(D,1.55/-d.y);
    vec3 around=vec3(0.); for(int i=0;i<16;i++){ float a=(float(i)+h12(gl_FragCoord.xy)*.9)*2.399963,g=sqrt((float(i)+.5)/16.)*.15; around+=textureLod(t,q+vec2(cos(a),sin(a)*asp)*g,5.).rgb; } around/=16.; vec3 alb=clamp(.24*s/max(vec3(lum(around)),.02),0.,.85);
    float beam=exp(-r2*.9); s+=alb*flash*beam/(D*D)*vec3(.96,1.,1.1); }
  s*=expo*exp2(-dark*(r2*.55+r2*r2*.45));
  if(leak>.5) s+=leaks(p)*.55;
  if(stampOn>.5){ vec2 b=(uv-stampBox.xy)/stampBox.zw; if(all(greaterThan(b,vec2(0.)))&&all(lessThan(b,vec2(1.)))){ float k=texture(stamp,vec2(b.x,1.-b.y)).a; s=s*(1.-.6*k)+k*vec3(3.4,.50,.02); } }
  O=vec4(min(s,vec3(200.)),1.);
}`, {
  t: { value: none as THREE.Texture }, stamp: { value: none as THREE.Texture }, size: { value: new THREE.Vector2() }, bend: { value: 0 }, fringe: { value: 0 }, soft: { value: 0 }, edge: { value: 0 }, dark: { value: 0 },
  expo: { value: 1 }, flash: { value: 0 }, room: { value: 10 }, leak: { value: 0 }, seed: { value: 1 }, isVideo: { value: 0 }, rot: { value: new THREE.Matrix3() }, tanF: { value: new THREE.Vector2() }, stampBox: { value: new THREE.Vector4() }, stampOn: { value: 0 },
});

/* 2. the film: light scatters in the base, dyes form, grain sits in the dye, then the print */
const GLOW = `
uniform sampler2D t,noise; uniform vec2 size; uniform float mm,glow,halo,grain,time,mono;
vec3 disc(vec2 q,float R,float turn){ /* R: fraction of the width */
  float l=max(0.,log2(R*size.x*.55)), asp=size.x/size.y; vec3 s=vec3(0.); float w=0.;
  for(int i=0;i<16;i++){ float f=float(i)+.5,a=f*2.399963+turn,g=sqrt(f/16.); float k=exp(-g*g*2.); s+=textureLod(t,q+vec2(cos(a),sin(a)*asp)*g*R,l).rgb*k; w+=k; }
  return s/w; }
vec3 lit(vec2 q){ vec3 x=texture(t,q).rgb;
  vec3 near=disc(q,.16/mm,1.), mid=disc(q,.55/mm,.3), wide=disc(q,.11,2.);
  x+=halo*(near*vec3(.055,.012,.002)+mid*vec3(.030,.004,.0));      /* red ring round lamps */
  return mix(x,wide,glow*.55)+mid*glow*.25; }`;
const filmPass = new Pass(GLOW + `
uniform sampler3D A,B; uniform sampler2D curve; uniform float iris;
vec3 map(sampler3D m,vec3 g){return texture(m,clamp(g,0.,1.)*(32./33.)+.5/33.).rgb;}
void main(){
  vec3 x=lit(uv); vec3 D=map(A,(log2(max(x,1e-6)/.18)+10.)/18.);
  vec3 sg=vec3(texture(curve,vec2(D.r*.9375+.03125,.5)).r,texture(curve,vec2(D.g*.9375+.03125,.5)).g,texture(curve,vec2(D.b*.9375+.03125,.5)).b);
  float per=size.x/mm;                                   /* pixels in a millimetre of film */
  float clump=max(1.,per/38.);                           /* a clump is about 1/38 mm: never finer than a pixel */
  vec2 q=uv*size/clump/512.; vec2 o=vec2(h12(vec2(time,1.)),h12(vec2(time,2.)));
  vec3 n=texture(noise,q+o).rgb*.8+texture(noise,mat2(.8,.6,-.6,.8)*q*.53+o.yx).gbr*.6;
  if(mono>.5) n=vec3(n.r);
  D+=n*sg*grain*.0425*(per/clump);
  vec3 c=map(B,D); c+=(h12(gl_FragCoord.xy+time)-.5)/255.; O=vec4(c,1.);
}`, {
  t: { value: none as THREE.Texture }, noise: { value: noise }, size: { value: new THREE.Vector2() }, mm: { value: 36 }, glow: { value: 0 }, halo: { value: 1 }, grain: { value: 1 }, time: { value: 0 }, mono: { value: 0 },
  A: { value: null as THREE.Texture | null }, B: { value: null as THREE.Texture | null }, curve: { value: none as THREE.Texture }, iris: { value: 0 },
});

/* 2b. an early digital sensor: no published map, our own model */
const chipPass = new Pass(GLOW + `
uniform float mode;
vec3 tone(vec3 c){ c=toS(clamp(c,0.,1.)); vec3 s=c*c*(3.-2.*c); return mix(c,s,.42); }
void main(){
  vec2 e=1./size; vec3 x=mix(texture(t,uv).rgb,disc(uv,.11,2.),glow*.5); vec3 avg=textureLod(t,vec2(.5),9.).rgb; x*=mix(vec3(1.),clamp(lum(avg)/max(avg,vec3(1e-4)),.7,1.7),.42)*vec3(.98,1.,1.04);   /* its guess at white */
  float a=lum(texture(t,uv+vec2(e.x*1.4,0.)).rgb+texture(t,uv-vec2(e.x*1.4,0.)).rgb+texture(t,uv+vec2(0.,e.y*1.4)).rgb+texture(t,uv-vec2(0.,e.y*1.4)).rgb)*.25;
  float l=lum(x); x*=1.+clamp((l-a)/(a+.03),-.45,.45)*.85;                         /* in-camera sharpening */
  float sm=0.; for(int i=0;i<10;i++) sm+=max(0.,lum(textureLod(t,vec2(uv.x,(float(i)+.5)/10.),2.).rgb)-26.); x+=min(sm*.004,.22)*vec3(.85,.7,1.);   /* a bright lamp smears up and down the chip */
  vec2 q=uv*size/512.; vec2 o=vec2(h12(vec2(time,1.)),h12(vec2(time,2.)));
  vec3 n=texture(noise,q+o).rgb, m=texture(noise,q*.22+o.yx).rgb; float sd=sqrt(max(l,0.)*.00035+.00006)*grain;
  x+=n*sd*vec3(1.1,.8,1.5)+(m-dot(m,vec3(.333)))*sd*1.3;                                      /* speckles, and blotches of colour in the dark */
  x*=1.3; x=min(x,vec3(1.));                                                                       /* the chip is full: it just stops */
  vec3 c=tone(x); float g=lum(c); c=mode<.5?mix(vec3(g),c,1.08):mode<1.5?mix(vec3(g),c,1.5):mode<2.5?vec3(g):mix(vec3(.16,.07,.02),vec3(1.,.90,.72),g)*(.35+.65*sqrt(g)); c=clamp(c,0.,1.); O=vec4(c,1.);
}`, { t: { value: none as THREE.Texture }, noise: { value: noise }, size: { value: new THREE.Vector2() }, mm: { value: 7.2 }, glow: { value: 0 }, halo: { value: 0 }, grain: { value: 1 }, time: { value: 0 }, mono: { value: 0 }, mode: { value: 0 } });

const meterPass = new Pass(`uniform sampler2D t; uniform float lod; void main(){ float l=log2(max(lum(textureLod(t,uv,lod).rgb),1e-5)); O=vec4(vec3((l+14.)/22.),1.); }`, { t: { value: none as THREE.Texture }, lod: { value: 3 } });
const meterT = picture(8, 8), meterPx = new Uint8Array(256); let busy = false;
/** middle-weighted light meter, in stops over grey; answers through the callback a frame or two later */
export function meter(scene: THREE.WebGLRenderTarget, cb: (stops: number) => void) {
  if (busy) return; busy = true;
  meterPass.u.t.value = scene.texture; meterPass.u.lod.value = Math.log2(scene.width / 8); meterPass.run(meterT);
  const read = () => { let s = 0, w = 0; for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { const k = Math.exp(-((x - 3.5) ** 2 + (y - 3.5) ** 2) / 9); s += (meterPx[(y * 8 + x) * 4] / 255 * 22 - 14) * k; w += k; } cb(s / w - Math.log2(.18)); };
  renderer.readRenderTargetPixelsAsync(meterT, 0, 0, 8, 8, meterPx).then(read, () => {}).finally(() => { busy = false; });
}

export type Shot = {
  mm: number; lens: Lens; film: Film | null; expo: number; flash: number; room: number; leak: boolean; seed: number; grain: number; halo: number; mono: boolean; mode?: number;
  isVideo: boolean; look: THREE.Matrix4; tanX: number; tanY: number; stamp: { tex: THREE.Texture; box: [number, number, number, number] } | null;
};
/** light in, finished picture out */
export function develop(scene: THREE.WebGLRenderTarget, mid: THREE.WebGLRenderTarget, out: THREE.WebGLRenderTarget, s: Shot) {
  const L = lensPass.u, h = s.mm * scene.height / scene.width;
  L.t.value = scene.texture; L.size.value.set(scene.width, scene.height); L.bend.value = s.lens.bend; L.fringe.value = s.lens.fringe; L.soft.value = s.lens.soft / h; L.edge.value = s.lens.edge / h; L.dark.value = s.lens.dark;
  L.expo.value = s.expo; L.flash.value = s.flash; L.room.value = s.room; L.leak.value = s.leak ? 1 : 0; L.seed.value = s.seed; L.isVideo.value = s.isVideo ? 1 : 0; L.rot.value.setFromMatrix4(s.look); L.tanF.value.set(s.tanX, s.tanY);
  L.stampOn.value = s.stamp ? 1 : 0; if (s.stamp) { L.stamp.value = s.stamp.tex; L.stampBox.value.fromArray(s.stamp.box); }
  lensPass.run(mid);
  const p = s.film ? filmPass : chipPass, u = p.u;
  u.t.value = mid.texture; u.size.value.set(mid.width, mid.height); u.mm.value = s.mm; u.glow.value = s.lens.glow; u.halo.value = s.halo; u.grain.value = s.grain; u.time.value = s.seed % 97; u.mono.value = s.mono ? 1 : 0;
  if (!s.film) u.mode.value = s.mode ?? 0;
  if (s.film) { u.A.value = s.film.a; u.B.value = s.film.b; u.curve.value = s.film.g; }
  p.run(out);
}
export const makeLight = light, makePicture = picture;

/* the kept light, like a negative: 8 bits a colour, back to light when another film is tried */
const packPass = new Pass(`uniform sampler2D t; void main(){ O=vec4(enc(texture(t,vec2(uv.x,1.-uv.y)).rgb)+(h12(gl_FragCoord.xy)-.5)/255.,1.); }`, { t: { value: none as THREE.Texture } });
const openPass = new Pass(`uniform sampler2D t; void main(){ O=vec4(dec(texture(t,vec2(uv.x,1.-uv.y)).rgb),1.); }`, { t: { value: none as THREE.Texture } });
const copyPass = new Pass(`uniform sampler2D t; void main(){ O=vec4(texture(t,vec2(uv.x,1.-uv.y)).rgb,1.); }`, { t: { value: none as THREE.Texture } });
async function toCanvas(t: THREE.WebGLRenderTarget) {
  const px = new Uint8Array(t.width * t.height * 4); await renderer.readRenderTargetPixelsAsync(t, 0, 0, t.width, t.height, px);
  const c = document.createElement('canvas'); c.width = t.width; c.height = t.height; c.getContext('2d')!.putImageData(new ImageData(new Uint8ClampedArray(px.buffer), t.width, t.height), 0, 0); return c;
}
export async function keepLight(scene: THREE.WebGLRenderTarget) { const t = picture(scene.width, scene.height); packPass.u.t.value = scene.texture; packPass.run(t); const c = await toCanvas(t); t.dispose(); return c; }
export async function openLight(b: Blob, to: THREE.WebGLRenderTarget) {
  const i = await createImageBitmap(b, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }), t = plain(new THREE.Texture(i as unknown as HTMLImageElement)); openPass.u.t.value = t; openPass.run(to); t.dispose(); i.close();
}
export async function readPicture(p: THREE.WebGLRenderTarget) { const t = picture(p.width, p.height); copyPass.u.t.value = p.texture; copyPass.run(t); const c = await toCanvas(t); t.dispose(); return c; }
