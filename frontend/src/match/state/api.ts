// Phase 94b (REQ-9421/9422/9431/9435/9436): the Match API client. Catalog (set counts, content ceilings), the chapter
// pack (gzip; cached on the phone as its gzip bytes with its ETag, revalidated with If-None-Match), sessions start /
// finish with the app's identity (Bearer token or X-Guest-Id), and the multi-chapter capability check (does the
// server's StartIn accept chapter_ids yet?). Every call has a timeout; a failure is a null / thrown error the UI handles.
import type { Reward } from "@/src/match/api/group";
import { RULES_V2, type MoveLog, type RoundConfig, type RoundLog, type SessionConfig, type SetDef } from "@/src/match/engine";
import { storage } from "@/src/utils/storage";
import { fromB64, gunzip, toB64, utf8 } from "./gunzip";

const ROOT = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api`;
export const V1 = `${ROOT}/match/v1`;
export type Who = { token: string | null; guestId: string | null };
export type CatalogChapter = { chapter_id: string; title: string; class: string; set_count: number; content_ceiling: number; content_hash: string };
export type Pack = { chapter: string; version: string; content_ceiling: number; sets: SetDef[] };
export type Started = { session_id: string; config: SessionConfig; dealt_set_ids: string[] };
export type Verified = { score: number; moves: number; over: string | null; lives_used: number; sets_completed: string[]; traps: number; rescues: number };

export async function call(url: string, init: RequestInit = {}, ms = 8000): Promise<Response> {
  const ctrl = new AbortController(), timer = setTimeout(() => ctrl.abort(), ms);
  try { return await fetch(url, { ...init, signal: ctrl.signal }); } finally { clearTimeout(timer); }
}
export const who2h = (w: Who): Record<string, string> => ({ ...(w.token ? { Authorization: `Bearer ${w.token}` } : {}), ...(w.guestId ? { "X-Guest-Id": w.guestId } : {}) });

let catalog: Record<string, CatalogChapter> | null = null;
/** chapter_id -> its Match catalog row (all exams); the last good copy is kept for offline. */
export async function loadCatalog(): Promise<Record<string, CatalogChapter> | null> {
  if (catalog) return catalog;
  try {
    const r = await call(`${V1}/catalog`);
    if (!r.ok) throw new Error(String(r.status));
    const j = await r.json() as { exams: { subjects: { chapters: CatalogChapter[] }[] }[] };
    const m: Record<string, CatalogChapter> = {};
    for (const e of j.exams) for (const s of e.subjects) for (const c of s.chapters) m[c.chapter_id] = c;
    catalog = m;
    void storage.setItem("match.catalog.v1", JSON.stringify(m));
    return m;
  } catch {
    const raw = await storage.getItem<string>("match.catalog.v1", "");
    try { return raw ? (JSON.parse(raw) as Record<string, CatalogChapter>) : null; } catch { return null; }
  }
}

const packs = new Map<string, Pack>();
const packKey = (chapter: string) => `match.pack.v1.${chapter}`;
const decode = (b: Uint8Array) => JSON.parse(utf8(gunzip(b))) as Pack;
/** The chapter's pack. `want` = the content_hash a session pins: a cached copy of that version is used as is;
 *  otherwise the server is asked with If-None-Match. Offline: the cached copy (any version), else null. */
export async function loadPack(chapter: string, want?: string): Promise<Pack | null> {
  const mem = packs.get(chapter);
  if (mem && want && mem.version === want) return mem;
  const raw = await storage.getItem<string>(packKey(chapter), "");
  let cached: { etag: string; gz: string } | null = null;
  try { cached = raw ? JSON.parse(raw) : null; } catch { cached = null; }
  const fromCache = () => { if (!cached) return null; const p = mem ?? decode(fromB64(cached.gz)); packs.set(chapter, p); return p; };
  if (cached && want && cached.etag === `"${want}"`) return fromCache();
  try {
    const r = await call(`${V1}/packs/${encodeURIComponent(chapter)}`, { headers: cached ? { "If-None-Match": cached.etag } : {} }, 10000);
    if (r.status === 304) return fromCache();
    if (!r.ok) throw new Error(String(r.status));
    const gz = new Uint8Array(await r.arrayBuffer());
    const p = decode(gz);
    packs.set(chapter, p);
    void storage.setItem(packKey(chapter), JSON.stringify({ etag: r.headers.get("etag") ?? `"${p.version}"`, gz: toB64(gz) }));
    return p;
  } catch {
    return fromCache();
  }
}

let multi: boolean | null = null;
/** REQ-9435: true once the server's session start accepts chapter_ids (read from its OpenAPI schema; cached). */
export async function acceptsChapterIds(): Promise<boolean> {
  if (multi !== null) return multi;
  try {
    const r = await call(`${ROOT}/openapi.json`, {}, 6000);
    if (r.status === 404) return (multi = true); // 120b: production hides the schema (P117 lockdown); its server takes chapter_ids (phase 94+)
    const j = await r.json() as { components?: { schemas?: Record<string, { properties?: Record<string, unknown> }> } };
    multi = !!j.components?.schemas?.StartIn?.properties?.chapter_ids;
  } catch { return false; }
  return multi;
}

export class ApiError extends Error { constructor(public status: number, public code: string, public body: { reward?: Reward } | null = null) { super(code); } }
export async function post<T>(path: string, w: Who, body: object): Promise<T> {
  const r = await call(`${V1}${path}`, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json", ...who2h(w) }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => null);
  if (!r.ok) throw new ApiError(r.status, j?.error?.code ?? "error", j); // phase 97: a 422 still carries reward.zero_reason
  return j as T;
}
export const startSession = (w: Who, chapterIds: string[], level: number, many: boolean) =>
  post<Started>("/sessions", w, many && chapterIds.length > 1 ? { chapter_ids: chapterIds, level } : { chapter_id: chapterIds[0], level });
// Phase 94c: rules 2.0.0 timed rounds (the server picks the deck by rotation and returns its sets as the round content)
export type Best = { score: number; stars: number; level: number } | null;
export type Started2 = { session_id: string; config: RoundConfig; time_limit_s: number; deck_set_ids: string[]; round_no: number; best: Best; sets: SetDef[]; revise?: boolean; revise_set_ids?: string[]; replay_of?: string; replay_note?: string | null }; // 98: revise; 120b: replay
export type Finished2 = { verified: boolean; score: number; stars: number; cleared: boolean; next_level: number; best: Best; time_bonus: number; timeouts: number[]; elapsed_ms: number; reward?: Reward };
export const startRound2 = (w: Who, chapterIds: string[], level: number, many: boolean, revise = false, replayOf?: string) => // 98 (REQ-9807): revise -> due sets first; 409 nothing_due
  post<Started2>("/sessions", w, replayOf ? { replay_of: replayOf, level, rules_version: RULES_V2 } // 120b (REQ-12003): the server takes chapters, level, deck and seed from that round
    : { ...(many && chapterIds.length > 1 ? { chapter_ids: chapterIds } : { chapter_id: chapterIds[0] }), level, rules_version: RULES_V2, ...(revise ? { revise: true } : {}) });
// 120b (REQ-12004): one finished round for Review (score, stars, time, its deck's sets)
export type RoundReview = { session_id: string; chapter_ids: string[]; chapter_titles: (string | null)[]; level: number; score: number; stars: number; cleared: boolean; time_bonus: number;
  elapsed_ms: number; limit_ms: number | null; replay: boolean; finished_at: string | null; sets: { set_id: string; done: boolean; anchor: string | null; facts: string[] }[] };
export async function roundReview(w: Who, id: string): Promise<RoundReview> {
  const r = await call(`${V1}/history/${encodeURIComponent(id)}`, { headers: { Accept: "application/json", ...who2h(w) } });
  const j = await r.json().catch(() => null);
  if (!r.ok) throw new ApiError(r.status, j?.error?.code ?? "error", j);
  return j as RoundReview;
}
export const finishRound2 = (w: Who, id: string, log: RoundLog) => post<Finished2>(`/sessions/${id}/finish`, w, { log });
export const finishSession = (w: Who, id: string, log: MoveLog, summary: { score: number; moves: number; sets_completed: string[]; traps: number; lives_used: number }) =>
  post<{ status: string; flags: string[]; verified: Verified }>(`/sessions/${id}/finish`, w, { log, summary });
