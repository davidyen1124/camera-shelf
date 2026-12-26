import type { Cam } from './cameras';
import { FILMS } from './cameras';
/** The finished thing: a print with its white border, a slide in its mount, an instant photo, or just the file. */
const el = (w: number, h: number) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')!] as const; };
let grain: HTMLCanvasElement | null = null;
function paper(c: CanvasRenderingContext2D, w: number, h: number, base: string, k: number) {
  c.fillStyle = base; c.fillRect(0, 0, w, h);
  if (!grain) { const [g, x] = el(256, 256), d = x.createImageData(256, 256); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (Math.random() + Math.random() - 1) * 90; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); grain = g; }
  c.save(); c.globalAlpha = k; c.globalCompositeOperation = 'overlay'; c.fillStyle = c.createPattern(grain, 'repeat')!; c.fillRect(0, 0, w, h); c.restore();
}
export function upright(pic: HTMLCanvasElement, roll: number) {
  if (Math.abs(Math.sin(roll)) < .5) return pic;
  const [c, x] = el(pic.height, pic.width); x.translate(0, pic.width); x.rotate(-Math.PI / 2); x.drawImage(pic, 0, 0); return c;
}
export function finish(pic: HTMLCanvasElement, back: Cam['back'], film: string, t: number, n: number) {
  const w = pic.width, h = pic.height, m = Math.max(w, h);
  if (back === 'file') return pic;
  if (back === 'instant') {   // 54 × 86 mm, picture 46 × 62
    const s = w / 46, [c, x] = el(Math.round(54 * s), Math.round(86 * s)); paper(x, c.width, c.height, '#f4f2ec', .09);
    const X = 4 * s, Y = 7 * s; x.drawImage(pic, X, Y); x.strokeStyle = 'rgba(40,40,36,.28)'; x.lineWidth = 1.5; x.strokeRect(X, Y, w, h); return c;
  }
  if (back === 'slide') {     // 50 × 50 mm mount, 36 × 24 behind a slightly smaller window
    const s = m / 36, S = Math.round(50 * s), [c, x] = el(S, S), W = (w / s - 1) * s, H = (h / s - 1) * s, X = (S - W) / 2, Y = (S - H) / 2; paper(x, S, S, '#e9e6dd', .16);
    const e = x.createLinearGradient(0, 0, S, S); e.addColorStop(0, 'rgba(255,255,255,.35)'); e.addColorStop(.5, 'rgba(255,255,255,0)'); e.addColorStop(1, 'rgba(60,45,25,.16)'); x.fillStyle = e; x.fillRect(0, 0, S, S);
    const rr = (a: number, r: number) => { x.beginPath(); x.roundRect(X - a, Y - a, W + 2 * a, H + 2 * a, r + a); };
    x.save(); x.shadowColor = 'rgba(50,40,25,.55)'; x.shadowBlur = s * .7; x.shadowOffsetY = -s * .16; rr(s * .34, s); x.fillStyle = '#cfcabd'; x.fill(); x.restore();
    x.lineWidth = s * .1; x.strokeStyle = 'rgba(255,255,255,.75)'; rr(s * .46, s); x.stroke();
    x.save(); rr(0, s * .9); x.clip(); x.drawImage(pic, X - s * .5, Y - s * .5); x.restore();
    x.fillStyle = 'rgba(70,64,54,.82)'; x.textAlign = 'center'; x.font = `700 ${s * 2.1}px "Helvetica Neue",Arial,sans-serif`; x.fillText(FILMS[film].name.toUpperCase(), S / 2, S * .5 + 12.9 * s + (h > w ? 8.7 * s : 5 * s) - (h > w ? 1.2 * s : 0));
    x.font = `500 ${s * 1.7}px "Helvetica Neue",Arial,sans-serif`; const d = new Date(t).toLocaleDateString('en-US', { month: 'short', year: '2-digit' }).toUpperCase(); if (h <= w) { x.fillText(d, S * .16, S * .14); x.fillText(String(n), S * .87, S * .14); } return c;
  }
  const b = Math.round(m * (back === 'square' ? .055 : .032)), [c, x] = el(w + 2 * b, h + 2 * b); paper(x, c.width, c.height, '#f7f5f0', .05); x.drawImage(pic, b, b); return c;
}
export const blob = (c: HTMLCanvasElement, q = .92, type = 'image/jpeg') => new Promise<Blob>((ok, no) => c.toBlob(b => b ? ok(b) : no(new Error('no picture')), type, q));
/** an early digital camera squeezed its files hard: do the same, for the real marks */
export async function squeeze(c: HTMLCanvasElement, q = .62) { const i = await createImageBitmap(await blob(c, q)), [o, x] = el(c.width, c.height); x.drawImage(i, 0, 0); i.close(); return o; }
