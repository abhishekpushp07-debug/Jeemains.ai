// The questions a student has ticked on a High chance subject's list ("Sawaal khud chuno"): kept on the phone while the
// app is open, one list per account and subject. Nothing is kept on any server.
import { useSyncExternalStore } from "react";
import type { Subject } from "@/src/choice/api";

const ticked = new Map<string, string[]>();
let version = 0;
const listeners = new Set<() => void>();
const changed = () => { version += 1; listeners.forEach(fn => fn()); };
const subscribe = (fn: () => void) => { listeners.add(fn); return () => { listeners.delete(fn); }; };
const key = (uid: string, s: Subject) => `${uid}.${s}`;

/** Redraws the screen whenever a tick changes. */
export const useTicks = () => useSyncExternalStore(subscribe, () => version, () => version);
export const ticksOf = (uid: string, s: Subject) => ticked.get(key(uid, s)) || [];
/** Ticks or unticks a question; false = not ticked, the mock already has `most`. */
export function toggleTick(uid: string, s: Subject, id: string, most: number) {
  const now = ticksOf(uid, s);
  if (now.includes(id)) ticked.set(key(uid, s), now.filter(x => x !== id));
  else if (now.length >= most) return false;
  else ticked.set(key(uid, s), [...now, id]);
  changed();
  return true;
}
export function clearTicks(uid: string, s: Subject) {
  ticked.delete(key(uid, s));
  changed();
}
