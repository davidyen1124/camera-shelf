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
export function stamp(text: string) { const s = sheet(512, 96); s.c.fillStyle = '#fff'; s.c.filter = 'blur(1.5px)'; const w = digits(s.c, text, 14, 18, 56); void w; s.t.needsUpdate = true; return s.t; }
