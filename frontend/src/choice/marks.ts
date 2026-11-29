// What the student has marked on a ticked chapter for "Random sawaal": "Zyada ×2", or a count of its own (src/choice/
// plan.ts); never both. Kept on the phone for each account, beside the ticked chapters (store.ts, which opens and
// empties this): a chapter that is unticked loses its marks. Nothing is sent anywhere from here.
import { useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";

export type Marks = { more: readonly string[]; fixed: Readonly<Record<string, number>> };
let more: string[] = [];
let fixed: Record<string, number> = {}; // chapter id -> its own count (1 or more)
/** A chapter's own count as a whole number from 1 to 300; anything else is 0 (no count). */
const whole = (n: unknown) => (typeof n === "number" && Number.isInteger(n) && n >= 1 && n <= 300 ? n : 0);
let version = 0;
const listeners = new Set<() => void>();
const changed = () => { version += 1; listeners.forEach(fn => fn()); };
const subscribe = (fn: () => void) => { listeners.add(fn); return () => { listeners.delete(fn); }; };

let owner = ""; // the account these marks belong to
let loaded = false; // the phone's copy of that account's marks has been read
const gone = new Set<string>(); // chapters unticked while the copy was being read: their saved marks are not brought back
const key = (uid: string) => `choice.marks.${uid}`;
const keep = () => { if (owner && loaded) void storage.setItem(key(owner), JSON.stringify({ more, fixed })); };

/** Brings back the marks this account made on this phone before (called when the account's ticks are opened). */
export function openMarks(uid: string) {
  if (owner === uid) return;
  owner = uid; loaded = false; more = []; fixed = {}; gone.clear(); changed();
  void storage.getItem<string | null>(key(uid), null).then(raw => {
    if (owner !== uid) return;
    let saved: { more?: unknown; fixed?: unknown } | null = null;
    try { saved = raw ? JSON.parse(raw) : null; } catch {}
    const here = more.length + gone.size + Object.keys(fixed).length; // marked or unticked meanwhile: the phone's copy is written again
    const counts = saved?.fixed && typeof saved.fixed === "object" && !Array.isArray(saved.fixed) ? Object.entries(saved.fixed).filter(([id, n]) => whole(n) && !gone.has(id)).slice(0, 300) : [];
    fixed = { ...(Object.fromEntries(counts) as Record<string, number>), ...fixed }; // a count given meanwhile stands
    const old = Array.isArray(saved?.more) ? saved.more.filter((id): id is string => typeof id === "string" && !gone.has(id)) : [];
    more = [...new Set([...old, ...more])].filter(id => !fixed[id]).slice(0, 300);
    loaded = true; gone.clear();
    if (here) keep();
    changed();
  });
}

/** Redraws the screen whenever a mark changes. */
export const useMarks = () => useSyncExternalStore(subscribe, () => version, () => version);
export const marks = (): Marks => ({ more, fixed });
export function toggleMore(id: string) {
  more = more.includes(id) ? more.filter(c => c !== id) : [...more, id];
  keep(); changed();
}
/** Gives the chapter a count of its own (its "Zyada ×2" goes: a chapter has one or the other); 0 takes the count away. */
export function setFixed(id: string, n: number) {
  const next = { ...fixed };
  if (whole(n)) { next[id] = n; more = more.filter(c => c !== id); } else delete next[id];
  fixed = next;
  keep(); changed();
}
/** The chapter was unticked: its marks go with it. */
export function dropMarks(id: string) {
  if (!loaded) gone.add(id);
  if (!more.includes(id) && !fixed[id]) return;
  more = more.filter(c => c !== id);
  setFixed(id, 0); // writes the phone's copy and redraws
}
export function clearMarks() {
  if (!loaded) [...more, ...Object.keys(fixed)].forEach(id => gone.add(id));
  more = []; fixed = {};
  keep(); changed();
}
