// Phase 94: a second durable copy of the answer queue in IndexedDB, keyed like the localStorage copy (tejas-draft-<user>-<attempt>).
// localStorage stays the first copy: it is written synchronously, so it survives a tab closed the same instant, and Saved drafts reads it.
// When localStorage cannot be written or read, the player reads this copy.
const DB = 'nl-answer-queue', STORE = 'drafts';
let opening;
function open() {
  if (typeof indexedDB === 'undefined') return Promise.reject(new Error('no indexedDB'));
  if (!opening) {
    opening = new Promise((resolve, reject) => {
      const r = indexedDB.open(DB, 1);
      r.onupgradeneeded = () => r.result.createObjectStore(STORE);
      r.onsuccess = () => resolve(r.result);
      r.onerror = () => reject(r.error);
    });
    opening.catch(() => { opening = null; });
  }
  return opening;
}
function run(mode, act) {
  return open().then(db => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, mode);
    const req = act(tx.objectStore(STORE));
    tx.oncomplete = () => resolve(req.result);
    tx.onerror = () => reject(tx.error);
  }));
}
export const queuePut = (key, value) => run('readwrite', s => s.put(value, key)).catch(() => {});
export const queueGet = key => run('readonly', s => s.get(key)).catch(() => undefined);

// Off the tap's frame: the copy is written once the main thread is idle (the synchronous localStorage copy already holds the change).
const later = new Map();
let armed = false;
export function queuePutSoon(key, value) {
  later.set(key, value);
  if (armed) return;
  armed = true;
  const go = () => { armed = false; for (const [k, v] of later) queuePut(k, v); later.clear(); };
  if (typeof window !== 'undefined' && window.requestIdleCallback) window.requestIdleCallback(go, { timeout: 1000 });
  else setTimeout(go, 300);
}
export const queueDel = key => { later.delete(key); return run('readwrite', s => s.delete(key)).catch(() => {}); };
