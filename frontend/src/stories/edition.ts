import { useSyncExternalStore } from "react";
import { AppState } from "react-native";
import { storage } from "@/src/utils/storage";

// Stories 2.0, pocket 1 (plan/plan.md §1): one 12-hour edition for every student, starting at 00:00 and 12:00 India
// time. Our server says which edition it is and what time it is, in the same answer that brings the row
// (GET /api/app/stories). The phone keeps the difference from its own clock, so a phone with a wrong clock, or one that
// is offline, still shows the right edition. Once the server's time is known the edition never goes back. While the
// row is on screen a timer turns the edition over at 12 o'clock, so the rings light up again in place.
export const EDITION_MS = 12 * 3600_000;
const IST_MS = 5.5 * 3600_000, KEY = "stories.clock.v1", TICK_MAX = 60_000;

let offset = 0; // the server's time minus this phone's time, ms
let trusted = false; // the offset came from our server (now or on an earlier day)
let learned = false; // the server answered since the app started: a stored offset is older, so it is not used
let floor = 0; // the newest edition shown with the server's time: never shown older again
const listeners = new Set<() => void>();
const known = new Set<() => void>(); // told once the server's time is known (src/stories/seen.ts)
const tellKnown = () => known.forEach(f => f());
const editionAt = (ms: number) => Math.floor((ms + IST_MS) / EDITION_MS);
const compute = () => Math.max(floor, editionAt(Date.now() + offset));
let edition = compute();
let timer: ReturnType<typeof setTimeout> | null = null;

const save = () => { storage.setItem(KEY, JSON.stringify({ offset, floor })); };

function tick() {
  const e = compute();
  if (e !== edition) {
    edition = e;
    if (trusted && e > floor) { floor = e; save(); }
    listeners.forEach(f => f());
  }
  schedule();
}

/** The next check: a little after the next 12 o'clock, and at least once a minute while the row is on screen. */
function schedule() {
  if (timer) clearTimeout(timer);
  timer = null;
  if (!listeners.size) return;
  const now = Date.now() + offset;
  const next = (editionAt(now) + 1) * EDITION_MS - IST_MS;
  timer = setTimeout(tick, Math.min(Math.max(250, next - now + 250), TICK_MAX));
}

storage.getItem<string>(KEY, "").then(raw => {
  try {
    const v = raw ? JSON.parse(raw) : null;
    if (!v || !Number.isFinite(v.offset) || !Number.isFinite(v.floor)) return;
    floor = Math.max(floor, v.floor);
    if (!learned) { offset = v.offset; trusted = true; }
    tick();
    tellKnown();
  } catch { /* an unreadable copy is simply forgotten */ }
});

// Back from the background (or a tab that was hidden): check at once.
AppState.addEventListener("change", s => { if (s === "active" && listeners.size) tick(); });

/** Our server's answer: its time (ms) and edition, and when this phone sent the request and got the answer. */
export function learnClock(serverNow: unknown, serverEdition: unknown, sentAt: number, gotAt: number) {
  if (typeof serverNow !== "number" || !Number.isFinite(serverNow)) return;
  offset = serverNow - (sentAt + gotAt) / 2;
  trusted = learned = true;
  if (typeof serverEdition === "number" && Number.isFinite(serverEdition)) floor = Math.max(floor, serverEdition);
  floor = Math.max(floor, editionAt(serverNow));
  save();
  tick();
  tellKnown();
}

/** Whether this phone's clock has been corrected by our server (now, or a kept correction from an earlier day). */
export const clockKnown = () => trusted;
/** Called each time the server's time becomes known. */
export const onClockKnown = (f: () => void) => { known.add(f); };

/** The edition right now, for a story viewer that keeps it for its whole life. */
export const editionNow = () => compute();
/** Our server's time now (this phone's clock corrected), for the coming-soon stories' day count. */
export const serverNow = () => Date.now() + offset;

const subscribe = (f: () => void) => {
  listeners.add(f);
  if (listeners.size === 1) tick();
  return () => { listeners.delete(f); if (!listeners.size) schedule(); };
};
const read = () => edition;
export const useEdition = () => useSyncExternalStore(subscribe, read, read);
