// Phase 95 (REQ-9508): resume after the app is killed mid-round.
// HEAD (written once when a server round starts): session id, config, the dealt sets, chapters, names.
// LOG (one atomic record, rewritten after every entry the engine stepped, and every 2 s / on a time-out for the idle
// time): { sid, config, moves, ms, timeouts, elapsed } - exactly the log finish would submit (tail_ms = elapsed - sum(ms)).
// Nothing else ever writes it: no queued swipe, no no-op swipe, no entry after the round is over. When the round ends,
// the closed log is written once more with `final` (no new entry: only the clock's tail) and kept until the server has
// answered the finish: a kill / reload while it checks, or no network, leaves a "send result" prompt instead of a lost round.
// Loading rebuilds the round with the engine's replayRound (the same check the server runs); the prompt shows that rebuilt
// round (its moves, lives, time left) and a log that doesn't replay can only be abandoned. A round older than the server's
// session expiry (24 h) can only be abandoned. Finishing, quitting or abandoning clears both. Practice isn't kept.
import type { Round, RoundConfig, RoundLog, SetDef } from "@/src/match/engine";
import { storage } from "@/src/utils/storage";

const HEAD = "match.resume.head.v1", LOG = "match.resume.log.v2", OLD_LOG = "match.resume.log.v1";
export const RESUME_EXPIRY_MS = 24 * 60 * 60 * 1000;
export type ResumeHead = { sid: string; config: RoundConfig; sets: SetDef[]; played: string[]; ids: string[]; names: string; exam: string; startedAt: number };
/** One entry's record: the round's log so far + the round clock (ms since the start) at the time of writing. */
export type ResumeLog = { sid: string; config: RoundConfig; moves: string; ms: number[]; timeouts: number[]; elapsed: number; savedAt: number; final?: "end" | "quit" };
/** What a finished-but-unsent round needs for its finish + round_end event (from the rebuilt round). */
export type Ended = { quit: boolean; cleared: boolean; stars: number; score: number; completed: string[]; unfinished: string[]; traps: number; timeUsedMs: number };
/** round: the saved log rebuilt by replayRound (null = it doesn't replay, so it can only be abandoned).
 *  ended: set when the round had already ended and only its finish is missing (offer "Send result", not "Resume"). */
export type Resumable = ResumeHead & { log: ResumeLog; expired: boolean; round: Round | null; ended: Ended | null };

const sum = (a: number[]) => a.reduce((x, y) => x + y, 0);
/** The engine / server log for a record (the idle time after the last entry is the tail). */
export const roundLogOf = (l: Pick<ResumeLog, "config" | "moves" | "ms" | "timeouts" | "elapsed">): RoundLog => ({
  rules_version: l.config.rules_version, config: l.config, moves: l.moves, ms: [...l.ms], tail_ms: Math.max(0, l.elapsed - sum(l.ms)), timeouts: [...l.timeouts],
});

export const saveHead = (h: ResumeHead) => storage.setItem(HEAD, JSON.stringify(h));
export const saveLog = (l: ResumeLog) => storage.setItem(LOG, JSON.stringify(l)); // one key = one atomic write
export async function clearResume() { await Promise.all([storage.removeItem(HEAD), storage.removeItem(LOG), storage.removeItem(OLD_LOG)]); }
/** Clears only if the saved round is still `sid` (a finish answering late must not wipe the next round's record). */
export async function clearResumeIf(sid: string) {
  const h = await storage.getItem<string>(HEAD, "");
  try { if (!h || (JSON.parse(h) as ResumeHead).sid === sid) await clearResume(); } catch { await clearResume(); }
}

/** The saved round, if any, rebuilt through replayRound (a round with no entries yet still counts: the session exists). */
export async function loadResume(): Promise<Resumable | null> {
  const [h, l] = await Promise.all([storage.getItem<string>(HEAD, ""), storage.getItem<string>(LOG, "")]);
  let head: ResumeHead | null = null, rec: ResumeLog | null = null;
  try { head = h ? (JSON.parse(h) as ResumeHead) : null; rec = l ? (JSON.parse(l) as ResumeLog) : null; } catch { return null; }
  if (!head?.sid || !head.config || !Array.isArray(head.sets)) return null;
  const same = !!rec && rec.sid === head.sid && JSON.stringify(rec.config) === JSON.stringify(head.config) && typeof rec.moves === "string" && Array.isArray(rec.ms) && Array.isArray(rec.timeouts);
  const log: ResumeLog = same ? rec! : { sid: head.sid, config: head.config, moves: "", ms: [], timeouts: [], elapsed: 0, savedAt: head.startedAt };
  let round: Round | null = null, ended: Ended | null = null;
  try {
    const { deckContent, replayRound, summary } = await import("@/src/match/engine"); // the engine loads only when there is a saved round (Home stays light)
    round = replayRound(roundLogOf(log), head.sets).round;
    if (log.final) {
      const sum = summary(round.session, deckContent(head.config, head.sets));
      ended = { quit: log.final === "quit", cleared: round.over === "cleared", stars: round.stars, score: round.score, completed: sum.completed.map((c) => c.set), unfinished: sum.unfinished.map((u) => u.set), traps: sum.traps.length, timeUsedMs: Math.min(round.elapsedMs, round.limitMs) };
    } else if (round.over) round = null; // ended without a closed record (an older build): nothing to play or send
  } catch { round = null; ended = null; }
  return { ...head, log, round, ended, expired: Date.now() - head.startedAt > RESUME_EXPIRY_MS };
}

/** Sends a finished-but-unsent round's closed log (the same finish the play screen makes) and, once the server has
 *  answered, its level change + round_end event, then clears it. Offline: kept for the next try. */
export async function sendEnded(who: { token: string | null; guestId: string | null }, sv: Resumable): Promise<{ ok: true; score: number; stars: number; verified: boolean } | { ok: false; code: string; offline: boolean }> {
  if (!sv.ended) return { ok: false, code: "not_ended", offline: false };
  const [{ finishRound2, ApiError }, { setLevel }, { roundEnd, sendRoundEnd }] = await Promise.all([import("./api"), import("./levels"), import("./events")]);
  const e = sv.ended;
  try {
    const v = await finishRound2(who, sv.sid, roundLogOf(sv.log));
    if (!e.quit) {
      for (const ch of sv.played) await setLevel(ch, v.next_level);
      sendRoundEnd(who, roundEnd({ sid: sv.sid, chapters: sv.played, level: sv.config.level, cleared: v.cleared, stars: v.stars, timeUsedMs: e.timeUsedMs, traps: e.traps, completed: e.completed, unfinished: e.unfinished }));
    }
    await clearResumeIf(sv.sid);
    return { ok: true, score: v.score, stars: v.stars, verified: v.verified };
  } catch (x) {
    if (x instanceof ApiError) { await clearResumeIf(sv.sid); return { ok: false, code: x.code, offline: false }; } // answered: never again
    return { ok: false, code: "offline", offline: true };
  }
}
