import * as THREE from 'three';
import { canvas, light, phone, picture, renderer, warm, chore } from './gpu';
import { PLACES, backdrop, behind, world } from './world';
import { CAMS, FILMS, MODES, isChip, type Cam } from './cameras';
import { develop, meter } from './film';
import { eyePass, eyeU, glassU, lcdU } from './finder';
import { aim, count, setDate, model, pose, type Model } from './hand';
import { between, ease, inHand, lens, place, raised, type Area, type Pose } from './pose';
import { again, flashLight, smallLight, take, trial, viewOf } from './shoot';
import { instant } from './instant';
import { album } from './album';
import { sound } from './sound';
import { sheet } from './draw';
import { shelf } from './shelf';
import { $, mem, say, sheetOf } from './ui';
import type { Photo } from './store';

/* ---------- what is going on ---------- */
let cam: Cam = CAMS.find(c => c.id === mem.get('cam', 'digital')) ?? CAMS[2], m: Model | null = null;
let level = mem.get('level', '') as '' | 'yes' | 'no', roll = 0, k = 0, goal = 0, flash = false, date = mem.get('date', 'on') === 'on';
let stops = 0, readFor = -1, busy = false, blink = 0, review = 0, mode: 'hand' | 'shelf' = 'hand', fresh = true;
const chosen: Record<string, string> = JSON.parse(mem.get('films', '{}')), used: Record<string, number> = JSON.parse(mem.get('used', '{}'));
const filmId = (c = cam) => c.films.includes(chosen[c.id]) ? chosen[c.id] : c.films[0];
const roll0 = { compact: 36, instant: 10, digital: 99, twin: 12, rangefinder: 36, oneuse: 27 } as Record<string, number>;
const taken = (c = cam) => used[c.id] ?? 0, shown = (c = cam) => c.id === 'oneuse' || c.id === 'instant' ? roll0[c.id] - taken(c) : taken(c) + 1;

/* ---------- the head, the hands ---------- */
const scene = new THREE.Scene(), head = new THREE.PerspectiveCamera(), rig = new THREE.Group(), sway = new THREE.Group(); scene.add(head, instant.mesh); head.add(rig); rig.add(sway); scene.environmentIntensity = 1.6;
const look = new THREE.Matrix4(), headLook = new THREE.Matrix4(), field = new THREE.Vector2(), eyeAt = new THREE.Vector3();
let placeEnv: THREE.Texture | null = null; world.onEnv = t => { placeEnv = t; if (mode === 'hand') scene.environment = t; };
let W = 0, H = 0, aspect = 1; const area: Area = { ax: .96, ay: .7, cx: 0, cy: 0 };
function fit() {
  const w = innerWidth, h = innerHeight, r = canvas.getBoundingClientRect(), H2 = Math.max(h, r.height), f = document.querySelector('footer')!.getBoundingClientRect(), t = document.querySelector('header')!.getBoundingClientRect();
  if (w !== W || H2 !== H) { W = w; H = H2; aspect = W / H; renderer.setSize(W, H, false); }
  const side = f.height > f.width, x0 = 6, x1 = side ? f.left - 4 : w - 6, y0 = t.bottom + 4, y1 = side ? h - 6 : f.top - 6;
  area.ax = (x1 - x0) / W; area.ay = (y1 - y0) / H; area.cx = (x0 + x1) / W - 1; area.cy = 1 - (y0 + y1) / H; fresh = true;
  shelf.free.cy = 1 - (side ? h : f.bottom + 10) / H;   // the canvas reaches under Safari's bars: the shelf stands in the middle of what you see
}
let dpr = Math.min(devicePixelRatio, phone ? 2.5 : 2); renderer.setPixelRatio(dpr);
new ResizeObserver(() => fit()).observe(canvas); addEventListener('resize', fit);
/** as much light on the camera as you need to see it, also with the sun in your face */
const handLight = (expo: number) => Math.min(8, Math.max(1, cam.lit * (behind(world.yaw) * expo) ** -.8));
const wantRoll = () => cam.turns && (level === '' ? innerWidth < innerHeight : level === 'no') ? Math.PI / 2 : 0;
const fieldOf = (c: Cam) => { const x = Math.tan(c.field * Math.PI / 360); return field.set(x, x * c.frame[1] / c.frame[0]); };

/* ---------- the picture in the finder ---------- */
let fs = light(8, 8), fo = picture(8, 8), fm = light(8, 8, true), fkey = ''; const ms = light(128, 96, true);
function targets(big: boolean) {
  const lcd = cam.finder === 'lcd', a = cam.frame[0] / cam.frame[1], px = lcd ? 640 : big ? Math.min(phone ? 1100 : 1500, Math.max(W, H) * dpr) : cam.finder === 'glass' ? 640 : 420;
  const w = Math.round(a >= 1 ? px : px * a), h = Math.round(w / a), key = `${w}x${h}${lcd}`; if (key === fkey) return; fkey = key;
  fs.dispose(); fo.dispose(); fm.dispose(); fs = light(w, h, lcd); fm = light(lcd ? w : 8, lcd ? h : 8, lcd); fo = picture(w, h); eyeU.pic.value = glassU.pic.value = lcdU.pic.value = fo.texture; fresh = true;
}
const osd = sheet(640, 480); lcdU.osd.value = osd.t; let osdKey = '';
function screenMarks() {
  const key = `${taken()}|${flash}|${busy}|${review > 0}`; if (key === osdKey) return; osdKey = key; const c = osd.c; osd.clear(); c.lineWidth = 3; c.font = '700 27px "Helvetica Neue",Arial,sans-serif'; c.textBaseline = 'middle';
  const text = (s: string, x: number, y: number, al: CanvasTextAlign = 'left') => { c.textAlign = al; c.strokeStyle = 'rgba(0,0,0,.75)'; c.lineWidth = 5; c.strokeText(s, x, y); c.fillStyle = '#fff'; c.fillText(s, x, y); };
  const n = String(100 + 0) + '-' + String(taken()).padStart(4, '0');
  if (review > 0) { text(n, 616, 34, 'right'); text(`${taken()}/${taken()}`, 616, 446, 'right'); } else {
    text(String(Math.max(0, 128 - taken() % 128)), 616, 34, 'right'); text('4M', 24, 34); if (flash) { c.fillStyle = '#fff'; c.strokeStyle = 'rgba(0,0,0,.7)'; c.beginPath(); c.moveTo(98, 18); c.lineTo(84, 38); c.lineTo(94, 38); c.lineTo(88, 52); c.lineTo(106, 30); c.lineTo(96, 30); c.closePath(); c.stroke(); c.fill(); }
    c.strokeStyle = busy ? '#52ff62' : 'rgba(255,255,255,.92)'; c.lineWidth = 4; for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) { c.beginPath(); c.moveTo(320 + sx * 92, 240 + sy * 44); c.lineTo(320 + sx * 92, 240 + sy * 66); c.lineTo(320 + sx * 68, 240 + sy * 66); c.stroke(); }
  }
  c.strokeStyle = 'rgba(0,0,0,.7)'; c.lineWidth = 7; c.strokeRect(26, 432, 44, 24); c.strokeStyle = '#fff'; c.lineWidth = 3; c.strokeRect(26, 432, 44, 24); c.fillStyle = '#fff'; c.fillRect(71, 438, 5, 12); c.fillRect(31, 437, 9, 14); c.fillRect(43, 437, 9, 14); osd.t.needsUpdate = true;
}
const selfie = () => world.isVideo && world.facing === 'user';
function finder(now: number) {
  const mirror = cam.finder === 'glass' ? true : selfie(), v = viewOf(cam, roll, true);
  world.stream(look, v); world.draw(fs, look, v, { mirror });
  if (cam.finder === 'lcd') { const f = flashLight(false, stops); develop(fs, fm, fo, { mm: cam.frame[0], lens: cam.lens, film: null, expo: f.expo, flash: 0, room: 10, leak: false, seed: now * 7.3, grain: 1.3, halo: 0, mono: false, mode: MODES.indexOf(filmId()), isVideo: world.isVideo, look, tanX: 1, tanY: 1, stamp: null }); }
  else { eyePass.u.t.value = fs.texture; eyePass.u.expo.value = 2 ** (-.8 * stops) * 1.05; eyePass.run(fo); }
}
/** a light reading of what is really in front of the camera, not of the place before */
const metered = () => readFor === world.source;
const measure = () => { const of = world.source; world.draw(ms, look, viewOf(cam, 0, true)); meter(ms, s => { if (of !== world.source) return; target = s; if (!metered()) { stops = s; readFor = of; } fresh = true; }); };
let target = 0;

/* ---------- a shot ---------- */
const press = $('shutter');
async function shoot() {
  for (let i = 0; !metered() && i < 60; i++) await new Promise(r => setTimeout(r, 50));   // pressed before the first light reading
  if (busy || !m || !metered() || mode !== 'hand' || album.isOpen) return;
  if (instant.out) instant.put(); busy = true; press.setAttribute('aria-disabled', 'true'); press.classList.add('down'); const c = cam, mm = m, id = filmId(), t0 = performance.now();
  sound.wake(); if (c.id !== 'instant') void sound.play(`${c.id}-shot`); push(mm, 1);
  try {
    const at = look.clone(), n = taken() + 1, usesFlash = flash && c.flash;
    if (usesFlash) { const w = $('white'); if (selfie()) { w.style.transition = 'none'; w.style.opacity = '1'; await wait(260); } else { w.style.transition = 'none'; w.style.opacity = '.55'; } setTimeout(() => { w.style.transition = 'opacity .3s'; w.style.opacity = '0'; }, selfie() ? 140 : 50); }
    if (c.finder !== 'lcd') blink = c.finder === 'glass' ? .09 : .11;
    if (c.id === 'instant') { instant.start(); void sound.play('instant-out'); if (goal) setTimeout(() => raise(0), 350); }
    const got = await take(c, id, { look: at, roll, stops, flash: usesFlash, date: date && c.date, n });
    used[c.id] = n >= roll0[c.id] ? 0 : n; mem.set('used', JSON.stringify(used)); count(mm, shown(c)); album.add(got.photo); press.classList.remove('down');
    if (c.id === 'instant') instant.show(got.pic); else if (c.finder === 'lcd') { reviewPic.image = turnBack(got.pic, roll); reviewPic.needsUpdate = true; review = 1.7; } else fly(got.card, got.photo);
    if (['twin', 'rangefinder', 'oneuse'].includes(c.id)) { await wait(260); void sound.play(`${c.id}-wind`); mm.wound = .0001; }
    if (n >= roll0[c.id] && c.id !== 'digital') { await wait(700); void sound.play('compact-rewind', .8); }
    await wait(Math.max(0, c.wait - (performance.now() - t0)));
  } catch (e) { say((e as Error).name === 'QuotaExceededError' ? 'No room left to keep photos. Delete some first.' : 'That photo did not work. Try again.'); if (c.id === 'instant') { instant.t = -1; instant.mesh.visible = false; } }
  busy = false; press.classList.remove('down'); press.removeAttribute('aria-disabled');
}
const wait = (ms: number) => new Promise(r => setTimeout(r, ms));
let pressing: { m: Model; t: number } | null = null; const push = (x: Model, _: number) => { pressing = { m: x, t: 0 }; };
const reviewPic = new THREE.CanvasTexture(document.createElement('canvas')); reviewPic.colorSpace = THREE.NoColorSpace; reviewPic.generateMipmaps = false; reviewPic.minFilter = THREE.LinearFilter;
function turnBack(p: HTMLCanvasElement, r: number) { const c = document.createElement('canvas'), up = Math.abs(Math.sin(r)) > .5; c.width = 640; c.height = 480; const x = c.getContext('2d')!; x.translate(320, 240); if (up) x.rotate(Math.PI / 2); x.drawImage(p, up ? -240 : -320, up ? -320 : -240, up ? 480 : 640, up ? 640 : 480); return c; }
/** the finished print drops in front of you, then goes to your photos */
function fly(card: HTMLCanvasElement, p: Photo) {
  const s = Math.min(innerWidth * .62 / card.width, innerHeight * .46 / card.height), c = document.createElement('canvas'); c.width = card.width * s * Math.min(2, dpr); c.height = card.height * s * Math.min(2, dpr); c.getContext('2d')!.drawImage(card, 0, 0, c.width, c.height);
  c.className = 'fresh'; c.style.width = `${card.width * s}px`; c.style.height = `${card.height * s}px`; if (p.back === 'slide') c.style.borderRadius = '5%'; document.body.append(c);
  const r = $('photos').querySelector('.pic')!.getBoundingClientRect(), x = r.left + r.width / 2 - innerWidth / 2, y = r.top + r.height / 2 - innerHeight / 2, z = r.width / (Math.max(card.width, card.height) * s), T = (dx: string, dy: string, k: number, a: number) => `translate(-50%,-50%) translate(${dx},${dy}) scale(${k}) rotate(${a}deg)`;
  c.animate([{ transform: T('0px', '70vh', 1.05, 9), easing: 'cubic-bezier(.16,.9,.3,1)' }, { transform: T('0px', '0px', 1, -2), offset: .26 }, { transform: T('0px', '0px', 1, -1.6), offset: .74, easing: 'cubic-bezier(.6,0,.8,.4)' }, { transform: T(`${x}px`, `${y}px`, z, 0), opacity: 1, offset: .985 }, { transform: T(`${x}px`, `${y}px`, z, 0), opacity: 0 }], { duration: 2300 }).finished.finally(() => c.remove());
}

/* ---------- the loop ---------- */
let last = 0, meterAt = 0, lazy = 0, vx = 0, vy = 0, sx = 0, sy = 0, idle = 0, lastLook = '', tilt = new THREE.Vector2(), slow = 0, seen = 0; const E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), hold = new THREE.Quaternion();
function frame(t: number) {
  requestAnimationFrame(frame); if (album.isOpen || document.hidden) { last = t; return; } if (mode === 'shelf') { const d = Math.min(.05, (t - last) / 1000); last = t; chore(); onShelf(d); return; }
  const raw = (t - last) / 1000; if (mode === 'hand' && goal === k && idle > 2.5 && instant.t < 0 && !busy && raw < .03) return;   // nothing but breathing: half the pictures
  const dt = Math.min(.05, raw); last = t; if (!m) return; chore(); pace(raw);
  // the look
  if (!dragging) { world.yaw += vx * dt; world.pitch += vy * dt; vx *= Math.exp(-dt * 5); vy *= Math.exp(-dt * 5); } world.pitch = Math.max(-1.35, Math.min(1.35, world.pitch));
  look.makeRotationFromEuler(E.set(world.pitch, -world.yaw, 0)); if (world.isVideo) look.identity();
  // pose
  if (k !== goal) { k = goal > k ? Math.min(goal, k + dt / .72) : Math.max(goal, k - dt / .62); fresh = true; }
  const wr = wantRoll(); if (Math.abs(roll - wr) > 1e-3) { roll += (wr - roll) * (1 - Math.exp(-dt * 11)); fresh = true; } else roll = wr;
  const shape = Math.round(roll / (Math.PI / 2)) * Math.PI / 2, h = inHand(m, roll, cam.tilt, aspect, area), p: Pose = k > 0 ? between(h, raised(m, cam.finder, Math.abs(roll - wr) < 1e-3 ? roll : shape, fieldOf(cam), aspect, area), k) : h; fieldOf(cam);
  const near = cam.finder === 'eye' ? 1 - Math.min(1, Math.max(0, (p.d - .018) / .05)) : 0; targets(k > .02);
  headLook.copy(look).multiply(new THREE.Matrix4().makeRotationX(-p.down)); head.quaternion.setFromRotationMatrix(headLook); lens(head, p.tanY, aspect, area); place(p, rig);
  // hands are never quite still
  const calm = 1 - .94 * ease(k), b = t / 1000; sx += (Math.max(-1, Math.min(1, vx * .5 + drift.x)) - sx) * (1 - Math.exp(-dt * 9)); sy += (Math.max(-1, Math.min(1, vy * .5 + drift.y)) - sy) * (1 - Math.exp(-dt * 9)); drift.multiplyScalar(Math.exp(-dt * 8));
  if (!dragging || !world.isVideo) tilt.multiplyScalar(Math.exp(-dt * 6));
  E.set((Math.sin(b * .83) * .006 + Math.sin(b * 1.9) * .003 - sy * .10) * calm + tilt.y * (1 - ease(k)), (Math.sin(b * .61 + 1) * .008 + Math.sin(b * 1.37) * .003 - sx * .16) * calm + tilt.x * (1 - ease(k)), (Math.sin(b * .47 + 2) * .004 + sx * .05) * calm); hold.setFromEuler(E);
  Q.copy(rig.quaternion); sway.quaternion.copy(Q).invert().multiply(hold).multiply(Q); const c = p.at; sway.position.copy(c).sub(m.root.position.copy(c).applyQuaternion(sway.quaternion)); m.root.position.set(0, 0, 0); sway.position.y += Math.sin(b * .9) * .0009 * calm * calm;
  // moving parts
  if (pressing) { pressing.t += dt; const q = pressing.t; pressing.m.press = q < .05 ? q / .05 : Math.max(0, 1 - (q - .16) / .1); if (q > .3) pressing = null; }
  if (m.wound > 0) { m.wound += dt / (WIND[m.cam.id] ?? .8); m.spin = m.cam.id === 'rangefinder' ? Math.sin(Math.min(1, m.wound) * Math.PI) : ease(Math.min(1, m.wound)); if (m.wound >= 1) { m.wound = 0; m.spin = 0; } } pose(m); scene.updateMatrixWorld(true);
  // light
  if (t - meterAt > 220) { meterAt = t; measure(); } const was = stops; stops += (target - stops) * (1 - Math.exp(-dt * 3.2)); if (Math.abs(stops - was) > .002) fresh = true;
  const expo = 2 ** (-.8 * stops); renderer.toneMappingExposure = expo; scene.environmentIntensity = handLight(expo) * (1 - .97 * near); eyeU.sky.value.set(.35, .37, .4); eyeU.wander.value = .018 + .012 * Math.sin(b * .7);
  blink = Math.max(0, blink - dt); eyeU.shut.value = glassU.shut.value = blink > 0 ? 1 : 0; eyeU.kind.value = cam.id === 'rangefinder' ? 2 : cam.id === 'instant' ? 1 : 0; { const f = cam.fm / .93; eyeU.fm.value = f / (1 + .035 * f * f); } const lamp = busy ? 0 : 1; eyeU.lamp.value.set(.12 * lamp, .95 * lamp, .22 * lamp).multiplyScalar(cam.date ? 1 : 0);
  if (m.led) { m.led.emissive.setRGB(.1, busy ? .1 : 1, .2); m.led.emissiveIntensity = .35 / expo * (1 - near); }
  aim(m, head.getWorldPosition(eyeAt), near, field);
  const key = `${world.yaw.toFixed(5)},${world.pitch.toFixed(5)}`, moved = key !== lastLook; lastLook = key; idle = moved || dragging || k !== goal ? 0 : idle + dt; const loading = !world.stream(look, viewOf(cam, roll, true)); if (loading) seen = 3; else if (seen) seen--;
  const again = fresh || moved || world.isVideo || loading || seen > 0; lazy++;
  if (review > 0) { review -= dt; lcdU.pic.value = reviewPic; if (review <= 0) { lcdU.pic.value = fo.texture; fresh = true; } }
  else if (again || (cam.finder === 'lcd' && lazy % 4 === 0)) finder(t / 1000);
  if (cam.finder === 'lcd') screenMarks();
  renderer.setRenderTarget(null); renderer.clear(); if (near < .98) backdrop(headLook, .84, aspect, .86 * (1 - near), selfie(), again || k !== goal); fresh = false;
  instant.shine.value = expo * .6; if (instant.step(dt, m.part('slot'), head, p.tanY, aspect, area)) { /* it moves by itself */ }
  renderer.clearDepth(); renderer.render(scene, head); spots(p, k);
}
const drift = new THREE.Vector2(), WIND: Record<string, number> = { oneuse: 1.7, twin: 1.7, rangefinder: .8 };
/** the shelf, and a camera on its way between there and your hands: 0 on the shelf, 1 in hand */
let way = 0, dir = 0; const sp = new THREE.Vector3(), sq = new THREE.Quaternion(), here: Area = { ax: 1, ay: 1, cx: 0, cy: 0 };
function onShelf(dt: number) {
  shelf.draw(dt, aspect); if (!dir || !m) return; way = Math.max(0, Math.min(1, way + dir * dt / 1.15)); shelf.shade(m.cam.id, Math.max(0, .999 - way * 3.2)); const e = ease(way), h = inHand(m, roll, cam.tilt, aspect, area), expo = 2 ** (-.8 * stops);
  look.makeRotationFromEuler(E.set(world.pitch, -world.yaw, 0)); if (world.isVideo) look.identity(); headLook.copy(look).multiply(new THREE.Matrix4().makeRotationX(-cam.tilt)); head.quaternion.setFromRotationMatrix(headLook);
  for (const n of ['ax', 'ay', 'cx', 'cy'] as const) here[n] = shelf.free[n] * (1 - e) + area[n] * e; lens(head, Math.exp(Math.log(shelf.tanY) * (1 - e) + Math.log(h.tanY) * e), aspect, here);
  place(h, rig); sway.position.set(0, 0, 0); sway.quaternion.identity(); m.root.position.set(0, 0, 0); m.root.quaternion.identity(); shelf.seen(m, sp, sq); const lift = Math.sin(Math.PI * Math.min(1, way * 1.25)) * .05;
  const z = -Math.exp(Math.log(-sp.z) * (1 - e) + Math.log(-rig.position.z) * e); rig.position.set(sp.x + (rig.position.x - sp.x) * e, sp.y + (rig.position.y - sp.y) * e + lift, z); rig.quaternion.copy(sq.slerp(rig.quaternion, ease(Math.max(0, Math.min(1, (way - .12) / .8)))));
  const a = ease(Math.max(0, Math.min(1, (way - .3) / .45))); if (a > 0) { world.stream(look, viewOf(cam, roll, true)); renderer.toneMappingExposure = expo; backdrop(headLook, .84, aspect, .86, selfie(), true, a); }
  const near = way < .5; scene.environment = near ? shelf.env : placeEnv; scene.environmentIntensity = (near ? 1 : handLight(expo)) * (.35 + .65 * Math.min(1, Math.abs(way - .5) / .22));
  if (cam.finder !== 'eye' || way > .5) { targets(false); finder(performance.now() / 1000); } renderer.toneMappingExposure = near ? 1 : expo; scene.updateMatrixWorld(true); aim(m, head.getWorldPosition(eyeAt), 0, fieldOf(cam)); pose(m); renderer.setRenderTarget(null); renderer.clearDepth(); renderer.render(scene, head);
  if (way === 1 && dir > 0) { dir = 0; mode = 'hand'; k = goal = 0; bars(false); fresh = true; } if (way === 0 && dir < 0) { dir = 0; sway.remove(m.root); shelf.show(m.cam.id, true); m = null; shelf.busy = false; $('shelfbar').hidden = false; }
}
function bars(on: boolean) { document.body.classList.toggle('onshelf', on); document.querySelector('header')!.classList.toggle('gone', on); document.querySelector('footer')!.classList.toggle('gone', on); if (!on) $('shelfbar').hidden = true; }
async function toShelf() {
  if (busy || !m || dir || mode === 'shelf') return; if (instant.t >= 0) { instant.t = -1; instant.mesh.visible = false; } load(true); try { await shelf.open(m); } catch { load(false); say('The shelf did not load. Check your connection.'); return; }
  load(false); goal = k = 0; for (const s of ['look', 'press']) { $(s).style.display = 'none'; spotKey[s] = '-'; } mode = 'shelf'; way = 1; dir = -1; shelf.busy = true; bars(true); void sound.play('handle', .7);
}
async function pick(c: Cam) { if (mode !== 'shelf' || dir) return; shelf.busy = true; load(true); try { const n = await model(c); await warm(n.root, head, scene); await hand(c); } catch { load(false); shelf.busy = false; say('That camera did not load. Check your connection.'); return; } load(false); shelf.show(c.id, false); way = 0; dir = 1; $('shelfbar').hidden = true; void sound.play('handle', .8); }
shelf.onPick = c => void pick(c); $('take').onclick = () => void pick(shelf.chosen());
/** too slow: fewer pixels, never less camera */
function pace(d: number) { if (d > .2) return; slow = slow * .96 + (d > .0245 ? 1 : 0) * .04; if (slow > .8 && dpr > 1.25) { dpr = Math.max(1.25, dpr - .25); renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); fkey = ''; slow = 0; } }
const P = new THREE.Vector3(), spotKey: Record<string, string> = {};
function spot(id: string, o: THREE.Object3D | null, hw: number, hh: number, on: boolean) {
  const e = $(id); if (!on || !o) { if (spotKey[id] !== '-') { e.style.display = 'none'; spotKey[id] = '-'; } return; }
  P.setFromMatrixPosition(o.matrixWorld); const z = P.clone().applyMatrix4(head.matrixWorldInverse).z; P.project(head); const px = H / 2 / (Math.tan(head.fov * Math.PI / 360) * -z), up = Math.abs(Math.sin(roll)) > .5, w = Math.max(46, (up ? hh : hw) * 2 * px + 12), h = Math.max(46, (up ? hw : hh) * 2 * px + 12), x = (P.x + 1) / 2 * W, y = (1 - P.y) / 2 * H;
  const s = `${Math.round(x - w / 2)},${Math.round(y - h / 2)},${Math.round(w)},${Math.round(h)}`; if (s === spotKey[id]) return; if (spotKey[id] === '-') e.style.display = ''; spotKey[id] = s; e.style.transform = `translate(${Math.round(x - w / 2)}px,${Math.round(y - h / 2)}px)`; e.style.width = `${Math.round(w)}px`; e.style.height = `${Math.round(h)}px`;
}
function spots(p: Pose, k: number) {
  if (!m) return; const on = mode === 'hand' && instant.t < 0; if (on && k > .5) { const e = $('look'); const s = `r${Math.round(area.ax * W)},${Math.round(area.ay * H)}`; if (spotKey.look !== s) { spotKey.look = s; e.style.display = ''; e.style.width = `${Math.round(area.ax * W)}px`; e.style.height = `${Math.round(area.ay * H)}px`; e.style.transform = `translate(${Math.round((area.cx + 1 - area.ax) / 2 * W)}px,${Math.round((1 - area.cy - area.ay) / 2 * H)}px)`; } }
  else spot('look', m.face, m.hw, m.hh, on); spot('press', m.part('shutter'), .006, .006, on && k < .1); void p;
}

/* ---------- hands on it ---------- */
let dragging = false, px = 0, py = 0, far = 0, when = 0; const down = (e: PointerEvent) => { if (!e.isPrimary || mode === 'shelf') return; dragging = true; px = e.clientX; py = e.clientY; far = 0; when = e.timeStamp; vx = vy = 0; (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId); };
const move = (e: PointerEvent) => {
  if (!dragging || !e.isPrimary) return; const dx = e.clientX - px, dy = e.clientY - py; px = e.clientX; py = e.clientY; far += Math.abs(dx) + Math.abs(dy); const dt = Math.max(.008, (e.timeStamp - when) / 1000); when = e.timeStamp;
  if (world.isVideo) { tilt.x = Math.max(-.6, Math.min(.6, tilt.x + dx * .006)); tilt.y = Math.max(-.6, Math.min(.6, tilt.y + dy * .006)); return; }
  const s = (k > .5 ? viewOf(cam, 0, true).fovX * (Math.abs(Math.sin(roll)) > .5 ? cam.frame[1] / cam.frame[0] : 1) / (area.ax * W) : .0022) * (cam.finder === 'glass' ? 1 : -1); const a = dx * s * 1.05, b = -dy * Math.abs(s) * -1.05;
  world.yaw += a; world.pitch += b; vx = vx * .6 + a / dt * .4; vy = vy * .6 + b / dt * .4; drift.set(Math.max(-1, Math.min(1, vx * .7)), Math.max(-1, Math.min(1, vy * .7)));
};
const up = (e: PointerEvent) => { if (!dragging || !e.isPrimary) return; dragging = false; if (e.timeStamp - when > 90) vx = vy = 0; };
let dragged = false; for (const el of [canvas, $('look'), $('press')]) { el.addEventListener('pointerdown', down); el.addEventListener('pointermove', move); el.addEventListener('pointerup', e => { dragged = far > 9; up(e); }); el.addEventListener('pointercancel', up); }
$('look').onclick = e => { if (dragged && e.detail) return; raise(goal ? 0 : 1); }; $('press').onclick = e => { if (dragged && e.detail) return; void shoot(); };
canvas.addEventListener('click', () => { if (dragged) return; if (instant.out) instant.put(); else if (goal) raise(0); });
function raise(g: 0 | 1) { if (goal === g) return; goal = g; mem.set('looked', 'yes'); $('look').classList.remove('hint'); $('look').setAttribute('aria-label', g ? 'Lower the camera' : 'Look through the finder'); void sound.play('handle', .5); if (g && instant.t >= 0) instant.put(); }
press.onclick = () => void shoot(); $('sound').onclick = () => { const on = sound.toggle(); mark(); void on; };
$('turn').onclick = () => { level = wantRoll() ? 'yes' : 'no'; mem.set('level', level); void sound.play('handle', .4); };
$('flash').onclick = () => { flash = !flash; mark(); sound.wake(); if (flash) void sound.play('flash-charge', .5); };
$('photos').onclick = () => { if (instant.t >= 0) instant.put(); album.show(); }; $('film').onclick = () => void filmSheet(null); $('where').onclick = () => $<HTMLDialogElement>('places').showModal(); $('cameras').onclick = () => void toShelf();
addEventListener('keydown', e => {
  if (e.metaKey || e.ctrlKey || e.altKey || document.querySelector('dialog[open]')) return; if (album.isOpen) { if (e.key === 'Escape') { if (album.current) album.shut(); else album.close(); } return; } if (mode === 'shelf') { if (e.key === 'Escape') $('take').click(); if (e.key === 'ArrowLeft') shelf.go(-1); if (e.key === 'ArrowRight') shelf.go(1); if (e.key === 'Enter' && document.activeElement === document.body) $('take').click(); return; }
  const a = document.activeElement; if (e.key === ' ' && (a === document.body || a === canvas || a === $('look'))) { e.preventDefault(); if (!e.repeat) void shoot(); } if (e.key === 'Escape') raise(0); if (e.key === 'ArrowUp' && e.shiftKey) raise(1); else if (e.key.startsWith('Arrow') && !world.isVideo) { const s = k > .5 ? .5 : .9; if (e.key === 'ArrowLeft') vx = -s; if (e.key === 'ArrowRight') vx = s; if (e.key === 'ArrowUp') vy = s * .7; if (e.key === 'ArrowDown') vy = -s * .7; }
});

/* ---------- films, places, cameras ---------- */
const films = sheetOf('films'), places = sheetOf('places');
async function filmSheet(p: Photo | null) {
  const c = p ? CAMS.find(x => x.id === p.cam)! : cam, ids = p ? Object.keys(FILMS).filter(f => isChip(f) === isChip(p.film)) : c.films, now = p ? p.film : filmId(); $('daterow').hidden = !!p || !c.date; $<HTMLInputElement>('date').checked = date;
  const items = ids.map(id => { const li = document.createElement('li'), b = document.createElement('button'), cv = document.createElement('canvas'), d = document.createElement('div'), s = document.createElement('strong'), n = document.createElement('small'); cv.width = 186; cv.height = 124; s.textContent = FILMS[id].name; n.textContent = FILMS[id].note; d.append(s, n); b.append(cv, d); if (id === now) b.setAttribute('aria-current', 'true'); li.append(b);
    b.onclick = async () => { films.close(); if (!p) { chosen[c.id] = id; mem.set('films', JSON.stringify(chosen)); mark(); fresh = true; if (!isChip(id)) void sound.play('film', .8); return; } if (id === p.film) return; $('one').style.opacity = '.6'; try { const q = await again(p, id); album.add(q); album.fill(); album.pick(q); } catch { say('Could not develop it again.'); } $('one').style.opacity = ''; }; return { id, li, cv }; });
  $('filmlist').replaceChildren(...items.map(i => i.li)); films.showModal(); films.scrollTop = 0;
  try { const s = await smallLight(c, p ? { photo: p } : { look: look.clone(), roll, stops, flash: flash && c.flash }); for (const i of items) if (films.open) await trial(c, i.id, s.light, s.k, i.cv); s.light.dispose(); } catch { /* the names are enough */ }
}
album.onFilm = p => void filmSheet(p); album.onClose = () => { fresh = true; };
$('date').onchange = e => { date = (e.target as HTMLInputElement).checked; mem.set('date', date ? 'on' : 'off'); if (m) setDate(m, date); };
function mark() {
  $('filmname').textContent = FILMS[filmId()].name; const f = $('flash'); f.setAttribute('aria-pressed', String(flash)); f.querySelector('b')!.textContent = flash ? 'Flash on' : 'Flash off';
  $('turn').hidden = !cam.turns; const s = $('sound'); s.setAttribute('aria-pressed', String(sound.on)); s.querySelector('use')!.setAttribute('href', sound.on ? '#i-sound' : '#i-mute');
  $('look').classList.toggle('hint', cam.finder === 'eye' && mem.get('looked', '') !== 'yes'); $('mine').hidden = world.isVideo; $('flip').hidden = !world.isVideo || eyes < 2; $('placename').textContent = world.isVideo ? 'My camera' : world.place.name; document.title = `Camera Shelf · ${cam.name}`;
  for (const b of $('placegrid').children) (b as HTMLElement).setAttribute('aria-current', String((b as HTMLElement).dataset.id === (world.isVideo ? 'mine' : world.place.id)));
}
let eyes = 1; const load = (on: boolean) => $('load').classList.toggle('on', on);
async function mine(f: 'user' | 'environment') {
  places.close(); if (!navigator.mediaDevices?.getUserMedia) { say('This browser gives no camera here.'); return; } load(true);
  try { await world.useCamera(f); eyes = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'videoinput').length; fresh = true; } catch (e) { const n = (e as Error).name; say(n === 'NotAllowedError' ? 'The camera is blocked for this page. Allow it in your browser settings.' : n === 'NotFoundError' ? 'No camera found on this device.' : 'The camera did not start. Another app may be using it.'); }
  load(false); mark();
}
async function go(id: string) { places.close(); load(true); try { await world.go(PLACES.find(p => p.id === id) ?? PLACES[0]); vx = vy = 0; fresh = true; mem.set('place', id); } catch { say('That place did not load. Check your connection.'); } load(false); mark(); }
$('mine').onclick = () => void mine(phone || matchMedia('(pointer: coarse)').matches ? 'environment' : 'user'); $('flip').onclick = () => void mine(world.facing === 'user' ? 'environment' : 'user');
$('placegrid').append(...[{ id: 'mine', name: 'My camera' }, ...PLACES].map(p => { const b = document.createElement('button'); b.dataset.id = p.id; b.textContent = p.name; if (p.id === 'mine') b.insertAdjacentHTML('afterbegin', '<svg><use href="#i-cam"/></svg>'); if (p.id !== 'mine') b.style.backgroundImage = `url(./places/${p.id}/thumb.webp)`; else b.className = 'own'; b.onclick = () => p.id === 'mine' ? void mine(world.facing) : void go(p.id); return b; }));
async function hand(c: Cam) { const n = await model(c); if (m && m !== n) sway.remove(m.root); n.root.removeFromParent(); cam = c; m = n; m.root.position.set(0, 0, 0); m.root.quaternion.identity(); m.root.scale.setScalar(1); sway.add(m.root); setDate(m, date); count(m, shown(c)); k = goal = 0; roll = wantRoll(); fkey = ''; osdKey = ''; review = 0; lcdU.pic.value = fo.texture; mem.set('cam', c.id); fresh = true; mark(); if (c.finder === 'lcd') lcdU.on.value = 1; }

/* ---------- start ---------- */
canvas.addEventListener('webglcontextlost', e => e.preventDefault()); canvas.addEventListener('webglcontextrestored', () => location.reload());
addEventListener('pageshow', e => { if (e.persisted && renderer.getContext().isContextLost()) location.reload(); });
for (const n of ['gesturestart', 'dblclick']) addEventListener(n, e => e.preventDefault(), { passive: false });
load(true); fit(); mark(); void album.load();
await Promise.all([go(mem.get('place', 'christmas')), hand(cam)]); fit(); load(false); requestAnimationFrame(frame);
for (const n of ['handle', cam.id === 'instant' ? 'instant-out' : `${cam.id}-shot`]) void sound.load(n);   // the first press must not wait for its sound
setTimeout(() => void shelf.prepare().catch(() => {}), 3500);
