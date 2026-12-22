// Phase 95 part 2 (REQ-9511): one calibration event per finished round, online or offline practice.
// POST /api/match/v1/events -> 202 (idempotent per session_id; 60/h per player -> 429 + Retry-After).
// Fire-and-forget: the caller never awaits it. A network failure / 5xx keeps the event in a stored queue (newest 50),
// flushed when the device is back (web "online", app back to the foreground, the next event, Match setup opening).
// 429 = dropped silently (the rate limit wins); another 4xx (the strict body refused) = dropped (retrying can't help).
import { AppState, Platform } from "react-native";

import { storage } from "@/src/utils/storage";
import { call, V1, who2h, type Who } from "./api";

export type RoundEnd = {
  kind: "round_end"; session_id?: string; rules_version: "2.0.0"; chapter_ids: string[]; level: number; cleared: boolean; stars: number;
  time_used_ms: number; traps_hit: number; sets_completed: string[]; sets_unfinished: string[]; offline: boolean;
};
type Queued = { who: Who; ev: RoundEnd; at: number };
export const EVENTS_KEY = "match.events.v1";
const CAP = 50;
const SID = /^mr_[0-9a-f]{32}$/;
const int = (n: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, Math.round(Number.isFinite(n) ? n : lo)));

/** The strict body (only the contract's fields, each clamped to its range). */
export function roundEnd(x: { sid: string | null; chapters: string[]; level: number; cleared: boolean; stars: number; timeUsedMs: number; traps: number; completed: string[]; unfinished: string[] }): RoundEnd {
  return {
    kind: "round_end", ...(x.sid && SID.test(x.sid) ? { session_id: x.sid } : {}), rules_version: "2.0.0", chapter_ids: x.chapters.slice(0, 5),
    level: int(x.level, 1, 100), cleared: x.cleared, stars: int(x.stars, 0, 3), time_used_ms: int(x.timeUsedMs, 0, 900000), traps_hit: int(x.traps, 0, 100),
    sets_completed: x.completed.slice(0, 40), sets_unfinished: x.unfinished.slice(0, 40), offline: !x.sid,
  };
}

let chain: Promise<unknown> = Promise.resolve(); // every queue read/write in order (no lost appends)
const serial = <T,>(f: () => Promise<T>): Promise<T> => { const p = chain.then(f, f); chain = p.catch(() => null); return p; };
const readQ = async (): Promise<Queued[]> => { const r = await storage.getItem<string>(EVENTS_KEY, ""); try { return r ? (JSON.parse(r) as Queued[]) : []; } catch { return []; } };
const writeQ = (q: Queued[]) => (q.length ? storage.setItem(EVENTS_KEY, JSON.stringify(q.slice(-CAP))) : storage.removeItem(EVENTS_KEY));

/** "sent" (202, or refused for good: 429 / 4xx) vs "later" (offline, timeout, 5xx). */
async function post1(q: Queued): Promise<"sent" | "limited" | "later"> {
  try {
    const r = await call(`${V1}/events`, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", ...who2h(q.who) }, body: JSON.stringify(q.ev) }, 8000);
    if (r.status === 429) return "limited";
    return r.status >= 500 ? "later" : "sent";
  } catch { return "later"; }
}

/** Send the queued events, oldest first; stops at the first one that must wait (or at a 429, which drops that one). */
export function flushEvents(): Promise<void> {
  hook();
  return serial(async () => {
    let q = await readQ();
    while (q.length) {
      const res = await post1(q[0]);
      if (res === "later") break;
      q = q.slice(1);
      if (res === "limited") break;
    }
    await writeQ(q);
  });
}

/** REQ-9511: fire-and-forget (never awaited by the UI). */
export function sendRoundEnd(who: Who, ev: RoundEnd): void {
  hook();
  void serial(async () => {
    const q = await readQ();
    if (q.length) { await writeQ([...q, { who, ev, at: Date.now() }]); return; } // keep the order: flushed below
    if ((await post1({ who, ev, at: Date.now() })) === "later") await writeQ([{ who, ev, at: Date.now() }]);
  }).then(() => flushEvents()).catch(() => null);
}

let hooked = false;
function hook() {
  if (hooked) return;
  hooked = true;
  if (Platform.OS === "web" && typeof window !== "undefined") window.addEventListener("online", () => { void flushEvents(); });
  AppState.addEventListener("change", (s) => { if (s === "active") void flushEvents(); });
}
