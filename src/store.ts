/** Photos live in this browser only (IndexedDB). `light` is the kept negative. */
export type Photo = { id: number; cam: string; film: string; back: 'print' | 'slide' | 'instant' | 'file' | 'square'; t: number; n: number; w: number; h: number; card: Blob; light?: Blob; shot: Kept };
export type Kept = { expo: number; flash: number; room: number; leak: boolean; seed: number; isVideo: boolean; look: number[]; tanX: number; tanY: number; roll: number; date: string };
let db: Promise<IDBDatabase> | null = null;
const open = () => db ??= new Promise((ok, no) => { const r = indexedDB.open('camera-shelf', 1); r.onupgradeneeded = () => r.result.createObjectStore('photos', { keyPath: 'id' }); r.onsuccess = () => ok(r.result); r.onerror = () => { db = null; no(r.error); }; });
async function run<T>(mode: IDBTransactionMode, f: (s: IDBObjectStore) => IDBRequest<T>) {
  const d = await open(); return new Promise<T>((ok, no) => { const t = d.transaction('photos', mode), r = f(t.objectStore('photos')); t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => no(t.error ?? r.error); });
}
export const save = (p: Photo) => run('readwrite', s => s.put(p));
export const all = async () => ((await run('readonly', s => s.getAll())) as Photo[]).sort((a, b) => b.id - a.id);
export const remove = (id: number) => run('readwrite', s => s.delete(id));
