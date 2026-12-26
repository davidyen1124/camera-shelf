import * as THREE from 'three';

/** One renderer for everything; full-screen passes run through `Pass`. */
export const canvas = document.getElementById('view') as HTMLCanvasElement;
export const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.autoClear = false;
renderer.toneMapping = THREE.AgXToneMapping;
export const gl = renderer.getContext() as WebGL2RenderingContext;
export const phone = Math.min(screen.width, screen.height) < 600 && matchMedia('(pointer: coarse)').matches;

const quad = new THREE.BufferGeometry();
quad.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const cam = new THREE.Camera();

const HEAD = `precision highp float; precision highp sampler3D; precision highp sampler2DArray;
#define PI 3.14159265
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
/* light kept in 8 bits: y=(v/(v+1))^(1/2.2) */
vec3 dec(vec3 y){vec3 t=pow(y,vec3(2.2));return t/max(1.-t,.0075);}
vec3 enc(vec3 v){return pow(v/(v+1.),vec3(1./2.2));}
vec3 toLin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 toS(vec3 c){c=max(c,0.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
`;

export type U = Record<string, THREE.IUniform>;
export class Pass {
  mat: THREE.RawShaderMaterial; scene = new THREE.Scene(); u: U;
  constructor(frag: string, u: U, defines: Record<string, string | number> = {}) {
    this.u = u;
    this.mat = new THREE.RawShaderMaterial({
      glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, uniforms: u, defines,
      vertexShader: 'in vec3 position; out vec2 uv; void main(){uv=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}',
      fragmentShader: HEAD + 'in vec2 uv; layout(location=0) out vec4 O;\n' + frag,
    });
    const m = new THREE.Mesh(quad, this.mat); m.frustumCulled = false; this.scene.add(m);
  }
  run(to: THREE.WebGLRenderTarget | null) { renderer.setRenderTarget(to); renderer.render(this.scene, cam); }
}

export function light(w: number, h: number, mips = false) {
  return new THREE.WebGLRenderTarget(w, h, {
    type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, generateMipmaps: mips,
    minFilter: mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, magFilter: THREE.LinearFilter,
  });
}
export function picture(w: number, h: number) {
  return new THREE.WebGLRenderTarget(w, h, { type: THREE.UnsignedByteType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter });
}
export async function bitmap(url: string) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${r.status} ${url}`);
  return createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
}
export function plain(tex: THREE.Texture, mips = false) {
  tex.colorSpace = THREE.NoColorSpace; tex.flipY = false; tex.premultiplyAlpha = false; tex.generateMipmaps = mips;
  tex.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; tex.magFilter = THREE.LinearFilter; tex.needsUpdate = true;
  return tex;
}
export const none = plain(new THREE.DataTexture(new Uint8Array([0, 0, 0, 0]), 1, 1));
