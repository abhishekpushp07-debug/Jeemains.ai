// Phase 32: the Colleges data on the phone. The index is fetched once, kept on the phone with its ETag (works offline
// after the first load) and refreshed quietly; a college page is fetched on open and kept for the run. The one primary
// Dream college lives on the account (a guest's on this phone, merged once on sign-up by the server).
import { COLLEGE_PHOTOS } from "./parts"; // Phase 108: names-only builds ask for the index without photo fields (v=2)
import { useEffect, useState } from "react";

import { useWho } from "@/src/duel/api";
import { rk } from "@/src/rank/api";
import { storage } from "@/src/utils/storage";
import { rank as rankRows } from "./search";
import { inviteMoment } from "@/src/account/invite/Invite";

export const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
export const img = (path?: string | null) => (path ? `${BASE}${path}` : undefined);

export type Credit = { title: string; author: string; license: string; license_url: string | null; source_page: string | null };
export type Picture = { kind: "real" | "representative" | "drawing"; generated?: boolean; thumb: string; full: string; mid?: string; preview?: string; fill?: boolean; colour: string; width: number; height: number; caption: string; credit: Credit | null };
export type IndexRow = { id: string; name: string; short: string; city: string; state: string; type: string; exams: string[]; nirf: number | string | null; has_content: boolean; hero_thumb?: string; preview?: string; aliases?: string[]; city_alt?: string[]; nirf_year?: number;
  /** Phase 42c: position in the 200-list (data/colleges/lists), for the Top rail */
  list_pos?: number };
export type Section = { status: "published" | "coming soon"; from?: string; data?: any; picture?: Picture | null; updated?: string };
export type Stream = "engineering" | "medical";
/** Phase 39b: one of the 12 stories (college.v2, or a live v1 section read as a story by the server). */
export type Story = { key: string; title: string; status: "published" | "coming soon" | "skipped"; from: "owner" | "v1" | null; data: any; pictures: Picture[];
  needs_pictures?: boolean; cutoffs_from?: "rank_data"; updated?: string;
  /** Phase 42a: a cover stub (quick facts + ring photo only) until its section is fetched; tab count of a v3 section */
  lazy?: boolean; tabs?: number; version?: number; rank_rows?: any[];
  /** Phase 42a: this stub's section could not be fetched (offline): its tab shows the glass error with Retry */
  failed?: boolean;
  /** Phase 42c (REQ-1030): the Updates section brings its stream's shared exam feed, as checked college.v3 links tabs */
  shared?: { title: string; tabs: any[]; sources: string[]; checked_on: string | null } };
export type College = IndexRow & { hero: Picture | null; sections: Record<string, Section>; sources: string[]; last_updated: string | null; rank_ids: Record<string, string>;
  stream?: Stream; stories?: Story[]; eng?: EngHero };
/** Phase 56 (REQ-1224): an engineering v2 pilot's hero: type chip + 3 sourced stat chips (server template words). */
export type EngHero = { type_chip: string; chips: { key: string; label: string; source?: string | null; link?: { exam: string; college: string; branch: string; category: string } }[]; micro: Record<string, string> };
/** Phase 56 (REQ-1228): Rank -> Cut off with that college, branch and category preselected (the p39b hand-over + branch). */
export const cutLink = (x: { exam: string; college: string; branch: string; category: string }) =>
  `/rank?tool=cutoff&exam=${x.exam}&college=${encodeURIComponent(x.college)}&branch=${encodeURIComponent(x.branch)}&category=${encodeURIComponent(x.category)}&at=${Date.now()}` as const;
/** The stories a cover shows: published ones only (held, absent and "no hostel" are hidden). */
export const shownStories = (c: College) => (c.stories ?? []).filter((s) => s.status === "published");
/** The old reader's sections → the story that now holds them. */
export const STORY_OF: Record<string, string> = { about: "about", special: "about", rankings: "rankings", admission: "admission", cutoffs: "admission",
  fees: "fees", scholarships: "fees", courses: "courses", placements: "placements", campus_life: "campus_life" };
export const streamOf = (exam: string) => (exam === "NEET" ? "medical" : "engineering") as Stream;

export const SECTIONS = ["about", "rankings", "admission", "fees", "cutoffs", "courses", "placements", "campus_life", "scholarships", "special"] as const;
export const SECTION_TITLE: Record<string, string> = { about: "About", rankings: "Rankings", admission: "Admission process", fees: "Fees", cutoffs: "Cut offs & seats",
  courses: "Courses & branches", placements: "Placements", campus_life: "Campus life", scholarships: "Scholarships", special: "Special mentions" };
export const EXAM_LABEL: Record<string, string> = { jee: "JEE Main", adv: "JEE Adv", wb: "WBJEE", comedk: "COMEDK", bitsat: "BITSAT" };
export const NA = "Not available";

// Phase 39b: one index per stream (engineering keeps its old key, so the phone's copy stays valid).
const KEYS: Record<Stream, string> = { engineering: "witcards.colleges.index.v1", medical: "witcards.colleges.index.medical.v1" };
const indexes: Record<Stream, IndexRow[] | null> = { engineering: null, medical: null };
const loadings: Record<Stream, Promise<IndexRow[]> | null> = { engineering: null, medical: null };

async function loadIndex(stream: Stream): Promise<IndexRow[]> {
  const KEY = KEYS[stream];
  let saved: { etag: string; rows: IndexRow[] } | null = null;
  try { const raw = await storage.getItem(KEY, ""); if (raw) saved = JSON.parse(String(raw)); } catch { /* fresh */ }
  if (saved && !indexes[stream]) indexes[stream] = saved.rows;
  try {
    const res = await fetch(`${BASE}/api/colleges/index?v=${COLLEGE_PHOTOS ? 1 : 2}${stream === "medical" ? "&stream=medical" : ""}`, { headers: saved ? { "If-None-Match": saved.etag } : {} });
    if (res.status === 304 && saved) return saved.rows;
    if (!res.ok) throw new Error(String(res.status));
    const body = await res.json();
    const etag = res.headers.get("etag") ?? "";
    const rows = body.colleges as IndexRow[];
    indexes[stream] = rows;
    void storage.setItem(KEY, JSON.stringify({ etag, rows }));
    return rows;
  } catch (e) {
    if (saved) return saved.rows; // offline: the copy on the phone
    throw e;
  }
}

/** The whole index: the phone's copy at once (if any), then the server's when it differs. */
const refreshed: Partial<Record<Stream, boolean>> = {};
export function useIndex(stream: Stream = "engineering") {
  const [got, setRows] = useState<{ s: Stream; rows: IndexRow[] | null }>({ s: stream, rows: indexes[stream] });
  const rows = got.s === stream ? got.rows : indexes[stream];
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => {
    // Phase 106 part 2: the index is refreshed once a session; opening Colleges again renders the copy it already has,
    // with no second fetch and no second render of the whole list
    if (tries === 0 && indexes[stream] && refreshed[stream]) return;
    let live = true;
    setError(null);
    const set = (r: IndexRow[]) => setRows({ s: stream, rows: r });
    const loading = (loadings[stream] ??= loadIndex(stream).finally(() => { loadings[stream] = null; }));
    if (!indexes[stream]) void storage.getItem(KEYS[stream], "").then((raw) => { if (live && raw && !indexes[stream]) { try { set(JSON.parse(String(raw)).rows); } catch { /* wait */ } } });
    loading.then((r) => { refreshed[stream] = true; if (live) set(r); }).catch(() => { if (live && !indexes[stream]) setError("Colleges load nahi hue. Internet check karke Retry dabao."); });
    return () => { live = false; };
  }, [tries, stream]);
  return { rows, error, retry: () => setTries((t) => t + 1) };
}

// Phase 42a (REQ-1012/1013): GET /api/colleges/{id}?cover=1 is the light cover (its stories are stubs: `lazy`); a story's
// whole section comes from /section/{key} when the viewer needs it (the story route). Sections already fetched are kept
// when the cover comes again unchanged (same version / update), shown at once and refreshed quietly once per run; the
// cover + opened sections stay on the phone (12 colleges). A section that cannot be fetched says so, with Retry (REQ-980).
const pages = new Map<string, College>();
const pageLs = new Map<string, Set<(c: College) => void>>();
const same = (a: Story, b: Story) => a.status === b.status && a.version === b.version && a.updated === b.updated && a.tabs === b.tabs;
function setPage(id: string, d: College) {
  pages.set(id, d); keepOffline(id, JSON.stringify(d));
  pageLs.get(id)?.forEach((f) => f(d));
}
function merge(cover: College, old: College | undefined): College {
  if (!old || old.last_updated !== cover.last_updated) return cover;
  return { ...cover, stories: (cover.stories ?? []).map((s) => { const o = old.stories?.find((x) => x.key === s.key); return o && !o.lazy && same(o, s) ? o : s; }) };
}
const inflight = new Map<string, Promise<void>>();
const fresh = new Set<string>(); // sections fetched on this run (a kept one is refreshed once, quietly)
const putStory = (id: string, s: Story) => { const now = pages.get(id); if (now) setPage(id, { ...now, stories: (now.stories ?? []).map((x) => (x.key === s.key ? s : x)) }); };
/** One whole section, merged into the college (once at a time per section). A kept section stays on screen while it is
 * refreshed (re-drawn only if it changed); a stub that cannot be fetched is marked `failed` (its tab offers Retry). */
const tried = new Map<string, number>(); // a failed section is tried again on its own at most every 5 s (its error stays on screen)
export function loadSection(id: string, key: string, retry = false): Promise<void> {
  const s = pages.get(id)?.stories?.find((x) => x.key === key);
  const k = `${id}/${key}`;
  if (!s || s.status !== "published" || (fresh.has(k) && !s.lazy)) return Promise.resolve();
  if (s.failed && !retry && Date.now() - (tried.get(k) ?? 0) < 5000) return Promise.resolve();
  if (!inflight.has(k)) {
    tried.set(k, Date.now());
    if (s.failed && retry) putStory(id, { ...s, failed: false }); // Retry: "Loading…" until the answer
    inflight.set(k, fetch(`${BASE}/api/colleges/${encodeURIComponent(id)}/section/${key}`).then(async (r) => {
      if (!r.ok) throw new Error(String(r.status));
      const got = (await r.json()) as Story;
      fresh.add(k);
      const cur = pages.get(id)?.stories?.find((x) => x.key === key);
      if (!cur || JSON.stringify(cur) !== JSON.stringify(got)) putStory(id, got);
    }).catch(() => {
      const cur = pages.get(id)?.stories?.find((x) => x.key === key);
      if (cur?.lazy) putStory(id, { ...cur, failed: true }); // a kept section simply stays as it is
    }).finally(() => inflight.delete(k)));
  }
  return inflight.get(k)!;
}
// Phase 43c (Q-427): one cover request per college at a time, started as early as the finger lands (prefetchCollege on
// press-in), so the network wait overlaps the screen change instead of following it. Kept 15 s, then a fresh request.
const covers = new Map<string, { at: number; p: Promise<Response> }>();
function coverFetch(id: string, fresh = false): Promise<Response> {
  const hit = covers.get(id);
  if (!fresh && hit && Date.now() - hit.at < 15000) return hit.p.then((r) => r.clone());
  const p = fetch(`${BASE}/api/colleges/${encodeURIComponent(id)}?cover=1`);
  covers.set(id, { at: Date.now(), p });
  p.catch(() => covers.delete(id));
  return p.then((r) => r.clone());
}
/** Starts the cover request for a college the student is pressing (no state, no render). */
export const prefetchCollege = (id: string) => { if (!pages.has(id)) void coverFetch(id).catch(() => undefined); };

export function useCollege(id: string) {
  const [c, setC] = useState<College | null>(pages.get(id) ?? null);
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => {
    let live = true;
    const ls = pageLs.get(id) ?? new Set();
    pageLs.set(id, ls);
    const on = (d: College) => { if (live) setC(d); };
    ls.add(on);
    setError(null);
    coverFetch(id, tries > 0).catch(() => { throw new Error("Internet nahi mil raha. Net check karke"); }).then(async (r) => {
      if (!r.ok) throw new Error(r.status === 404 ? "Ye college nahi mila." : "Load nahi hua.");
      const raw = await r.text();
      if (texts.get(id) === raw) return; // Phase 40: the same page again: no second render under an open viewer
      texts.set(id, raw);
      let old = pages.get(id);
      if (!old) { try { const k = await storage.getItem<string | null>(OFFLINE(id), null); old = k ? JSON.parse(k) : undefined; } catch { /* none */ } } // sections opened on an earlier run
      setPage(id, merge(JSON.parse(raw) as College, old));
    }).catch(async (e) => {
      if (pages.has(id)) return;
      const kept = await storage.getItem<string | null>(OFFLINE(id), null); // Phase 40 (REQ-980): a college viewed before opens offline
      if (kept) { try { const d = JSON.parse(kept) as College; pages.set(id, d); if (live) setC(d); return; } catch { /* fall through */ } }
      if (live) setError(`${e.message} Retry dabao.`);
    });
    return () => { live = false; ls.delete(on); };
  }, [id, tries]);
  return { c, error, retry: () => setTries((t) => t + 1) };
}
export const cachedCollege = (id: string) => pages.get(id) ?? null;

/** Phase 51 (Q-502): a college as far as the index row on the phone already knows it (name, place, type, thumb / colour),
 * so its page paints the hero at once while the cover request runs; null when the index has not loaded. */
export function collegeFromIndex(id: string): College | null {
  for (const stream of ["engineering", "medical"] as Stream[]) {
    const r = indexes[stream]?.find((x) => x.id === id);
    if (!r) continue;
    const hero: Picture | null = r.hero_thumb ? { kind: "real", thumb: r.hero_thumb, full: r.hero_thumb, mid: r.hero_thumb, preview: "", colour: r.preview ?? "", width: 0, height: 0, caption: r.short, credit: null } : null;
    return { ...r, hero, sections: {}, sources: [], last_updated: null, rank_ids: {}, stream, stories: [] } as unknown as College;
  }
  return null;
}
// Phase 40 (REQ-980): the last 12 colleges opened stay on the phone for offline reopening (their photos sit in expo-image's disk cache).
const texts = new Map<string, string>();
const OFFLINE = (id: string) => `witcards.colleges.page.${id}`;
const OFFLINE_LIST = "witcards.colleges.page.list";
function keepOffline(id: string, raw: string) { // the cover + every section opened so far
  void storage.setItem(OFFLINE(id), raw);
  void storage.getItem<string | null>(OFFLINE_LIST, null).then((l) => {
    let ids: string[] = [];
    try { ids = l ? JSON.parse(l) : []; } catch { ids = []; }
    ids = [...ids.filter((x) => x !== id), id];
    ids.slice(0, -12).forEach((x) => { void storage.removeItem(OFFLINE(x)); });
    void storage.setItem(OFFLINE_LIST, JSON.stringify(ids.slice(-12)));
  });
}

// ---------- Phase 39b: story rings seen (on the phone), the list a college was opened from, the stories Compare ----------
const SEEN = "witcards.colleges.stories.seen";
let seenKeys: string[] | null = null;
const seenLs = new Set<(s: string[]) => void>();
export function useSeenStories() {
  const [s, setS] = useState<string[]>(seenKeys ?? []);
  useEffect(() => {
    seenLs.add(setS);
    if (!seenKeys) void storage.getItem(SEEN, "").then((raw) => { if (!seenKeys) { try { seenKeys = raw ? JSON.parse(String(raw)) : []; } catch { seenKeys = []; } seenLs.forEach((f) => f(seenKeys!)); } });
    return () => { seenLs.delete(setS); };
  }, []);
  return s;
}
/** Phase 42a: the stories seen to the end (`${college}/${story}`), read once. */
export const storiesSeen = (): Promise<string[]> => (seenKeys ? Promise.resolve(seenKeys) : storage.getItem(SEEN, "").then((raw) => {
  if (!seenKeys) { try { seenKeys = raw ? JSON.parse(String(raw)) : []; } catch { seenKeys = []; } }
  return seenKeys!;
}));
export function markStorySeen(cid: string, key: string) {
  const k = `${cid}/${key}`, cur = seenKeys ?? [];
  if (cur.includes(k)) return;
  seenKeys = [...cur.slice(-1999), k];
  seenLs.forEach((f) => f(seenKeys!));
  void storage.setItem(SEEN, JSON.stringify(seenKeys));
}
let browse: string[] = [];
/** The list the student opened a college from (Colleges home's current results): the end card's "next college". */
export const setBrowseList = (ids: string[]) => { browse = ids; };
export const nextInList = (id: string) => { const k = browse.indexOf(id); return k >= 0 ? browse[k + 1] ?? null : null; };

const CMP = "witcards.colleges.compare";
let cmp: Record<Stream, string[]> = { engineering: [], medical: [] };
let cmpLoaded = false;
const cmpLs = new Set<(c: Record<Stream, string[]>) => void>();
/** REQ-954: up to 3 colleges of one stream, compared from their stories. */
export function useStoryCompare(stream: Stream) {
  const [c, setC] = useState(cmp);
  useEffect(() => {
    cmpLs.add(setC);
    if (!cmpLoaded) { cmpLoaded = true; void storage.getItem(CMP, "").then((raw) => { try { if (raw) { cmp = { ...cmp, ...JSON.parse(String(raw)) }; cmpLs.forEach((f) => f(cmp)); } } catch { /* fresh */ } }); }
    return () => { cmpLs.delete(setC); };
  }, []);
  const toggle = (id: string) => {
    const list = c[stream];
    cmp = { ...cmp, [stream]: list.includes(id) ? list.filter((x) => x !== id) : [...list, id].slice(-3) };
    cmpLs.forEach((f) => f(cmp));
    void storage.setItem(CMP, JSON.stringify(cmp));
  };
  return { list: c[stream], toggle };
}

export function search(rows: IndexRow[], q: string, type: string | null, state: string | null, exam: string | null) {
  return rankRows(rows.filter((c) => (!type || c.type === type) && (!state || c.state === state) && (!exam || c.exams.includes(exam))), q);
}

// ---------- the primary Dream college ----------
export type Dream = { college_id: string | null; at: number; college: (IndexRow & { hero: Picture | null }) | null };
const DKEY = "witcards.colleges.dream";
let dream: Dream = { college_id: null, at: 0, college: null };
let bucket = "";
const ls = new Set<(d: Dream) => void>();
const publish = (d: Dream) => { dream = d; ls.forEach((f) => f(d)); if (bucket) void storage.setItem(`${DKEY}.${bucket}`, JSON.stringify(d)); };

export function useDream() {
  const who = useWho();
  const [d, setD] = useState<Dream>(dream);
  useEffect(() => { ls.add(setD); return () => { ls.delete(setD); }; }, []);
  useEffect(() => {
    if (!who.token && !who.guestId) return;
    void (async () => {
      const b = who.token ? "account" : "guest";
      if (bucket !== b) {
        bucket = b;
        dream = { college_id: null, at: 0, college: null };
        try { const raw = await storage.getItem(`${DKEY}.${b}`, ""); if (raw) dream = JSON.parse(String(raw)); } catch { /* fresh */ }
        ls.forEach((f) => f(dream));
      }
      try {
        const server = await rk<Dream>("/colleges/dream/me", who);
        if (server.at > dream.at) publish(server);
        else if (dream.at > server.at) void rk<Dream>("/colleges/dream/me", who, { method: "PUT", body: { college_id: dream.college_id, at: dream.at } }).then(publish).catch(() => {});
      } catch { /* offline: the phone's copy */ }
    })();
  }, [who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  const set = async (college: Dream["college"]) => {
    const next: Dream = { college_id: college?.id ?? null, at: Date.now(), college };
    publish(next); // at once on screen; the server confirms
    if (college && !who.token) inviteMoment("dream"); // Phase 37b: a Dream college set
    try { publish(await rk<Dream>("/colleges/dream/me", who, { method: "PUT", body: { college_id: next.college_id, at: next.at } })); } catch { /* kept on the phone, sent next time */ }
  };
  return { dream: d, set };
}

/** Q-388: photo pages take the 720 px WebP on phones; 1080 px only on a wide screen (> 500 pt) or a very dense one. */
// Phase 43c (REQ-1088): the largest variant not wider than the screen's pixels: 1080 from a 1080-px screen up, else 720.
export const pageSize = (w: number, dpr: number) => (w > 500 || w * dpr >= 1080 ? "full" : "mid") as "full" | "mid";

/** Phase 39b: Rank's Cut off / College World with this college chosen (its exam + that exam's Rank id). */
export function rankLink(tool: "cutoff" | "college", c: College): `/rank?${string}` {
  const order = tool === "cutoff" ? (["jee", "comedk", "bitsat", "adv", "wb"] as const) : (["jee", "adv", "comedk", "bitsat", "wb"] as const);
  const e = order.find((x) => c.rank_ids?.[x]);
  return e ? `/rank?tool=${tool}&exam=${e}&college=${encodeURIComponent(c.rank_ids[e])}&at=${Date.now()}` : `/rank?tool=${tool}`;
}

