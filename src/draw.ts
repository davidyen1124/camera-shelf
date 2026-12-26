import * as THREE from 'three';
/** Small pictures drawn in code: the date lamp, frame counters, the digital camera's screen marks. */
const SEG: Record<string, string> = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg' };
export function digits(c: CanvasRenderingContext2D, s: string, x: number, y: number, h: number, w = h * .55, k = h * .13) {
  for (const ch of s) {
    if (ch === "'") { c.fillRect(x + w * .3, y, k * .9, h * .24); x += w * .75; continue; }
    if (ch === ' ') { x += w * .6; continue; }
    const g = k * .35, H = (a: number) => { c.beginPath(); c.moveTo(x + g, y + a); c.lineTo(x + k + g, y + a - k / 2); c.lineTo(x + w - k - g, y + a - k / 2); c.lineTo(x + w - g, y + a); c.lineTo(x + w - k - g, y + a + k / 2); c.lineTo(x + k + g, y + a + k / 2); c.fill(); };
    const V = (a: number, b: number) => { c.beginPath(); c.moveTo(x + a, y + b + g); c.lineTo(x + a + k / 2, y + b + k); c.lineTo(x + a + k / 2, y + b + h / 2 - k); c.lineTo(x + a, y + b + h / 2 - g); c.lineTo(x + a - k / 2, y + b + h / 2 - k); c.lineTo(x + a - k / 2, y + b + k); c.fill(); };
    for (const q of SEG[ch] || '') { if (q === 'a') H(0); if (q === 'g') H(h / 2); if (q === 'd') H(h); if (q === 'f') V(0, 0); if (q === 'b') V(w, 0); if (q === 'e') V(0, h / 2); if (q === 'c') V(w, h / 2); }
    x += w + k * 1.9;
  }
  return x;
}
export function sheet(w: number, h: number) {
  const el = document.createElement('canvas'); el.width = w; el.height = h; const c = el.getContext('2d')!, t = new THREE.CanvasTexture(el); t.colorSpace = THREE.NoColorSpace; t.flipY = false; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter;
  return { c, t, w, h, clear() { c.clearRect(0, 0, w, h); } };
}
export const today = () => { const d = new Date(), p = (n: number) => String(n).padStart(2, ' '); return `'${String(d.getFullYear()).slice(2)} ${p(d.getMonth() + 1)} ${p(d.getDate())}`; };
/** the little display on the back that sets the date lamp */
export function dateCell(s: ReturnType<typeof sheet>, on: boolean) {
  const c = s.c, g = c.createLinearGradient(0, 0, 0, s.h); g.addColorStop(0, '#6f7767'); g.addColorStop(.16, '#929b87'); g.addColorStop(1, '#a0a893'); c.fillStyle = g; c.fillRect(0, 0, s.w, s.h);
  const dh = Math.min(s.h * .46, s.w * .165), y0 = (s.h - dh) / 2, put = (x: number, y: number, a: string) => { c.fillStyle = a; if (on) digits(c, today().slice(1), x, y, dh, dh * .44); else for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) c.fillRect(x + s.w * (.29 * i + .11 * j), y + s.h * .21, s.w * .07, s.h * .05); };
  put(s.w * .13 + 3, y0 + 4, 'rgba(40,46,36,.25)'); put(s.w * .13, y0, '#1d211b'); s.t.needsUpdate = true;
}
export function stamp(text: string) { const s = sheet(512, 96); s.c.fillStyle = '#fff'; s.c.filter = 'blur(1.5px)'; const w = digits(s.c, text, 14, 18, 56); void w; s.t.needsUpdate = true; return s.t; }
