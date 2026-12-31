// Phase 94c (owner 21 Dec): Match rules 2.0.0 - timed rounds. A round is a finite deck (the server's deck_set_ids: cap sets, all
// their facts up to 5), a clock of 29 + L seconds (a time-out = -1 life and +15 s), 1 undo (Z) and 1 hint (H), stars and a time
// bonus on clear. Pure TS; the board engine is the 1.0.x engine at tuning 6. Python port: backend/features/match/engine/v2.py.
import { capFor, deckWindow, move, newGame } from "./engine";
import type { Dir, Event, Session, SetDef, Tile } from "./types";
import { MatchError, type SessionConfig } from "./v1";

export const RULES_V2 = "3.0.0" as const; // Phase 140: 300 s rounds + the wall at 40 % (tuning 7) for new rounds
export const TUNING_V2 = 7 as const;
/** every rules version a round may carry -> its tuning; an older round (a replay, a duel started before) plays its own rules */
export const RULES_TUNING: Record<string, 6 | 7> = { "2.0.0": 6, "3.0.0": 7 };
export const timeLimitS = (rules: string, level: number) => (rules === "2.0.0" ? 29 + Math.max(1, Math.min(100, Math.round(level))) : 300);
export const TIMEOUT_EXTEND_MS = 15000, MIN_DELTA_MS = 80, HINT_COST = 10, TIME_BONUS_PER_S = 2;
export const timeLimitMs = (level: number, rules: string = RULES_V2) => timeLimitS(rules, level) * 1000;

export type RoundConfig = SessionConfig & { deck_set_ids: string[]; round_no: number; time_limit_s: number };
export type RoundLog = { rules_version: string; config: RoundConfig; moves: string; ms: number[]; tail_ms: number; timeouts: number[] };
export type Entry = "U" | "D" | "L" | "R" | "Z" | "H";
export type RoundEvent = Event | { t: "timeout"; lives: number; limitMs: number } | { t: "undo"; ok: boolean } | { t: "hint"; ok: boolean; fact?: number; anchor?: number }
  | { t: "round"; over: "cleared" | "lives" };
export type Round = {
  session: Session; prev: Session | null; undoable: boolean;
  elapsedMs: number; baseMs: number; limitMs: number; timeouts: number; lives0: number;
  undoLeft: 0 | 1; hintLeft: 0 | 1; tilesTotal: number; tilesLeft: number;
  over: false | "cleared" | "lives"; stars: 0 | 1 | 2 | 3; timeBonus: number; score: number;
  pairPoints?: number; timeBonusCapped?: boolean; // 3.0.0 only (REQ-14010): the cap and whether it bit
};
const L2D: Record<string, Dir> = { U: "up", D: "down", L: "left", R: "right" };

export function makeRoundConfig(p: { seed: number; level: number; chapter_id: string; deck_set_ids: string[]; round_no: number; content_hash?: string;
  chapter_ids?: string[]; excluded_set_ids?: string[]; rules?: string }): RoundConfig {
  const level = Math.max(1, Math.min(100, Math.round(p.level)));
  const rules = p.rules ?? RULES_V2; // phase 140: a replay keeps its own rules (tv6 stays tv6)
  return { rules_version: rules as typeof RULES_V2, tuning: RULES_TUNING[rules] as typeof TUNING_V2, rows: 5, cols: 5, lives: 5, seed: p.seed >>> 0, level, chapter_id: p.chapter_id,
    ...(p.content_hash ? { content_hash: p.content_hash } : {}),
    ...(p.chapter_ids && p.chapter_ids.length > 1 ? { chapter_ids: [...p.chapter_ids].sort(), excluded_set_ids: [...(p.excluded_set_ids ?? [])].sort() } : {}),
    deck_set_ids: [...p.deck_set_ids].sort(), round_no: p.round_no, time_limit_s: timeLimitS(rules, level) };
}

function check(c: RoundConfig) {
  if (!(c.rules_version in RULES_TUNING)) throw new MatchError("rules_version_mismatch", `log rules ${c.rules_version}, rounds play ${RULES_V2}`);
  if (c.tuning !== RULES_TUNING[c.rules_version] || c.time_limit_s !== timeLimitS(c.rules_version, c.level) || !Array.isArray(c.deck_set_ids) || !c.deck_set_ids.length) throw new MatchError("bad_config", "bad 2.0.0 config");
  if (!(c.rows >= 3 && c.rows <= 8 && c.cols >= 3 && c.cols <= 8 && c.lives >= 1 && c.lives <= 9 && c.level >= 1 && c.level <= 100)) throw new MatchError("bad_config", "config out of range");
}

/** The round's content: the deck's sets, in deck (sorted) order. */
export const deckContent = (c: RoundConfig, content: SetDef[]): SetDef[] => { const by = new Map(content.map((x) => [x.set_id, x])); return c.deck_set_ids.map((id) => by.get(id)).filter(Boolean) as SetDef[]; };

function tiles(s: Session) {
  const total = Object.values(s.facts).reduce((n, f) => n + f.length, 0);
  const done = s.completed.reduce((n, c) => n + (s.facts[c.set] ?? []).length, 0) + s.board.reduce((n, t) => n + (t?.kind === "anchor" ? (t.absorbed ?? []).length : 0), 0);
  return [total, total - done] as const;
}

function settle(r: Round): Round {
  const [tot, left] = tiles(r.session);
  const out: Round = { ...r, tilesTotal: tot, tilesLeft: left };
  if (!out.over && r.session.over === "cleared") out.over = "cleared";
  if (!out.over && (r.session.over === "full" || r.session.lives <= 0)) out.over = "lives";
  let bonus = 0, stars: Round["stars"] = 0;
  if (out.over === "cleared") {
    const leftMs = Math.max(0, out.limitMs - out.elapsedMs);
    bonus = TIME_BONUS_PER_S * Math.floor(leftMs / 1000);
    if ((r.session.tv ?? 0) >= 7) { // REQ-14010: rules 3.0.0 caps the time bonus at the round's pair points (0 when they are <= 0)
      const pair = r.session.completed.reduce((n, c) => n + c.points, 0);
      out.pairPoints = pair; out.timeBonusCapped = bonus > Math.max(0, pair);
      bonus = Math.min(bonus, Math.max(0, pair));
    }
    const lost = out.lives0 - r.session.lives;
    stars = lost === 0 && leftMs * 2 >= out.baseMs ? 3 : lost <= 1 ? 2 : 1;
  }
  out.timeBonus = bonus; out.stars = stars;
  out.score = Math.max(0, r.session.score - (r.hintLeft ? 0 : HINT_COST)) + bonus;
  return out;
}

export function startRound(config: RoundConfig, content: SetDef[]): { round: Round; events: RoundEvent[] } {
  check(config);
  const { session, events } = newGame(deckContent(config, content), { level: config.level, seed: config.seed, rows: config.rows, cols: config.cols, tuning: RULES_TUNING[config.rules_version], lives: config.lives });
  const base = config.time_limit_s * 1000;
  const r = settle({ session, prev: null, undoable: false, elapsedMs: 0, baseMs: base, limitMs: base, timeouts: 0, lives0: config.lives, undoLeft: 1, hintLeft: 1,
    tilesTotal: 0, tilesLeft: 0, over: false, stars: 0, timeBonus: 0, score: 0 });
  return { round: r, events: [...events, ...(r.over ? [{ t: "round", over: r.over } as RoundEvent] : [])] };
}

/** The clock only: every time-out the elapsed time has crossed fires (-1 life, +15 s each); 0 lives ends the round. */
function clock(r0: Round, ms: number, events: RoundEvent[]): Round {
  let r = { ...r0, elapsedMs: r0.elapsedMs + ms };
  while (!r.over && r.elapsedMs >= r.limitMs) {
    const session = { ...r.session, lives: r.session.lives - 1 };
    r = { ...r, session, limitMs: r.limitMs + TIMEOUT_EXTEND_MS, timeouts: r.timeouts + 1, undoable: false, prev: null };
    events.push({ t: "timeout", lives: session.lives, limitMs: r.limitMs });
    if (session.lives <= 0) { r = settle({ ...r, over: "lives" }); events.push({ t: "round", over: "lives" }); }
  }
  return r;
}

export function tick(round: Round, ms: number): { round: Round; events: RoundEvent[] } {
  if (round.over) return { round, events: [] };
  const events: RoundEvent[] = [];
  return { round: settle(clock(round, ms, events)), events };
}

/** One logged entry after `ms` milliseconds: due time-outs first, then the swipe / undo / hint. */
export function step(round: Round, entry: Entry, ms: number, content: SetDef[]): { round: Round; events: RoundEvent[] } {
  if (round.over) throw new MatchError("bad_moves", "entry after the round ended");
  const events: RoundEvent[] = [];
  let r = clock(round, ms, events);
  if (r.over) return { round: r, events };
  if (entry === "Z") {
    const ok = r.undoLeft === 1 && r.undoable && !!r.prev;
    events.push({ t: "undo", ok });
    if (ok) r = { ...r, session: r.prev as Session, prev: null, undoable: false, undoLeft: 0 };
  } else if (entry === "H") {
    const hit = r.hintLeft ? hintPair(r.session) : null;
    events.push(hit ? { t: "hint", ok: true, fact: hit[0], anchor: hit[1] } : { t: "hint", ok: false });
    if (hit) r = { ...r, hintLeft: 0 };
  } else {
    const d = L2D[entry];
    if (!d) throw new MatchError("bad_moves", `bad entry ${entry}`);
    const res = move(r.session, d, content);
    events.push(...res.events);
    if (res.session !== r.session) {
      const risky = res.events.some((e) => e.t === "trap" || e.t === "rescue") || res.session.lives < r.session.lives;
      r = { ...r, prev: risky ? null : r.session, undoable: !risky, session: res.session };
    }
  }
  const out = settle(r);
  if (out.over && !round.over) events.push({ t: "round", over: out.over });
  return { round: out, events };
}

function hintPair(s: Session): [number, number] | null {
  const anchors = new Map<string, number>();
  s.board.forEach((t) => { if (t?.kind === "anchor") anchors.set(t.set, t.id); });
  for (const t of s.board) if (t?.kind === "fact" && !t.frost && anchors.has(t.set)) return [(t as Tile).id, anchors.get(t.set) as number];
  return null;
}

/** Close the clock at the round's end (clear, fail or quit): the tail can still fire time-outs. */
export function finishRound(round: Round, tailMs: number): { round: Round; events: RoundEvent[] } {
  return tick(round, tailMs);
}

/** Exact replay of a round log; the client's time-out indices must equal the recomputed crossings (bad_timer otherwise). */
export function replayRound(log: RoundLog, content: SetDef[]): { round: Round; events: RoundEvent[][]; timeouts: number[] } {
  if (!(log.rules_version in RULES_TUNING) || log.config?.rules_version !== log.rules_version) throw new MatchError("rules_version_mismatch", `log rules ${log.rules_version}, rounds play ${RULES_V2}`);
  if (!Array.isArray(log.ms) || log.ms.length !== log.moves.length) throw new MatchError("bad_moves", "one ms delta per entry");
  if (log.ms.some((m) => !Number.isInteger(m) || m < MIN_DELTA_MS) || !Number.isInteger(log.tail_ms) || log.tail_ms < 0) throw new MatchError("bad_timer", `deltas must be integers >= ${MIN_DELTA_MS} ms`);
  const c = deckContent(log.config, content);
  let { round, events } = startRound(log.config, content);
  const all: RoundEvent[][] = [events], tos: number[] = [];
  [...log.moves].forEach((ch, i) => {
    const res = step(round, ch as Entry, log.ms[i], c);
    res.events.forEach((e) => { if (e.t === "timeout") tos.push(i); });
    round = res.round; all.push(res.events);
  });
  const fin = finishRound(round, log.tail_ms);
  fin.events.forEach((e) => { if (e.t === "timeout") tos.push(log.moves.length); });
  round = fin.round; all.push(fin.events);
  if (round.elapsedMs > round.limitMs) throw new MatchError("bad_timer", "elapsed beyond the limit and its extensions");
  if (tos.length !== (log.timeouts ?? []).length || tos.some((x, i) => x !== log.timeouts[i])) throw new MatchError("bad_timer", `time-outs ${JSON.stringify(log.timeouts)} != crossings ${JSON.stringify(tos)}`);
  return { round, events: all, timeouts: tos };
}

/** The practice deck for a level from a chapter's cached sets: the nearest-level sets in the level's window, seeded shuffle. */
export function localDeck(sets: SetDef[], level: number, seed: number): string[] {
  const ok = deckWindow(sets, level).sets.sort((a, b) => Math.abs(a.level - level) - Math.abs(b.level - level) || (a.set_id < b.set_id ? -1 : 1));
  const pool = ok.slice(0, capFor(level) * 3);
  let x = seed >>> 0;
  for (let i = pool.length - 1; i > 0; i--) { x = (Math.imul(x, 1664525) + 1013904223) >>> 0; const j = x % (i + 1); [pool[i], pool[j]] = [pool[j], pool[i]]; }
  return pool.slice(0, capFor(level)).map((s) => s.set_id);
}

/** Phase 137 (JRN-13710): the fewest sets a board is dealt with. Fewer (an empty or short level window, a thin NEET chapter)
 *  is "not enough sets at this level yet", never a thrown error mid-start. */
export const MIN_ROUND_SETS = 2;

/** startRound, or null when the level has too few playable sets or the config/content can't make a board. Never throws. */
export function openRound(config: RoundConfig, content: SetDef[]): ReturnType<typeof startRound> | null {
  if (deckContent(config, content).length < MIN_ROUND_SETS) return null;
  try { return startRound(config, content); } catch (e) { if (e instanceof MatchError) return null; throw e; }
}
