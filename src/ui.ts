export const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
let t = 0; export function say(s: string) { const e = $('say'); e.textContent = s; e.classList.add('on'); clearTimeout(t); t = window.setTimeout(() => e.classList.remove('on'), 3200); }
export const mem = { get: (k: string, d: string) => { try { return localStorage.getItem(k) ?? d; } catch { return d; } }, set: (k: string, v: string) => { try { localStorage.setItem(k, v); } catch { /* private window */ } } };
/** tap outside or Escape closes a sheet */
export function sheetOf(id: string) { const d = $<HTMLDialogElement>(id); d.addEventListener('click', e => { if (e.target === d) d.close(); }); return d; }
