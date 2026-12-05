// The chapters a student has ticked for a High chance chapter-wise mock, and his "Zyada ×2" marks: kept on the phone
// per account (they are there next time), brought up to date when the website's list changes (a new `revision`: a
// chapter that left the list is dropped). The questions he picks for "Sawaal khud chuno" live only while the app is open.
import { useEffect, useSyncExternalStore } from "react";
import { storage } from "@/src/utils/storage";
import { CwList, TOP, pickId } from "./api";

type Saved = { revision: number; on: string[]; more: string[] };
const EMPTY: Saved = { revision: -1, on: [], more: [] };
const saved = new Map<string, Saved>();
const reading = new Set<string>();
const picked = new Map<string, string[]>();
let version = 0;
const listeners = new Set<() => void>();
const changed = () => { version += 1; listeners.forEach(fn => fn()); };
const subscribe = (fn: () => void) => { listeners.add(fn); return () => { listeners.delete(fn); }; };
const KEY = (uid: string) => `hc.cw.ticks.${uid}`;
const valid = (v: any): v is Saved => !!v && typeof v.revision === "number" && Array.isArray(v.on) && Array.isArray(v.more);

function put(uid: string, s: Saved) {
  saved.set(uid, s);
  changed();
  void storage.setItem(KEY(uid), JSON.stringify(s));
}
const now = (uid: string) => saved.get(uid) || EMPTY;

/** Ticks a chapter or takes it away (its "Zyada ×2" goes with it). */
export function toggleChapter(uid: string, id: string) {
  const s = now(uid), on = s.on.includes(id) ? s.on.filter(x => x !== id) : [...s.on, id];
  put(uid, { ...s, on, more: s.more.filter(x => on.includes(x)) });
}
/** "Sab chuno" / "Sab hatao" for the chapters on the screen. */
export function setChapters(uid: string, ids: string[], on: boolean) {
  const s = now(uid), next = on ? [...s.on, ...ids.filter(x => !s.on.includes(x))] : s.on.filter(x => !ids.includes(x));
  put(uid, { ...s, on: next, more: s.more.filter(x => next.includes(x)) });
}
export function toggleMore(uid: string, id: string) {
  const s = now(uid);
  if (!s.on.includes(id)) return;
  put(uid, { ...s, more: s.more.includes(id) ? s.more.filter(x => x !== id) : [...s.more, id] });
}

/** The ticks of this student, read from the phone once; `ready` = read. */
export function useCwTicks(uid: string, list: CwList | null | undefined) {
  useSyncExternalStore(subscribe, () => version, () => version);
  useEffect(() => {
    if (!uid || saved.has(uid) || reading.has(uid)) return;
    reading.add(uid);
    void storage.getItem<string>(KEY(uid), "").then(raw => {
      reading.delete(uid);
      let v: unknown = null;
      try { v = raw ? JSON.parse(raw) : null; } catch { v = null; }
      if (!saved.has(uid)) { saved.set(uid, valid(v) ? v : EMPTY); changed(); }
    });
  }, [uid]);
  const s = saved.get(uid);
  useEffect(() => {
    if (!list || !s || s.revision === list.revision) return;
    const keys = new Set(list.subjects.flatMap(x => x.chapters.map(pickId)));
    put(uid, { revision: list.revision, on: s.on.filter(k => keys.has(k)), more: s.more.filter(k => keys.has(k)) });
  }, [uid, list, s]);
  return { ready: !!s, on: new Set(s?.on || []), more: new Set(s?.more || []) };
}

/** "Sawaal khud chuno": the picked questions (this app session only). False = 75 already. */
export const picksOf = (uid: string) => picked.get(uid) || [];
export function togglePick(uid: string, id: string) {
  const p = picksOf(uid);
  if (p.includes(id)) picked.set(uid, p.filter(x => x !== id));
  else if (p.length >= TOP) return false;
  else picked.set(uid, [...p, id]);
  changed();
  return true;
}
export function clearPicks(uid: string) {
  picked.delete(uid);
  changed();
}
