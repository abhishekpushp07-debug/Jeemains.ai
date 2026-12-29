// Rapid Fire data layer (Phase 13): the API (signed in = Bearer token, guest = X-Guest-Id), the picks, and the shared
// shapes. Logic and numbers follow the old app; this file only talks to Wit Cards' own server.
import { isOwnServer } from "@/src/net/api";

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";
export const CARD_SECONDS = 20;
export const CARD_COUNTS = [30, 50, 100] as const;
export const SLOW_MS = 4000; // a sprint the server has not dealt by then is dealt from the phone's own cards
export const KEPT_NOTE = "Internet chala gaya, par aapke answers phone par rakhe hain. Line aate hi apne aap bhej diye jayenge.";
export const EMPTY_SCOPE = "Is chapter mein abhi cards nahi hain";

export type Exam = "JEE" | "NEET";
export type Pick = { subject: string; chapter: string | null };
export type Outcome = "correct" | "incorrect" | "skipped" | "timed_out";
export type Res = { card_id: string; outcome: Outcome; choice: number | null; ms: number };
export type Reward = { xp: number; coins: number; streak: number; freeze_used: boolean; level_before: number; level_after: number; level_up: boolean; xp_total: number;
  coins_total: number; level_floor: number; next_level_xp: number; played: boolean; diamonds: Record<string, number>; phoenix_streak: number; won: boolean; note: string | null;
  new_badges: { id: string; title: string; body: string }[] };
export type Bot = { pace: number; acc: number; seed: number; gap: number };
export const GEMS = [[3, "red"], [5, "blue"], [10, "emerald"], [15, "gold"], [20, "kohinoor"]] as const;
export type RfCard = { formula_after?: boolean; id: string; subject: string; chapter: string; chapter_id: string; topic: string; prompt: string; formula: string; options: string[]; answer: number; explain: string;
  source_label?: string; v?: 1; o?: 1; picture?: { url: string; w?: number; h?: number; credit?: string; marks?: { letter: string; fx: number; fy: number }[] } };
export type Summary = { total: number; correct: number; incorrect: number; skipped: number; timed_out: number; answered: number; score: number; accuracy: number | null; revise_topics: string[] };
export type Row = Res & { chapter: string; topic: string };
export type Sprint = { id: string; exam: Exam; mode: string; label: string; status: string; card_ids: string[]; picks: Pick[] | null; results: Row[]; summary: Summary | null; completed_at: string | null; cards?: RfCard[]; kept?: boolean;
  reward?: Reward | null; bot?: Bot; rival?: { score: number; forfeit: boolean; verdict: "win" | "tie" | "loss" } | null };

/** The rival's score after each card — the server's bot_scores (seeded runs + the rubber band), so the bar never lies. */
export function botScores(bot: Bot, mine: Outcome[]): number[] {
  let s = bot.seed >>> 0;
  const rand = () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
  const runs = mine.map(() => rand() < bot.acc);
  let score = 0, me = 0, hits = 0;
  return mine.map((o, i) => {
    me += o === "correct" ? 1 : 0; hits += runs[i] ? 1 : 0;
    const natural = Math.max(score, hits);
    score = me >= 5 && natural >= me ? (score >= me ? score : Math.max(score, me - bot.gap)) : natural;
    return score;
  });
}
export type Catalog = { exam: Exam; tabs: { name: string; subjects: { name: string; total: number; blocks: { heading: string; chapters: { id: string; name: string; count: number }[] }[] }[] }[] };

export type Who = { token: string | null; guestId: string | null };
export class RfError extends Error { constructor(message: string, public status: number) { super(message); } }

export async function rf<T>(path: string, who: Who, init?: { method?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE"; body?: object; timeout?: number }): Promise<T> {
  const url = `${BASE}/api/rf${path}`;
  if (!isOwnServer(url)) throw new RfError("No line", 0);
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), init?.timeout ?? 15000);
  try {
    const res = await fetch(url, {
      method: init?.method ?? "GET", signal: ctrl.signal,
      headers: { Accept: "application/json", ...(init?.body ? { "Content-Type": "application/json" } : {}),
        ...(who.token ? { Authorization: `Bearer ${who.token}` } : {}), ...(who.guestId ? { "X-Guest-Id": who.guestId } : {}) },
      body: init?.body ? JSON.stringify(init.body) : undefined,
    });
    const json = await res.json().catch(() => null);
    if (!res.ok) throw new RfError(typeof json?.detail === "string" ? json.detail : "Something went wrong.", res.status);
    return json as T;
  } catch (e) {
    if (e instanceof RfError) throw e;
    throw new RfError("No line", 0);
  } finally { clearTimeout(timer); }
}
export const noLine = (e: unknown) => !(e instanceof RfError) || e.status === 0 || e.status >= 500;

export const uuid = () => "r" + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
export const encodePicks = (p: Pick[]) => JSON.stringify(p);
export function decodePicks(s?: string): Pick[] | null {
  try { const v = JSON.parse(s || "null"); return Array.isArray(v) ? v.filter((x) => x && typeof x.subject === "string").map((x) => ({ subject: x.subject, chapter: x.chapter ?? null })) : null; } catch { return null; }
}

/** "Solo Sprint · {chapter or Mixed}" (the server gives the same label). */
export function scopeLabel(picks: Pick[], names: Record<string, string>): string {
  if (!picks.length) return "Pick chapters";
  if (picks.length === 1 && picks[0].chapter) return names[picks[0].chapter] ?? "1 chapter";
  if (picks.every((p) => !p.chapter)) return picks.map((p) => p.subject).join(" + ");
  return `${picks.length} picks · Mixed`;
}

/** The marking the server does, done on the phone for an offline result (backend finish()). */
export function summarise(cards: RfCard[], results: Res[]): { results: Row[]; summary: Summary } {
  const by = new Map<string, Res>();
  for (const r of results) if (!by.has(r.card_id)) by.set(r.card_id, r);
  const rows: Row[] = cards.map((c) => {
    const r = by.get(c.id);
    if (!r) return { card_id: c.id, outcome: "skipped", choice: null, ms: 0, chapter: c.chapter, topic: "" };
    const outcome: Outcome = r.outcome === "correct" || r.outcome === "incorrect" ? (r.choice === c.answer ? "correct" : "incorrect") : r.outcome;
    return { card_id: c.id, outcome, choice: outcome === "correct" || outcome === "incorrect" ? r.choice : null, ms: Math.min(r.ms, 21000), chapter: c.chapter, topic: c.topic || "" };
  });
  const n = (k: Outcome) => rows.filter((x) => x.outcome === k).length;
  const correct = n("correct"), incorrect = n("incorrect"), answered = correct + incorrect;
  const weak = new Map<string, number>();
  for (const x of rows) if (x.outcome === "incorrect" || x.outcome === "timed_out") weak.set(x.topic || x.chapter, (weak.get(x.topic || x.chapter) ?? 0) + 1);
  return { results: rows, summary: { total: rows.length, correct, incorrect, skipped: n("skipped"), timed_out: n("timed_out"), answered, score: correct,
    accuracy: answered ? Math.round((1000 * correct) / answered) / 10 : null, revise_topics: [...weak.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k]) => k) } };
}

export const resultTitle = (s: Summary) => (!s.answered ? "No cards answered" : (s.accuracy ?? 0) >= 80 && s.answered >= 10 ? "What a run!" : "Sprint complete");
