// Headless checks: the poses fit every screen, the finder fills it, every film and camera has its files and names.
import * as THREE from 'three';
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import { register } from 'node:module';
register('data:text/javascript,' + encodeURIComponent(`export async function resolve(s,c,n){ if(s.startsWith('./')&&!/\\.[a-z]+$/.test(s)) s+='.ts'; return n(s,c); }`));
const { inHand, raised, between, place, lens, ease } = await import('../src/pose.ts'), { CAMS, FILMS, MODES } = await import('../src/cameras.ts');
let bad = 0, n = 0; const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m); } };
const SCREENS = { phone: [402, 712, 50, 594], phoneL: [874, 340, 50, 334], duo: [382, 580, 50, 462], duoIn: [669, 866, 50, 748], laptop: [1512, 826, 50, 708], wide: [1920, 1080, 50, 962] };
for (const [s, [W, H, y0, y1]] of Object.entries(SCREENS)) for (const c of CAMS) for (const roll of c.turns ? [0, Math.PI / 2] : [0]) {
  const area = { ax: (W - 12) / W, ay: (y1 - y0) / H, cx: 0, cy: 1 - (y0 + y1) / H }, [w, h, d] = c.size, x = Math.tan(c.field * Math.PI / 360), field = new THREE.Vector2(x, x * c.frame[1] / c.frame[0]);
  const b = { box: new THREE.Box3(new THREE.Vector3(-w / 2, -h / 2, -d / 2), new THREE.Vector3(w / 2, h / 2, d / 2)), glass: c.finder === 'glass' ? new THREE.Vector3(0, h * .3, 0) : new THREE.Vector3(-w * .1, h * .3, d / 2), hw: c.finder === 'eye' ? .007 : c.finder === 'lcd' ? .0203 : .028, hh: c.finder === 'eye' ? .005 : c.finder === 'lcd' ? .01525 : .028, eye: .017 };
  const a = W / H, hand = inHand(b, roll, c.tilt, a, area), eye = raised(b, c.finder, roll, field, a, area), cam = new THREE.PerspectiveCamera(), o = new THREE.Object3D();
  const see = (p, q) => { lens(cam, p.tanY, a, area); place(p, o); o.updateMatrixWorld(true); const v = q.clone().applyMatrix4(o.matrixWorld).applyMatrix4(cam.projectionMatrix); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; };
  let X = [], Y = []; for (let i = 0; i < 8; i++) { const [px, py] = see(hand, new THREE.Vector3(i & 1 ? w / 2 : -w / 2, i & 2 ? h / 2 : -h / 2, i & 4 ? d / 2 : -d / 2)); X.push(px); Y.push(py); }
  const name = `${s} ${c.id} ${roll ? 'upright' : 'level'}`; ok(Math.min(...X) > 4 && Math.max(...X) < W - 4 && Math.min(...Y) > y0 - 3 && Math.max(...Y) < y1 + 3, `${name}: in hand inside the free part (${[Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)].map(Math.round)})`);
  ok(Math.max((Math.max(...X) - Math.min(...X)) / (W - 12), (Math.max(...Y) - Math.min(...Y)) / (y1 - y0)) > .95, `${name}: in hand fills it`);
  // at the eye: the picture's edge
  if (c.finder === 'eye') { lens(cam, eye.tanY, a, area); const hx = (roll ? field.y : field.x) / (eye.tanY * a) * W / 2, hy = (roll ? field.x : field.y) / eye.tanY * H / 2; ok(hx * 2 <= W - 11 && hy * 2 <= y1 - y0 + 1 && (hx * 2 > (W - 12) * .95 || hy * 2 > (y1 - y0) * .95), `${name}: finder fills the free part (${Math.round(hx * 2)} × ${Math.round(hy * 2)})`); }
  else { const G = c.finder === 'glass' ? [[-1, -1], [1, 1]].map(([i, j]) => new THREE.Vector3(i * b.hw, b.glass.y, j * b.hh)) : [[-1, -1], [1, 1]].map(([i, j]) => new THREE.Vector3(b.glass.x + i * b.hw, b.glass.y + j * b.hh, b.glass.z)); const [p, q] = G.map(g => see(eye, g)), gw = Math.abs(p[0] - q[0]), gh = Math.abs(p[1] - q[1]); ok(gw <= W - 11 && gh <= y1 - y0 + 1 && (gw > (W - 12) * .95 || gh > (y1 - y0) * .95), `${name}: screen fills the free part (${Math.round(gw)} × ${Math.round(gh)})`); }
  let last = 9; for (let k = 0; k <= 1.0001; k += .05) { const p = between(hand, eye, Math.min(1, k)); ok(p.d <= last + 1e-9 && p.tanY > 0 && Number.isFinite(p.q.w), `${name}: moves in steadily at ${k.toFixed(2)}`); last = p.d; }
}
// the real models: the whole picture shows in the eyepiece, also in a round one
const made = JSON.parse(readFileSync('public/m/cameras.json', 'utf8'));
for (const c of CAMS.filter(c => c.finder === 'eye' && made[c.id])) { const g = made[c.id].nodes.eyeglass, hw = g.size[0] / 2, hh = g.size[1] / 2, x = Math.tan(c.field * Math.PI / 360), f = new THREE.Vector2(x, x * c.frame[1] / c.frame[0]), b = { box: new THREE.Box3(), glass: new THREE.Vector3(), hw, hh, eye: made[c.id].nodes.eye.pos[2] - g.pos[2], round: Math.abs(hw / hh - 1) < .04 }, d = raised(b, 'eye', 0, f, 1, { ax: 1, ay: 1, cx: 0, cy: 0 }).d; ok(d > .005 && (b.round ? f.length() * d < hw : f.x * d < hw && f.y * d < hh), `${c.id}: the whole picture shows in the eyepiece (eye at ${(d * 1000).toFixed(1)} mm)`); }
ok(ease(0) === 0 && ease(1) === 1, 'ease ends');
const info = JSON.parse(readFileSync('public/film/films.json', 'utf8'));
for (const c of CAMS) { for (const f of c.films) { ok(FILMS[f], `${c.id}: ${f} has a name`); if (!MODES.includes(f)) { ok(info[f] && existsSync(`public/film/${f}.bin`), `${f}: map file`); } } ok(c.out[0] / c.out[1] - c.frame[0] / c.frame[1] < .01, `${c.id}: photo has the frame's shape`); }
for (const f of Object.keys(FILMS).filter(f => !MODES.includes(f))) { const b = gunzipSync(readFileSync(`public/film/${f}.bin`)); ok(b.length === 33 ** 3 * 3 * 2 * 2, `${f}: two maps of 33³`); ok(info[f].grain.length >= 1 && info[f].grain.every(g => g.length === 16 && g.every(v => v >= 0 && v < 5)), `${f}: grain curve`); }
const places = readFileSync('src/world.ts', 'utf8').match(/id: '(\w+)', name/g).map(m => m.split("'")[1]);
for (const p of places) { ok(['base', 'env', 'thumb'].every(x => existsSync(`public/places/${p}/${x}.webp`)) && readdirSync(`public/places/${p}/t`).length === 128, `${p}: base, env, thumb and 128 tiles`); }
const used = [...readFileSync('src/main.ts', 'utf8').matchAll(/play\('([\w-]+)'/g)].map(m => m[1]).concat(CAMS.filter(c => c.id !== 'instant').map(c => `${c.id}-shot`), ['twin-wind', 'rangefinder-wind', 'oneuse-wind']); for (const u of new Set(used)) ok(existsSync(`public/audio/${u}.mp3`), `sound ${u}`);
const words = [...CAMS.map(c => c.name), ...Object.values(FILMS).flatMap(f => [f.name, f.note]), readFileSync('index.html', 'utf8').replace(/<svg[\s\S]*?<\/svg>/g, '')].join(' ');
for (const w of ['Kodak', 'Fuji', 'Polaroid', 'Instax', 'Leica', 'Canon', 'Nikon', 'Olympus', 'Rollei', 'Ilford', 'Portra', 'Velvia', 'Kodachrome', 'Ektachrome']) ok(!new RegExp(`\\b${w}\\b`, 'i').test(words), `no real brand on the page: ${w}`);
console.log(`${n - bad} of ${n} checks passed`); process.exit(bad ? 1 : 0);
