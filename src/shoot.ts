import * as THREE from 'three';
import { CAMS, FILMS, MODES, isChip, type Cam } from './cameras';
import { develop, film, keepLight, makeLight, makePicture, openLight, readPicture, type Film, type Shot } from './film';
import { world, type View } from './world';
import { phone } from './gpu';
import { blob, finish, squeeze, upright } from './print';
import { stamp, today } from './draw';
import { save, type Kept, type Photo } from './store';
import { fov } from './pose';

export const viewOf = (c: Cam, roll: number, finder: boolean): View => ({ fovX: fov(c.frame[0], c.focal), fovY: fov(c.frame[1], c.focal), roll, finder, fm: c.fm });
export const isMono = (f: string) => !!FILMS[f]?.mono;
const turned = (roll: number) => Math.abs(Math.sin(roll)) > .5;

/** the light of a flash next to the light that is there */
export function flashLight(on: boolean, stops: number) {
  const expo = 2 ** (-.8 * stops); if (!on) return { expo, flash: 0, room: 10 };
  const ev = world.isVideo ? 8 : world.place.ev, room = world.isVideo ? 2 : world.place.room, r = Math.min(5, Math.max(.05, 2 ** (9 - ev))), D = Math.min(room, 2.5) * .9;
  const e = expo / (1 + r * .55 * Math.min(1, 4 / room));   // outdoors it keeps the night, indoors the flash takes over
  return { expo: e, flash: r * D * D / expo, room };
}
function shotOf(c: Cam, f: Film | null, id: string, k: Kept, stampTex: THREE.Texture | null): Shot {
  return { mm: c.frame[0], lens: c.lens, film: f, expo: k.expo * (f && !FILMS[id].slide && !id.startsWith('instant') && id !== 'peel100' ? 1.3 : 1), flash: k.flash, room: k.room, leak: k.leak, seed: k.seed, grain: c.grain, halo: c.halo * (FILMS[id]?.halo ?? 1), mono: isMono(id), mode: MODES.indexOf(id), isVideo: k.isVideo,
    look: new THREE.Matrix4().fromArray(k.look), tanX: k.tanX, tanY: k.tanY, stamp: stampTex ? { tex: stampTex, box: [.70, .055, .27, .27 * 96 / 512 * c.out[0] / c.out[1]] } : null };
}
async function darkroom(c: Cam, id: string, light: THREE.WebGLRenderTarget, k: Kept) {
  const f = isChip(id) ? null : await film(id), st = k.date ? stamp(k.date) : null, [w, h] = [light.width, light.height], mid = makeLight(w, h, true), out = makePicture(w, h);
  develop(light, mid, out, shotOf(c, f, id, k, st)); const pic = await readPicture(out); mid.dispose(); out.dispose(); st?.dispose();
  return f ? pic : squeeze(pic);
}
export type Taken = { photo: Photo; card: HTMLCanvasElement; pic: HTMLCanvasElement };
/** press → light on the film → finished photo */
export async function take(c: Cam, id: string, o: { look: THREE.Matrix4; roll: number; stops: number; flash: boolean; date: boolean; n: number }): Promise<Taken> {
  const v = viewOf(c, o.roll, false), [w, h] = c.out, light = makeLight(w, h, true), look = o.look.clone();
  if (!world.isVideo) { const end = performance.now() + 1600; while (!world.stream(look, v) && performance.now() < end) await new Promise(r => setTimeout(r, 40)); }
  world.draw(light, look, v, { ss: !phone });
  const L = flashLight(o.flash, o.stops), k: Kept = { ...L, leak: Math.random() < c.lens.leak, seed: Math.random() * 1000, isVideo: world.isVideo, look: look.clone().multiply(new THREE.Matrix4().makeRotationZ(o.roll)).toArray(), tanX: Math.tan(v.fovX / 2), tanY: Math.tan(v.fovY / 2), roll: o.roll, date: o.date ? today() : '' };
  const raw = await darkroom(c, id, light, k), neg = await blob(await keepLight(light), .93); light.dispose();
  const t = Date.now(), pic = upright(raw, o.roll), back = FILMS[id].slide ? 'slide' : c.back === 'slide' ? 'print' : c.back, card = finish(pic, back, id, t, o.n);
  const photo: Photo = { id: t, cam: c.id, film: id, back, t, n: o.n, w: card.width, h: card.height, card: await blob(card, back === 'file' ? .9 : .93), light: neg, shot: k };
  await save(photo); return { photo, card, pic };
}
/** the same light on another film */
export async function again(p: Photo, id: string): Promise<Photo> {
  const c = CAMS.find(x => x.id === p.cam)!, i = await createImageBitmap(p.light!), light = makeLight(i.width, i.height, true); i.close(); await openLight(p.light!, light);
  const pic = upright(await darkroom(c, id, light, p.shot), p.shot.roll); light.dispose();
  const back = FILMS[id].slide ? 'slide' : c.back === 'slide' ? 'print' : c.back, card = finish(pic, back, id, p.t, p.n);
  const q: Photo = { ...p, film: id, back, w: card.width, h: card.height, card: await blob(card, .93) }; await save(q); return q;
}
/** a small try-out for the film list */
export async function trial(c: Cam, id: string, light: THREE.WebGLRenderTarget, k: Kept, to: HTMLCanvasElement) {
  const f = isChip(id) ? null : await film(id), mid = makeLight(light.width, light.height, true), out = makePicture(light.width, light.height);
  develop(light, mid, out, { ...shotOf(c, f, id, k, null), grain: c.grain * .35 }); const p = upright(await readPicture(out), k.roll); mid.dispose(); out.dispose();
  const x = to.getContext('2d')!, s = Math.max(to.width / p.width, to.height / p.height); x.drawImage(p, (to.width - p.width * s) / 2, (to.height - p.height * s) / 2, p.width * s, p.height * s);
}
export async function smallLight(c: Cam, src: { photo: Photo } | { look: THREE.Matrix4; roll: number; stops: number; flash: boolean }) {
  const w = 288, h = Math.round(w * c.out[1] / c.out[0]), light = makeLight(w, h, true);
  if ('photo' in src) { await openLight(src.photo.light!, light); return { light, k: src.photo.shot }; }
  const v = viewOf(c, src.roll, false); world.draw(light, src.look, v, { ss: true });
  const k: Kept = { ...flashLight(src.flash, src.stops), leak: false, seed: 1, isVideo: world.isVideo, look: src.look.clone().multiply(new THREE.Matrix4().makeRotationZ(src.roll)).toArray(), tanX: Math.tan(v.fovX / 2), tanY: Math.tan(v.fovY / 2), roll: src.roll, date: '' };
  return { light, k };
}
export { turned };
