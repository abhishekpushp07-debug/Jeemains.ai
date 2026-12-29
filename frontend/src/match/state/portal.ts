// Phase 95 (REQ-9501/9502/9504/9509/9510): the server switch for Match portals on Home.
// GET /api/match/v1/catalog -> features.portal = { JEE: bool, NEET: bool } (a missing field = false). The last good
// answer is cached on the phone, so a switch that was on still shows the calm "resting" state offline. Per subject the
// catalog's set_count decides portal vs "Coming soon". Dev only (__DEV__ + EXPO_PUBLIC_DEV_ROUTES=1): the stored
// `match.portal.dev` = true forces the switch on for testing (dead code in a production build).
// Deliberately light (no engine import): Home loads this module.
import { useEffect, useState } from "react";
import { Platform } from "react-native";

import { DEV_ROUTES } from "@/src/devRoutes";
import { storage } from "@/src/utils/storage";
import { bootPart } from "@/src/net/bootstrap";

export type PortalExam = "JEE" | "NEET";
export type PortalSubject = "physics" | "chemistry" | "maths" | "botany" | "zoology";
/** on = portals live; resting = the switch is on but the API is down (cached) or the catalog is empty; off = today's Home. */
export type Portal = { state: "on" | "off" | "resting"; reason?: "offline" | "empty"; sets: Partial<Record<PortalSubject, number>> };
type Snap = { portal: Partial<Record<PortalExam, boolean>>; sets: Record<string, Partial<Record<PortalSubject, number>>>; at: number };

const ROOT = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/match/v1`;
const KEY = "match.portal.v1";
const FRESH_MS = 5 * 60 * 1000;
const SUBJECT: Record<string, PortalSubject> = { physics: "physics", chemistry: "chemistry", mathematics: "maths", maths: "maths", botany: "botany", zoology: "zoology" };

let mem: { snap: Snap | null; live: boolean } | null = null; // this app session's last answer (live = fetched, not cached)
let inflight: Promise<{ snap: Snap | null; live: boolean }> | null = null;

async function fetchSnap(): Promise<{ snap: Snap | null; live: boolean }> {
  const ctrl = new AbortController(), timer = setTimeout(() => ctrl.abort(), 6000);
  try {
    const boot = await bootPart<object>("catalog"); // P133b: the first read comes from the one bootstrap call
    const r = boot ? null : await fetch(`${ROOT}/catalog`, { signal: ctrl.signal });
    if (r && !r.ok) throw new Error(String(r.status));
    const j = (boot ?? await r!.json()) as { features?: { portal?: Partial<Record<PortalExam, unknown>> }; exams?: { exam: string; subjects?: { subject: string; set_count?: number }[] }[] };
    const p = j.features?.portal ?? {};
    const snap: Snap = { portal: { JEE: p.JEE === true, NEET: p.NEET === true }, sets: {}, at: Date.now() };
    for (const e of j.exams ?? []) {
      const m: Partial<Record<PortalSubject, number>> = {};
      for (const s of e.subjects ?? []) { const id = SUBJECT[s.subject.toLowerCase()]; if (id) m[id] = (m[id] ?? 0) + (s.set_count ?? 0); }
      snap.sets[e.exam] = m;
    }
    void storage.setItem(KEY, JSON.stringify(snap));
    return { snap, live: true };
  } catch {
    const raw = await storage.getItem<string>(KEY, "");
    try { return { snap: raw ? (JSON.parse(raw) as Snap) : null, live: false }; } catch { return { snap: null, live: false }; }
  } finally { clearTimeout(timer); }
}

/** The catalog snapshot (memory -> network, cache on failure); refetched when older than 5 min. */
export function loadPortalSnap(force = false): Promise<{ snap: Snap | null; live: boolean }> {
  if (!force && mem && mem.live && mem.snap && Date.now() - mem.snap.at < FRESH_MS) return Promise.resolve(mem);
  inflight ??= fetchSnap().then((v) => { mem = v; inflight = null; return v; });
  return inflight;
}

function decide(v: { snap: Snap | null; live: boolean } | null, exam: PortalExam, dev: boolean): Portal {
  const sets = v?.snap?.sets[exam] ?? {};
  const on = dev || v?.snap?.portal[exam] === true;
  if (!on) return { state: "off", sets };
  if (!v?.live) return { state: "resting", reason: "offline", sets };
  if (!Object.values(sets).some((n) => (n ?? 0) > 0)) return { state: "resting", reason: "empty", sets };
  return { state: "on", sets };
}

let disk: Promise<Snap | null> | null = null; // the cached answer, read once per app session
const readDisk = () => (disk ??= storage.getItem<string>(KEY, "").then((r) => { try { return r ? (JSON.parse(r) as Snap) : null; } catch { return null; } }));

/** The portal state for an exam; "off" until known (so Home renders today's rings first and never waits on it). The
 *  cached answer applies at once (a returning student sees the portals without waiting on the network); the fresh
 *  answer then replaces it (switch turned off -> today's rings; API down -> resting). */
export function usePortal(exam: PortalExam): Portal & { ready: boolean } {
  const [p, setP] = useState<Portal & { ready: boolean }>(() => ({ ...decide(mem, exam, false), ready: !!mem }));
  useEffect(() => {
    let live = true, fresh = false;
    if (!mem) void readDisk().then((d) => { if (live && !fresh && d) setP({ ...decide({ snap: d, live: true }, exam, false), ready: true }); });
    void Promise.all([loadPortalSnap(), DEV_ROUTES ? storage.getItem<boolean | string>("match.portal.dev", false) : Promise.resolve(false)]) // dev-only override, folded away in production
      .then(([v, d]) => { fresh = true; if (live) setP({ ...decide(v, exam, d === true || d === "1" || d === "true"), ready: true }); });
    return () => { live = false; };
  }, [exam]);
  return p;
}

/** REQ-9509: after Home is idle, warm the packs of the last-played chapters (levels' `at`) + the ones picked in setup.
 *  Skipped on Save-Data / slow (2g) connections and low-memory devices where the browser says so; light: <= 6 packs,
 *  one at a time, each an ETag revalidation when already cached. */
export const SELECTED_KEY = "match.selected.v1";
export function schedulePrefetch(load: (chapter: string) => Promise<unknown>, recent: string[], first?: () => Promise<unknown>): () => void {
  if (Platform.OS === "web" && typeof navigator !== "undefined") {
    const n = navigator as Navigator & { connection?: { saveData?: boolean; effectiveType?: string; type?: string }; deviceMemory?: number };
    if (n.connection?.saveData || /2g/.test(n.connection?.effectiveType ?? "") || n.connection?.type === "cellular" || (n.deviceMemory ?? 8) < 2) return () => {};
  }
  let stop = false;
  const idle = (f: () => void) => { const r = (globalThis as { requestIdleCallback?: (cb: () => void, o?: { timeout: number }) => number }).requestIdleCallback; if (r) r(f, { timeout: 4000 }); else f(); };
  const t = setTimeout(() => idle(async () => {
    await first?.().catch(() => null); // the exam's syllabus (setup lists chapters from it), so setup opens offline
    const sel = await storage.getItem<string>(SELECTED_KEY, "");
    let picked: string[] = [];
    try { picked = sel ? (JSON.parse(sel) as string[]) : []; } catch { picked = []; }
    for (const c of [...new Set([...recent, ...picked])].slice(0, 6)) { if (stop) return; await load(c).catch(() => null); }
  }), 2500);
  return () => { stop = true; clearTimeout(t); };
}
