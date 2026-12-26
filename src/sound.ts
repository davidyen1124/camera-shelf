import { mem } from './ui';
/** Recorded camera sounds (CC0, see audio/SOURCES.md). Made ready early, starts with the first press. */
let ctx: AudioContext, out: GainNode; const bufs = new Map<string, Promise<AudioBuffer | null>>();
/** after a tab switch an iPhone may hand back a dead engine that says it runs: until its clock is seen to move, it is not trusted */
let proven = true, backAt = 0, clock = 0, rebuilt = 0;
/** iPhone: silent mode mutes a page unless it says it plays like a music player. With the sound off, other apps keep playing. */
function session() { const s = (navigator as Navigator & { audioSession?: { type: string } }).audioSession; try { if (s) s.type = sound.on ? 'playback' : 'ambient'; } catch { /* older Safari */ } }
function make() { session(); ctx = new AudioContext(); out = ctx.createGain(); out.gain.value = sound.on ? 1 : 0; out.connect(ctx.destination); }
export const sound = {
  on: mem.get('sound', 'on') !== 'off',
  /** inside a press */
  wake() {
    if (!ctx) make();
    if (!proven && performance.now() - backAt > 150) { if (ctx.state === 'running' && ctx.currentTime > clock + .02) proven = true; else if (rebuilt < 2) { rebuilt++; void ctx.close().catch(() => {}); make(); clock = 0; backAt = performance.now(); } }
    if (ctx.state !== 'running') void ctx.resume();
  },
  toggle() { this.on = !this.on; mem.set('sound', this.on ? 'on' : 'off'); session(); this.wake(); out.gain.value = this.on ? 1 : 0; return this.on; },
  load(n: string) { if (!ctx) make(); let b = bufs.get(n); if (!b) { b = fetch(`./audio/${n}.mp3`).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(a => ctx.decodeAudioData(a)).catch(() => { bufs.delete(n); return null; }); bufs.set(n, b); } return b; },
  async play(n: string, vol = 1, delay = 0) { const b = await this.load(n); if (!b) return; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; g.gain.value = vol; s.connect(g).connect(out); s.start(ctx.currentTime + delay); },
};
for (const t of ['pointerup', 'touchend', 'keydown', 'mousedown']) addEventListener(t, () => sound.wake(), { capture: true, passive: true });
document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) { proven = false; rebuilt = 0; void ctx.suspend().catch(() => {}); } else { backAt = performance.now(); clock = ctx.currentTime; void ctx.resume().catch(() => {}); } });
