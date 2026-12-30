// Phase 34b: the Stories data on the phone. Which rings have content (tiny list), each ring's slides (kept on the phone
// per version, so a ring opens at once and works offline) and the slides this student has read: on the account (a
// guest's own until sign-up merges it once on the server), kept on the phone first and sent when the internet is there.
import { whenCalm } from "@/src/motion/busy";
import { Image } from "expo-image";
import { useEffect, useSyncExternalStore } from "react";

import { useWho } from "@/src/duel/api";
import { BUILT_IN_STORIES, type StoryItem, type StorySubject } from "@/src/home/homeConfig";
import type { IconName } from "@/src/icons/Icon";
import { rk } from "@/src/rank/api";
import type { Who } from "@/src/rank/api";
import { storage } from "@/src/utils/storage";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
export type Look = "light" | "navy";
export type Formula = { url: string; width: number; height: number };
export type Slide = { id: string; kind: "formula" | "fact" | "concept"; title: string; text: string; note?: string; chapter: string; chapter_id?: string; latex?: string;
  card_id?: string; card_chapter?: string; asked_in?: string; beyond_ncert?: boolean; svg?: Record<Look, Formula>;
  /** Phase 76: the Wit Card's figure when the server sends it (a key-fact face is drawn live) */
  figure?: { family?: string; spec?: unknown } | null };
export type Ring = { id: string; exam: string; subject: string; class: number; version: number; slides: Slide[] };
/** Phase 104: a ring as /api/stories/rings lists it; exam / subject / class are kept so the Formula screens group by
 *  exactly what the server returns (never ids built on the phone). */
type Row = { id: string; count: number; version: number; exam?: string; subject?: string; class?: number };
export type RingInfo = { id: string; exam: "JEE" | "NEET"; subject: StorySubject; cls: "11" | "12" };

const ROWS_KEY = "witcards.stories.rings.v1";
const DOC_KEY = "witcards.stories.ring.v1.";
const READ_KEY = "witcards.stories.read.v1.";

let rows: Record<string, Row> = {};
const docs = new Map<string, Ring>();
let read: Record<string, string[]> = {};
let pending: Record<string, string[]> = {};
let bucket = "";
let who: Who = { token: null, guestId: null };
const lastRow: Record<string, StoryItem[]> = {};

let tick = 0;
const listeners = new Set<() => void>();
const emit = () => { tick += 1; listeners.forEach((f) => f()); };
const subscribe = (f: () => void) => { listeners.add(f); return () => { listeners.delete(f); }; };
/** Re-renders on any Stories data change (rings, slides, read state). */
export const useStoriesTick = () => useSyncExternalStore(subscribe, () => tick, () => tick);

export const hasContent = (id: string) => (rows[id]?.count ?? 0) > 0;
/** Phase 102: the ring list has arrived (or the phone has a copy). Until then a ring is "not known yet", not "Soon". */
export const ringsKnown = () => Object.keys(rows).length > 0;
export const ringDoc = (id: string) => docs.get(id) ?? null;
const readSet = (id: string) => new Set(read[id] ?? []);
/** Every slide of the ring's current version has been read (unknown until its slides are on the phone). */
export function isDone(id: string) {
  const d = docs.get(id);
  if (!d || !d.slides.length) return false;
  const s = readSet(id);
  return d.slides.every((x) => s.has(x.id));
}
/** Where a ring opens: its first unread slide (the first one again once all are read). */
export function firstUnread(d: Ring) {
  const s = readSet(d.id);
  const i = d.slides.findIndex((x) => !s.has(x.id));
  return i < 0 ? 0 : i;
}

export const SUBJECT_ICON: Record<StorySubject, IconName> = { Physics: "atom", Chemistry: "flask", Maths: "pi", Botany: "leaf", Zoology: "paw" };

/** The chapter of slide i: its slides [start, end) and the first slide of the next chapter (null in the last one). */
export function chapterOf(slides: Slide[], i: number) {
  const key = (s?: Slide) => s?.chapter_id ?? s?.chapter;
  const c = key(slides[i]);
  if (!c) return { start: 0, end: slides.length, next: null };
  let a = i, b = i + 1;
  while (a > 0 && key(slides[a - 1]) === c) a -= 1;
  while (b < slides.length && key(slides[b]) === c) b += 1;
  return { start: a, end: b, next: b < slides.length ? b : null };
}

// ---------- rings with content ----------
let rowsLoading: Promise<void> | null = null;
let rowsFailed = false; // phase 104: the last fetch failed and the phone has no copy
/** Phase 104: the ring list could not be loaded (the Formula screens hide or show their error card). */
export const ringsFailed = () => rowsFailed && !ringsKnown();
const SUBJ: StorySubject[] = ["Physics", "Chemistry", "Maths", "Botany", "Zoology"];
/** Phase 104: the rings with content for an exam (optionally one subject), Class 11 then Class 12, subjects in row order. */
export function ringsOf(exam: "JEE" | "NEET", subject?: StorySubject): RingInfo[] {
  const out: RingInfo[] = [];
  for (const r of Object.values(rows)) {
    if (r.exam !== exam || !(r.count > 0) || !SUBJ.includes(r.subject as StorySubject) || (r.class !== 11 && r.class !== 12)) continue;
    if (subject && r.subject !== subject) continue;
    out.push({ id: r.id, exam, subject: r.subject as StorySubject, cls: String(r.class) as "11" | "12" });
  }
  return out.sort((a, b) => SUBJ.indexOf(a.subject) - SUBJ.indexOf(b.subject) || a.cls.localeCompare(b.cls));
}
/** Phase 104: (re)load the ring list; resolves once it is known or has failed. */
export function reloadRings() { return loadRows(); }
function loadRows() {
  rowsLoading ??= (async () => {
    try { const raw = await storage.getItem(ROWS_KEY, ""); if (raw && !Object.keys(rows).length) { rows = JSON.parse(String(raw)); emit(); } } catch { /* fresh */ }
    try {
      const res = await fetch(`${BASE}/api/stories/rings`);
      if (!res.ok) throw new Error(String(res.status));
      const list = ((await res.json()).rings ?? []) as Row[];
      rows = Object.fromEntries(list.map((r) => [r.id, { id: r.id, count: r.count, version: r.version, exam: r.exam, subject: r.subject, class: r.class }]));
      rowsFailed = false;
      void storage.setItem(ROWS_KEY, JSON.stringify(rows));
      emit();
    } catch { rowsFailed = true; emit(); /* offline: the phone's copy */ }
  })().finally(() => { rowsLoading = null; });
  return rowsLoading;
}

// ---------- one ring's slides ----------
const docLoading = new Map<string, Promise<Ring | null>>();
export function loadDoc(id: string): Promise<Ring | null> {
  const want = rows[id]?.version;
  const have = docs.get(id);
  if (have && (!want || have.version === want)) return Promise.resolve(have);
  const running = docLoading.get(id);
  if (running) return running;
  const p = (async () => {
    let saved: Ring | null = null;
    try { const raw = await storage.getItem(DOC_KEY + id, ""); if (raw) saved = JSON.parse(String(raw)); } catch { /* fresh */ }
    if (saved && (!want || saved.version === want)) { docs.set(id, saved); emit(); return saved; }
    try {
      const res = await fetch(`${BASE}/api/stories/ring/${id}`);
      if (!res.ok) throw new Error(String(res.status));
      const d = (await res.json()) as Ring;
      docs.set(id, d);
      void storage.setItem(DOC_KEY + id, JSON.stringify(d));
      emit();
      return d;
    } catch {
      if (saved) { docs.set(id, saved); emit(); } // offline: an older copy beats nothing
      return saved;
    }
  })().finally(() => docLoading.delete(id));
  docLoading.set(id, p);
  return p;
}

/** The formulas of a ring, fetched ahead into the image cache (the look in use only). Phase 102: `first` limits it to the
 *  ring's opening slides (Home warms only those; the viewer warms the whole ring when it opens). */
export function prefetchFormulas(d: Ring | null, look: Look, first?: number) {
  if (!d) return;
  const urls = d.slides.slice(0, first ?? d.slides.length).map((s) => s.svg?.[look]?.url).filter(Boolean).map((u) => `${BASE}${u}`);
  if (urls.length) void prefetchPool(urls);
}

/** P119: at most 6 formula fetches at a time (a 60-slide ring used to fire all 60 at once), and one retry 2 s later for a
 *  formula that failed (a 503 says "try again"). */
const POOL = 6;
async function prefetchPool(urls: string[]) {
  let next = 0;
  const one = async (u: string) => {
    if (await Image.prefetch(u).catch(() => false)) return;
    await new Promise((r) => setTimeout(r, 2000));
    await Image.prefetch(u).catch(() => false);
  };
  const lane = async () => { while (next < urls.length) await one(urls[next++]); };
  await Promise.all(Array.from({ length: Math.min(POOL, urls.length) }, lane));
}

// ---------- read slides ----------
const saveRead = () => { if (bucket) void storage.setItem(READ_KEY + bucket, JSON.stringify({ read, pending })); };
let flushTimer: ReturnType<typeof setTimeout> | null = null;
function flushSoon(ms = 1200) {
  if (flushTimer) clearTimeout(flushTimer);
  flushTimer = setTimeout(() => { flushTimer = null; void flush(); }, ms);
}
async function flush() {
  if (!who.token && !who.guestId) return;
  for (const [ring, ids] of Object.entries(pending)) {
    if (!ids.length) continue;
    try {
      const out = await rk<{ read: Record<string, string[]> }>("/stories/seen/me", who, { method: "POST", body: { ring, ids } });
      const sent = new Set(ids);
      pending = { ...pending, [ring]: (pending[ring] ?? []).filter((x) => !sent.has(x)) };
      merge(out.read);
    } catch { flushSoon(30_000); return; /* kept on the phone; Phase 37c: tried again every 30 s, so a reconnect sends it */ }
  }
  saveRead();
}
function merge(server: Record<string, string[]>) {
  let changed = false;
  for (const [ring, ids] of Object.entries(server ?? {})) {
    const s = new Set(read[ring] ?? []);
    const add = ids.filter((x) => !s.has(x));
    if (add.length) { read = { ...read, [ring]: [...(read[ring] ?? []), ...add] }; changed = true; }
  }
  if (changed) { saveRead(); emit(); }
}

// ---------- Phase 138: chapters inside a ring, and where the student last was ----------
export type StoryChapter = { key: string; name: string; ring: string; start: number; count: number; read: number; at: string };
/** A ring's chapters in slide order: their slide range, how many are read, and the slide a chapter opens at (its first
 *  unread one; the chapter's first again once all are read). From the phone's copy only. */
export function ringChapters(d: Ring | null): StoryChapter[] {
  if (!d) return [];
  const s = readSet(d.id), out: StoryChapter[] = [];
  d.slides.forEach((x, i) => {
    const key = x.chapter_id ?? x.chapter;
    let c = out[out.length - 1];
    if (!c || c.key !== key) { c = { key, name: x.chapter, ring: d.id, start: i, count: 0, read: 0, at: x.id }; out.push(c); }
    c.count += 1;
    if (s.has(x.id)) c.read += 1;
  });
  for (const c of out) {
    const mine = d.slides.slice(c.start, c.start + c.count), was = pos[c.key];
    c.at = was && mine.some((x) => x.id === was) ? was : mine.find((x) => !s.has(x.id))?.id ?? mine[0].id; // where the student left it, else its first unread
  }
  return out;
}
const LAST_KEY = "witcards.stories.last.v1", POS_KEY = "witcards.stories.pos.v1";
let last: { ring: string; id: string } | null = null;
let pos: Record<string, string> = {}; // chapter -> the slide last in front in it
void storage.getItem(LAST_KEY, "").then((v) => { if (typeof v === "string" && v && !last) { try { last = JSON.parse(v); emit(); } catch { /* fresh */ } } }).catch(() => undefined);
void storage.getItem(POS_KEY, "").then((v) => { if (typeof v === "string" && v) { try { pos = { ...JSON.parse(v), ...pos }; emit(); } catch { /* fresh */ } } }).catch(() => undefined);
/** The slide the student last had in front (Wit Cards' "Continue" row). */
export const lastPlace = () => last;
export function setLastPlace(ring: string, id: string) {
  if (last?.ring === ring && last.id === id) return;
  last = { ring, id };
  void storage.setItem(LAST_KEY, JSON.stringify(last));
  const sl = docs.get(ring)?.slides.find((x) => x.id === id);
  if (sl) { pos = { ...pos, [sl.chapter_id ?? sl.chapter]: id }; void storage.setItem(POS_KEY, JSON.stringify(pos)); }
}

/** A slide was on screen: it counts as read, at once on the phone; the server hears of it a moment later. */
export function markRead(ring: string, id: string) {
  setLastPlace(ring, id);
  if ((read[ring] ?? []).includes(id)) return;
  read = { ...read, [ring]: [...(read[ring] ?? []), id] };
  pending = { ...pending, [ring]: [...(pending[ring] ?? []), id] };
  saveRead();
  emit();
  flushSoon();
}

async function syncWho(next: Who) {
  who = next;
  const b = next.token ? "account" : "guest";
  if (bucket !== b) {
    bucket = b;
    read = {};
    pending = {};
    try {
      const raw = await storage.getItem(READ_KEY + b, "");
      if (raw) { const v = JSON.parse(String(raw)); read = v.read ?? {}; pending = v.pending ?? {}; }
    } catch { /* fresh */ }
    emit();
  }
  try { merge((await rk<{ read: Record<string, string[]> }>("/stories/seen/me", next)).read); } catch { /* offline */ }
  void flush();
}

/** Phase 105 part 2: a ring about to open (press-in, or idle for the visible rings): its viewer's route code, its slides
 *  and the formulas of its first slides, so the viewer's first frame has everything. Each part runs once. */
let viewerCode: Promise<unknown> | null = null;
function warmViewerCode() { viewerCode ??= import("@/app/stories/[id]").catch(() => { viewerCode = null; }); }
export function warmStory(id: string, look: Look) {
  warmViewerCode();
  if (hasContent(id) || !ringsKnown()) void loadDoc(id).then((d) => prefetchFormulas(d, look, 3)).catch(() => undefined);
}

/** Home's Stories row: remembers the row's order (the viewer turns through it), loads which rings have content, the
 * slides of this exam's rings (so a ring opens at once) and their formulas, and keeps the read state in step. */
export function useStoriesHome(items: StoryItem[], look: Look) {
  const w = useWho();
  const exam = items[0]?.id.split("-")[0] ?? "";
  if (exam) lastRow[exam] = items; // eslint-disable-line react-hooks/immutability -- the viewer reads the row Home last showed
  useEffect(() => { if (w.token || w.guestId) void syncWho(w); }, [w.token, w.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  const ids = items.map((s) => s.id).join(",");
  useEffect(() => {
    let live = true;
    // Phase 102: measured on a cold Home (6× CPU, Fast 4G), warming every formula of every ring here was ~240 image
    // requests racing the Home art. Now: the ring list and slides (small JSON) at 600 ms, as before; the formulas of each
    // ring's first 3 slides only (~25 small requests, early, so nothing runs during a scroll). A ring still opens at once; the viewer warms the
    // rest of its own ring when it opens (StoryPage).
    const stop = whenCalm(() => { // Phase 106 part 3: and never mid-scroll
      warmViewerCode(); // Phase 105 part 2: the viewer's code, on idle
      void loadRows().then(async () => {
        for (const id of ids.split(",")) {
          if (!live) return;
          if (hasContent(id)) prefetchFormulas(await loadDoc(id), look, 3);
          await new Promise((r) => setTimeout(r, 30)); // Phase 106 part 2: one ring per task, never one long task
        }
      });
    }, 2000); // Phase 106 part 2: after the start (was 600 ms, inside the cold start's settle)
    return () => { live = false; stop(); };
  }, [ids, look]);
}

/** The viewer's stories: the Home row of this ring's exam, rings with content only, in Home's order. Phase 104: a ring
 *  opened from the Formula screens that the Home row doesn't list turns through the server's rings of that exam. */
export function viewerRow(id: string): StoryItem[] {
  const exam = id.split("-")[0];
  const row = lastRow[exam] ?? BUILT_IN_STORIES[exam.toUpperCase() as "JEE" | "NEET"] ?? [];
  if (!row.some((s) => s.id === id) && rows[id]?.exam) {
    return ringsOf(rows[id].exam as "JEE" | "NEET").map((r) => ({ id: r.id, subject: r.subject, cls: r.cls, state: "live" as const }));
  }
  return row.filter((s) => hasContent(s.id) || s.id === id);
}

/** Phase 104: the Formula row / screen: the ring list, the read state (once per app session) and these rings' slides
 *  (small JSON, so seen state is known), all after the screen's first paint. `on` = false waits. */
/** Phase 138 (iteration_136): the viewer opened straight (a reload, a deep link): the read state and the ring list, as Home
 *  and the Formula screen load them, so chapters show their progress and new reads are saved and sent. */
export function useStoriesRead() {
  const w = useWho();
  useEffect(() => { if ((w.token || w.guestId) && (bucket !== (w.token ? "account" : "guest") || who.token !== w.token)) void syncWho(w); }, [w.token, w.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { if (!ringsKnown() || rowsFailed) void loadRows(); }, []);
}

export function useFormulaRings(ids: string, on: boolean, look: Look = "light") {
  const w = useWho();
  useEffect(() => { if (on && (w.token || w.guestId) && (bucket !== (w.token ? "account" : "guest") || who.token !== w.token)) void syncWho(w); }, [on, w.token, w.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    if (!on) return;
    let live = true;
    const fresh = ringsKnown() && !rowsFailed && Object.values(rows).some((r) => r.exam); // a pre-104 phone copy has no exam / subject
    void (fresh ? Promise.resolve() : loadRows()).then(async () => {
      warmViewerCode();
      for (const id of ids.split(",").filter(Boolean)) { if (!live) return; if (hasContent(id)) prefetchFormulas(await loadDoc(id), look, 1); }
    });
    return () => { live = false; };
  }, [ids, on, look]);
}
