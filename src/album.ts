import { CAMS, FILMS, isChip } from './cameras';
import { all, remove, type Photo } from './store';
import { $, say } from './ui';
/** The photos on a table. */
let list: Photo[] = [], open: Photo | null = null; const urls = new Map<string, string>();
const url = (p: Photo) => { const k = `${p.id}/${p.film}`; let u = urls.get(k); if (!u) { u = URL.createObjectURL(p.card); urls.set(k, u); } return u; };
const label = (p: Photo) => [...new Set([CAMS.find(c => c.id === p.cam)!.name, FILMS[p.film].name])].join(', ');
export const album = {
  onFilm: (_: Photo) => {}, onClose: () => {},
  async load() { try { list = await all(); } catch { list = []; } this.badge(); return list; },
  add(p: Photo) { list = [p, ...list.filter(q => q.id !== p.id)]; this.badge(); },
  badge() { const s = $('photos').querySelector<HTMLElement>('.pic')!; s.classList.toggle('has', !!list.length); s.style.backgroundImage = list.length ? `url(${url(list[0])})` : ''; },
  show() { $('album').hidden = false; this.fill(); $('album').scrollTop = 0; $('albumback').focus({ preventScroll: true }); },
  close() { this.shut(); $('album').hidden = true; this.onClose(); },
  get isOpen() { return !$('album').hidden; }, get current() { return open; },
  fill() {
    $('empty').hidden = !!list.length; const base = innerWidth < 600 ? .37 * innerWidth : 190;
    $('table').replaceChildren(...list.map(p => {
      const b = document.createElement('button'), i = document.createElement('img'), mm = p.back === 'instant' ? 86 : p.back === 'slide' ? 62 : p.back === 'square' ? 80 : 90;
      const long = base * mm / 74, w = p.w >= p.h ? long : long * p.w / p.h; i.src = url(p); i.alt = label(p); i.loading = 'lazy'; i.width = p.w; i.height = p.h; b.style.setProperty('--w', `${Math.round(w)}px`); i.style.height = `${Math.round(w * p.h / p.w)}px`;
      b.style.setProperty('--t', p.back === 'slide' ? `${(p.id % 5 - 2) * .5}deg` : `${(p.id % 11 - 5) * .62}deg`); b.className = p.back; b.setAttribute('aria-label', `Open ${label(p)}`); b.append(i); b.onclick = () => this.pick(p); return b;
    }));
  },
  pick(p: Photo) { open = p; const o = $('one'); o.hidden = false; o.querySelector('figure')!.className = p.back; const i = $<HTMLImageElement>('big'); i.src = url(p); i.alt = label(p); $('onename').textContent = label(p); $('refilm').hidden = !p.light; $('refilm').lastChild!.textContent = isChip(p.film) ? 'Change mode' : 'Change film'; this.ask(false); },
  shut() { open = null; $('one').hidden = true; },
  ask(on: boolean) { const b = $('bin'); b.classList.toggle('sure', on); b.querySelector('span')!.textContent = on ? 'Delete for good' : 'Delete'; },
  async save() {
    const p = open; if (!p) return; const f = new File([p.card], `${CAMS.find(c => c.id === p.cam)!.name} ${new Date(p.t - new Date(p.t).getTimezoneOffset() * 6e4).toISOString().slice(0, 16).replace(/[T:]/g, '-')}.jpg`.replace(/ /g, '-').toLowerCase(), { type: 'image/jpeg' });
    if (matchMedia('(pointer: coarse)').matches && navigator.canShare?.({ files: [f] })) { try { await navigator.share({ files: [f] }); } catch (e) { if ((e as Error).name !== 'AbortError') say('Could not open the share sheet.'); } return; }
    const a = document.createElement('a'); a.href = url(p); a.download = f.name; a.click();
  },
};
$('albumback').onclick = () => album.close(); $('oneback').onclick = () => album.shut(); $('save').onclick = () => void album.save(); $('refilm').onclick = () => open && album.onFilm(open);
$('bin').onclick = async () => {
  if (!open) return; if (!$('bin').classList.contains('sure')) { album.ask(true); return; }
  try { await remove(open.id); } catch { say('Could not delete it.'); return; } for (const [k, u] of urls) if (k.startsWith(`${open.id}/`)) { URL.revokeObjectURL(u); urls.delete(k); }
  list = list.filter(q => q.id !== open!.id); album.shut(); album.fill(); album.badge();
};
