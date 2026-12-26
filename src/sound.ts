import { mem } from './ui';
/** Recorded camera sounds (CC0, see audio/SOURCES.md). Starts with the first press. */
let ctx: AudioContext | null = null, out: GainNode; const bufs = new Map<string, Promise<AudioBuffer | null>>();
export const sound = {
  on: mem.get('sound', 'on') !== 'off',
  wake() { if (!ctx) { ctx = new AudioContext(); out = ctx.createGain(); out.gain.value = this.on ? 1 : 0; out.connect(ctx.destination); } if (ctx.state !== 'running') void ctx.resume(); },
  toggle() { this.on = !this.on; mem.set('sound', this.on ? 'on' : 'off'); this.wake(); out.gain.value = this.on ? 1 : 0; return this.on; },
  load(n: string) { this.wake(); let b = bufs.get(n); if (!b) { b = fetch(`./audio/${n}.mp3`).then(r => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then(a => ctx!.decodeAudioData(a)).catch(() => { bufs.delete(n); return null; }); bufs.set(n, b); } return b; },
  async play(n: string, vol = 1, delay = 0) { const b = await this.load(n); if (!b || !ctx) return; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; g.gain.value = vol; s.connect(g).connect(out); s.start(ctx.currentTime + delay); },
};
document.addEventListener('visibilitychange', () => { if (!ctx) return; if (document.hidden) void ctx.suspend(); else void ctx.resume(); });
