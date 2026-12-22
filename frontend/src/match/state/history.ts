// Phase 95 part 2 (REQ-9506): the player's recent rounds + best per chapter for Match setup.
// GET /api/match/v1/history?limit=5 (finished, server-verified 2.0.0 rounds, newest first). Fetched once per setup open;
// the last good answer is kept per player (memory + phone) so setup shows it at once and offline.
import { storage } from "@/src/utils/storage";
import { call, V1, who2h, type Who } from "./api";

export type HRound = { session_id: string; chapter_ids: string[]; chapter_titles: string[]; level: number; score: number; stars: number; cleared: boolean; time_bonus: number; finished_at: string };
export type HBest = { chapter_ids: string[]; chapter_titles: string[]; score: number; stars: number; level: number; at: string };
export type History = { rounds: HRound[]; best: HBest[] };

const key = (w: Who) => `match.history.v1.${w.token ? "u" : w.guestId ?? "anon"}`;
const mem = new Map<string, History>();

/** The cached answer for this player (memory, then phone), or null. */
export async function cachedHistory(w: Who): Promise<History | null> {
  const m = mem.get(key(w));
  if (m) return m;
  const raw = await storage.getItem<string>(key(w), "");
  try { return raw ? (JSON.parse(raw) as History) : null; } catch { return null; }
}

/** One fetch; on failure the cached answer (null = nothing known). */
export async function loadHistory(w: Who): Promise<{ h: History | null; live: boolean }> {
  try {
    const r = await call(`${V1}/history?limit=5`, { headers: { Accept: "application/json", ...who2h(w) } }, 8000);
    if (!r.ok) throw new Error(String(r.status));
    const j = await r.json() as Partial<History>;
    const h: History = { rounds: Array.isArray(j.rounds) ? j.rounds.slice(0, 5) : [], best: Array.isArray(j.best) ? j.best : [] };
    mem.set(key(w), h);
    void storage.setItem(key(w), JSON.stringify(h));
    return { h, live: true };
  } catch {
    return { h: await cachedHistory(w), live: false };
  }
}

/** Per chapter: its best (a single-chapter best first, else the best mix that includes it). */
export function bestFor(h: History | null, chapter: string): HBest | null {
  const all = (h?.best ?? []).filter((b) => b.chapter_ids.includes(chapter));
  const solo = all.filter((b) => b.chapter_ids.length === 1);
  return (solo.length ? solo : all).reduce<HBest | null>((a, b) => (!a || b.score > a.score ? b : a), null);
}

/** "just now", "12 min ago", "3 h ago", "yesterday", "4 d ago", else "12 Mar". */
export function ago(iso: string, now = Date.now()): string {
  const t = Date.parse(iso);
  if (!Number.isFinite(t)) return "";
  const s = Math.max(0, (now - t) / 1000);
  if (s < 60) return "just now";
  if (s < 3600) return `${Math.floor(s / 60)} min ago`;
  if (s < 86400) return `${Math.floor(s / 3600)} h ago`;
  if (s < 172800) return "yesterday";
  if (s < 7 * 86400) return `${Math.floor(s / 86400)} d ago`;
  return new Date(t).toLocaleDateString("en-IN", { day: "numeric", month: "short" });
}
