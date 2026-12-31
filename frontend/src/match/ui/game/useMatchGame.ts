// Phase 94b/94c: one Match round's life on the REAL rules 2.0.0 engine. Start a server round (POST /sessions with
// rules_version 2.0.0: the server's rotation picks the deck and returns its sets as the round content) or, with no
// server, an offline practice round from the cached pack with a local deck pick (never submitted, no level change).
// Every entry (U/D/L/R swipes, Z undo, H hint) goes through engine `step` with the running-time delta since the previous
// entry (>= 80 ms: a faster entry is held until it is due); a 250 ms `tick` fires due time-outs. A swipe the engine
// treats as a no-op (nothing moved, no time-out) is not an entry: its result is discarded and its time stays on the
// clock for the next entry (same board, same verdict, a shorter log). The log (moves, ms, tail_ms, timeouts) is exactly
// the entries passed to the engine and committed; finish submits it (logOf), the resume record holds the same thing, and
// a log never grows past the server's per-round cap (rounds.max_entries, see logCap.ts; the round ends there). Finish shows the server-verified score,
// stars, best and next level (saved via levels.ts).
import { useCallback, useEffect, useRef, useState } from "react";

import { useAccount } from "@/src/account/AccountProvider";
import { capFor, deckContent, type Dir, type Entry, type Event, finishRound, makeRoundConfig, MIN_DELTA_MS, openRound, replayRound, type Round, type RoundConfig, type RoundEvent, type RoundLog, move, type Session, type SetDef, startRound, step, summary, type Summary, tick } from "@/src/match/engine";
import { PREVIEW_DEV } from "@/src/devRoutes";
import { clearResumeIf, loadResume, roundLogOf, saveHead, saveLog, sendEnded } from "@/src/match/state/resume";
import { roundEnd, sendRoundEnd } from "@/src/match/state/events";
import { feel } from "@/src/match/state/feel";
import type { Reward } from "@/src/match/api/group";
import { finishRound2, loadCatalog, loadPack, startRound2, acceptsChapterIds, ApiError, type Best } from "@/src/match/state/api";
import { getLevel, setLevel } from "@/src/match/state/levels";
import { maxEntries } from "@/src/match/state/logCap";
import { localDeck, type RoundOutcome, type Status, type StatusKind, statusOf, useAppActive, useRunClock } from "@/src/match/state/round";

export type Toast = { key: number; kind: "trap" | "rescue"; title: string; lines: string[] };
export type Learned = { set: string; anchor: string; facts: string[]; why: string; cards: string[]; beyond?: string };
// P113: `checking` = shown at once from the phone's own replay while the server verifies
export type Result = { summary: Summary; practice: boolean; error?: string; checking?: boolean; levels: { chapter: string; from: number; to: number }[]; round: RoundOutcome; reward?: Reward | null;
  traps: { set: string; factId: string; trapSet: string }[]; revise: boolean }; // 98: traps in summary order (set = the set the fact belongs to); revise round // reward: the server's, never computed here
export type Fx = { events: Event[]; prev: Session; seq: number };
type Phase = "loading" | "playing" | "finishing" | "results" | "error";
type G = { content: SetDef[]; byId: Map<string, SetDef>; config: RoundConfig; sid: string | null; moves: string; ms: number[]; timeouts: number[]; lastE: number; played: string[]; pack?: SetDef[] }; // pack: dev only (the Force-trap search)
const LETTER: Record<Dir, Entry> = { up: "U", down: "D", left: "L", right: "R" };
/** The log of the entries the engine stepped, closed at `elapsed` (the round clock): what finish submits. */
const logOf = (cur: G, elapsed: number): RoundLog => roundLogOf({ config: cur.config, moves: cur.moves, ms: cur.ms, timeouts: cur.timeouts, elapsed });
/** REQ-9508: the resume record, one atomic write (server rounds only; never once the round is over). */
const persist = (cur: G, r: Round) => { if (cur.sid && !r.over) void saveLog({ sid: cur.sid, config: cur.config, moves: cur.moves, ms: [...cur.ms], timeouts: [...cur.timeouts], elapsed: r.elapsedMs, savedAt: Date.now() }); };
/** DEV ONLY invariant: replayRound(the log so far) must rebuild the live round exactly (board, score, lives, moves, clock).
 *  Every entry up to 200, then every 10th (a replay costs one step per entry). Metro drops it from production. */
const sig = (r: Round) => JSON.stringify([r.session.board, r.score, r.session.lives, r.session.moves, r.over, r.elapsedMs, r.limitMs, r.timeouts]);
function devReplayCheck(cur: G, live: Round) {
  if (!__DEV__) return;
  const n = cur.moves.length;
  if (n > 200 && n % 10) return;
  const log = logOf(cur, live.elapsedMs);
  const k = ((globalThis as { __matchInvariant?: { checks: number; fails: number } }).__matchInvariant ??= { checks: 0, fails: 0 }); // read by the repro script
  k.checks += 1;
  try {
    const rp = replayRound(log, [...cur.byId.values()]).round;
    if (sig(rp) !== sig(live)) k.fails += 1;
    if (sig(rp) !== sig(live)) console.error("MATCH INVARIANT: replayRound(log) != the live round", JSON.stringify({ log, replay: { moves: rp.session.moves, score: rp.score, lives: rp.session.lives, elapsed: rp.elapsedMs }, live: { moves: live.session.moves, score: live.score, lives: live.session.lives, elapsed: live.elapsedMs } }));
  } catch (e) { k.fails += 1; console.error("MATCH INVARIANT: the log does not replay", String(e), JSON.stringify({ log })); }
}
const engineEvents = (ev: RoundEvent[]) => ev.filter((e) => e.t !== "timeout" && e.t !== "undo" && e.t !== "hint" && e.t !== "round") as Event[];

/** Phase 96 (duels): the round comes from the duel (its server RoundConfig, the same for both seats), the content from the
 *  chapters' packs, and the log goes to the duel (onEntry after every committed entry / idle beat, onEnd at the round's
 *  end) instead of the solo session. `restore` rebuilds a reloaded duel board with replayRound. Absent = solo, unchanged. */
export type DuelMode = { config: RoundConfig; chapters: string[]; restore: RoundLog | null; onEntry: (log: RoundLog, r: Round, merged: boolean) => void; onEnd: (log: RoundLog, r: Round, quit: boolean) => void };

export function useMatchGame(chapterIds: string[], level: number, hold = false, resume = false, duel?: DuelMode, revise = false, replayOf?: string) {
  const replayRef = useRef(replayOf); // 120b (REQ-12003): the first begin replays that round; Replay / Next level after it are normal rounds
  const reviseRef = useRef(revise); // 98 (REQ-9807): the first begin is the Revise round; Replay / Next level are normal rounds
  const [revised, setRevised] = useState(false);
  const revisedRef = useRef(false); revisedRef.current = revised;
  const resumeRef = useRef(resume); // phase 95 (REQ-9508): the first begin restores the saved round, once
  const duelRef = useRef(duel); duelRef.current = duel;
  const { token, guestId } = useAccount();
  const whoRef = useRef({ token, guestId }); whoRef.current = { token, guestId };
  const [idReady, setIdReady] = useState(!!(token || guestId)); // wait for the app's identity (a guest id arrives a moment after launch), at most 3 s
  useEffect(() => { if (token || guestId) { setIdReady(true); return; } const t = setTimeout(() => setIdReady(true), 3000); return () => clearTimeout(t); }, [token, guestId]);
  const run = useRef(0);
  const [phase, setPhase] = useState<Phase>("loading");
  const [err, setErr] = useState("");
  const [r, setR] = useState<Round | null>(null);
  const rRef = useRef<Round | null>(null); // the latest round (ticks land here first; state follows when something shows)
  const [fx, setFx] = useState<Fx | null>(null);
  const [toast, setToast] = useState<Toast | null>(null);
  const [learned, setLearned] = useState<Learned[]>([]);
  const learnedAt = useRef(0); // the learned strip's length before the last entry (an undo rolls it back)
  const [result, setResult] = useState<Result | null>(null);
  const [practice, setPractice] = useState(false);
  const [single, setSingle] = useState(false); // REQ-9435: several chosen, the first played
  const [ceiling, setCeiling] = useState(100);
  const [best, setBest] = useState<Best>(null);
  const [hint, setHint] = useState<{ fact: number; anchor: number } | null>(null);
  const [status, setStatus] = useState<Status>({ key: 0, kind: "start", title: "" });
  const g = useRef<G | null>(null);
  const seq = useRef(0), toastTimer = useRef<ReturnType<typeof setTimeout> | null>(null), ended = useRef(false);
  const key = chapterIds.join(",");
  const dealRef = useRef<string[] | null>(null); // v5.1: the chapters the NEXT round deals from (a subject tab); null = all chosen
  const active = useAppActive();
  const running = phase === "playing" && !hold && active && !!r && !r.over;
  const clock = useRunClock(running);
  const say = useCallback((kind: StatusKind) => setStatus((x) => ({ key: x.key + 1, kind, title: "" })), []);
  const put = useCallback((nr: Round, force: boolean) => { // state only when something visible changed (not on every tick)
    const old = rRef.current; rRef.current = nr;
    if (force || !old || old.session !== nr.session || Math.ceil((old.limitMs - old.elapsedMs) / 1000) !== Math.ceil((nr.limitMs - nr.elapsedMs) / 1000) || old.over !== nr.over) setR(nr);
  }, []);

  const show = useCallback((t: Toast) => {
    setToast(t);
    if (toastTimer.current) clearTimeout(toastTimer.current);
    toastTimer.current = setTimeout(() => setToast(null), t.kind === "trap" ? 3000 : 2600); // REQ-9428: >= 2.5 s
  }, []);

  /** REQ-9508: rebuild the saved round with replayRound (loadResume ran it: the same check the server runs); the rebuilt
   *  round IS the live round (board, time, lives), the clock resumes at its time and play continues; finishing goes to
   *  the server as usual. A log that doesn't replay can't be resumed (the prompt only offers Abandon for it). */
  const restore = useCallback(async (me: number): Promise<boolean> => {
    const sv = await loadResume();
    if (me !== run.current || !sv || sv.expired || !sv.round || sv.ended) return false;
    const { config, sets, log, round } = sv;
    g.current = { content: deckContent(config, sets), byId: new Map(sets.map((x) => [x.set_id, x])), config, sid: sv.sid, moves: log.moves, ms: [...log.ms], timeouts: [...log.timeouts], lastE: log.ms.reduce((a, b) => a + b, 0), played: sv.played };
    setPractice(false); setBest(null); setSingle(false); setCeiling(100);
    seq.current += 1; setFx(null);
    clock.reset(); clock.add(round.elapsedMs); put(round, true);
    setPhase("playing");
    return true;
  }, [clock, put]);

  const begin = useCallback(async (lv: number) => {
    const me = ++run.current, stale = () => me !== run.current; // a newer start wins; an older one never lands
    setPhase("loading"); setErr(""); setRevised(false); setR(null); rRef.current = null; setFx(null); setLearned([]); setResult(null); setToast(null); setHint(null); ended.current = false;
    setStatus({ key: 0, kind: "start", title: "" });
    const dm = duelRef.current;
    if (dm) { // phase 96: a duel round (never the solo session, resume record, levels or events)
      const pks = await Promise.all(dm.chapters.map((c) => loadPack(c)));
      if (stale()) return;
      if (pks.some((pk) => !pk)) { setErr("This chapter couldn't be loaded. Check your connection."); setPhase("error"); return; }
      const sets = pks.flatMap((pk) => pk!.sets);
      g.current = { content: deckContent(dm.config, sets), byId: new Map(sets.map((x) => [x.set_id, x])), config: dm.config, sid: null, moves: "", ms: [], timeouts: [], lastE: 0, played: dm.chapters };
      setPractice(false); setBest(null); setSingle(false); setCeiling(100);
      seq.current += 1;
      if (dm.restore) { // a reload mid-duel: the local log, rebuilt by the engine's replay
        try {
          const rp = replayRound(dm.restore, sets).round;
          if (!rp.over) {
            Object.assign(g.current, { moves: dm.restore.moves, ms: [...dm.restore.ms], timeouts: [...dm.restore.timeouts], lastE: dm.restore.ms.reduce((a, b) => a + b, 0) });
            setFx(null); clock.reset(); clock.add(rp.elapsedMs); put(rp, true); setPhase("playing");
            dm.onEntry(logOf(g.current, rp.elapsedMs), rp, false); // -> the reconnect checkpoint
            return;
          }
        } catch { /* doesn't replay: a fresh board on the same round */ }
      }
      const st0 = openRound(dm.config, sets);
      if (!st0) { g.current = null; setErr("This duel's board couldn't be dealt."); setPhase("error"); return; }
      setFx({ events: engineEvents(st0.events), prev: st0.round.session, seq: seq.current });
      clock.reset(); put(st0.round, true); setPhase("playing");
      return;
    }
    if (resumeRef.current) { resumeRef.current = false; if (await restore(me)) return; } // REQ-9508: the saved round, if it still replays
    const pend = await loadResume(); // a finished round whose finish never got an answer: send it before a new round replaces it
    if (stale()) return;
    if (pend?.ended && !pend.expired) { await sendEnded(whoRef.current, pend); if (stale()) return; }
    const ids = dealRef.current?.length ? dealRef.current : key.split(",").filter(Boolean); // v5.1: a subject tab can narrow the next deal
    const [many, cat] = await Promise.all([ids.length > 1 ? acceptsChapterIds() : Promise.resolve(false), loadCatalog()]);
    const play = many ? ids : ids.slice(0, 1);
    setSingle(ids.length > 1 && !many);
    let config: RoundConfig, sid: string | null = null, content: SetDef[] = [], b: Best = null;
    try {
      const rv = reviseRef.current; reviseRef.current = false;
      const rp = replayRef.current; replayRef.current = undefined;
      const st = await startRound2(whoRef.current, play, lv, many, rv, rp);
      if (stale()) return;
      config = st.config; sid = st.session_id; content = st.sets; b = st.best; setRevised(!!st.revise);
      if (st.replay_note) show({ key: Date.now(), kind: "rescue", title: "Replay", lines: [st.replay_note] }); // REQ-12007
    } catch (e) {
      if (stale()) return;
      const status = (e as ApiError).status;
      if ((e as ApiError).code === "nothing_due") { setErr("Nothing to revise — nice!"); setPhase("error"); return; } // 98 (REQ-9808)
      if (status && status < 500 && status !== 401) { setErr("This chapter can't be played yet."); setPhase("error"); return; }
      const pks = await Promise.all(play.map((c) => loadPack(c))); // REQ-9422: no server -> practice from the cached pack
      if (stale()) return;
      if (pks.some((p) => !p)) { setErr("You're offline and this chapter isn't saved on this phone yet."); setPhase("error"); return; }
      content = pks.flatMap((p) => p!.sets);
      const seed = (Math.random() * 4294967296) >>> 0;
      config = makeRoundConfig({ seed, level: lv, chapter_id: play[0], deck_set_ids: localDeck(content, lv, seed), round_no: 0, content_hash: pks[0]!.version });
    }
    const deck = deckContent(config, content);
    g.current = { content: deck, byId: new Map(content.map((x) => [x.set_id, x])), config, sid, moves: "", ms: [], timeouts: [], lastE: 0, played: play };
    setCeiling(Math.min(...play.map((c) => cat?.[c]?.content_ceiling ?? 100)));
    if (__DEV__) void loadPack(play[0]).then((pk) => { if (g.current && pk) g.current.pack = pk.sets; });
    setPractice(!sid); setBest(b);
    if (sid) { void saveHead({ sid, config, sets: content, played: play, ids, names: JSON.stringify(Object.fromEntries(play.map((c) => [c, cat?.[c]?.title ?? c]))), exam: play[0].split("-")[0].toUpperCase(), startedAt: Date.now() }); void saveLog({ sid, config, moves: "", ms: [], timeouts: [], elapsed: 0, savedAt: Date.now() }); }
    const st = openRound(config, content); // Phase 137 (JRN-13710): a level with 0-1 playable sets is a message, never a throw
    if (!st) { g.current = null; setErr("Not enough sets at this level yet - coming soon. Try a lower level."); setPhase("error"); return; }
    seq.current += 1;
    setFx({ events: engineEvents(st.events), prev: st.round.session, seq: seq.current });
    clock.reset(); put(st.round, true);
    setPhase("playing");
  }, [key, clock, put, restore]);
  useEffect(() => () => { run.current += 1; }, []); // unmounted: an in-flight start never lands

  useEffect(() => { if (idReady) void begin(level); }, [begin, level, idReady]);

  /** End of round (cleared, out of lives, or quit): close the clock, submit the exact log, show the verified result. */
  const end = useCallback(async (quit: boolean) => {
    const cur = g.current, r0 = rRef.current;
    if (!cur || !r0 || ended.current) return;
    ended.current = true;
    let fin = r0;
    if (!r0.over) { const f = finishRound(r0, Math.max(0, clock.now() - r0.elapsedMs)); fin = f.round; f.events.forEach((e) => { if (e.t === "timeout") cur.timeouts.push(cur.moves.length); }); }
    put(fin, true);
    if (typeof performance !== "undefined" && performance.mark) performance.mark("m113-over"); // REQ-11309: the results-open harness reads these marks (one mark each, no cost)
    setPhase("finishing");
    const log = logOf(cur, fin.elapsedMs); // the same log the resume record holds
    if (duelRef.current) { duelRef.current.onEnd(log, fin, quit); return; } // phase 96: the duel posts it; the server settles
    // REQ-9508: the closed log (no new entry, only the tail) stays saved until the server answers: a kill / reload / no network
    // now leaves "Send result" on the next open instead of a lost round
    if (cur.sid) void saveLog({ sid: cur.sid, config: cur.config, moves: cur.moves, ms: [...cur.ms], timeouts: [...cur.timeouts], elapsed: fin.elapsedMs, savedAt: Date.now(), final: quit ? "quit" : "end" });
    const sum = summary(fin.session, cur.content);
    const client = { score: fin.score, stars: fin.stars };
    const leftS = Math.floor(Math.max(0, fin.limitMs - fin.elapsedMs) / 1000), lost = fin.lives0 - fin.session.lives;
    let out: RoundOutcome = { outcome: fin.over === "cleared" ? "cleared" : "failed", stars: fin.stars, score: fin.score, timeBonus: fin.timeBonus, best: Math.max(best?.score ?? 0, fin.score), nextLevel: cur.config.level, livesLost: lost, leftS, verified: false, client, ...(fin.timeBonusCapped ? { bonusCapped: true } : {}) };
    const levels: Result["levels"] = [];
    let reward: Reward | null = null; // phase 97 (REQ-9709)
    const base = { summary: sum, practice: !cur.sid, traps: fin.session.traps.map((t) => ({ set: t.set, factId: t.factId, trapSet: t.trapSet })), revise: revisedRef.current };
    if (cur.sid && !quit) { // REQ-11309: the results screen opens at once with the phone's own replay ("Checking…"), the server's answer replaces it
      if (typeof performance !== "undefined" && performance.mark) performance.mark("m113-ready");
      setResult({ ...base, levels: [], round: out, reward: null, checking: true });
      setPhase("results");
    }
    if (cur.sid) {
      try {
        const v = await finishRound2(whoRef.current, cur.sid, log);
        out = { ...out, outcome: v.cleared ? "cleared" : "failed", stars: v.stars as RoundOutcome["stars"], score: v.score, timeBonus: v.time_bonus, best: v.best?.score ?? Math.max(best?.score ?? 0, v.score), nextLevel: v.next_level, verified: v.verified }; reward = v.reward ?? null;
        if (!quit) for (const ch of cur.played) { levels.push({ chapter: ch, from: (await getLevel(ch)) ?? cur.config.level, to: v.next_level }); await setLevel(ch, v.next_level); }
        void clearResumeIf(cur.sid);
      } catch (e) {
        out = { ...out, error: e instanceof ApiError ? `Not verified (${e.code})` : "Couldn't reach the server to verify this round. It will be sent next time." };
        if (e instanceof ApiError) reward = e.body?.reward ?? null; // phase 97: the server's zero reason
        if (e instanceof ApiError) void clearResumeIf(cur.sid); // answered (refused): nothing to send again; offline keeps it
      }
    }
    if (!quit) sendRoundEnd(whoRef.current, roundEnd({ sid: cur.sid, chapters: cur.played, level: cur.config.level, cleared: out.outcome === "cleared", stars: out.stars ?? 0, // REQ-9511: fire-and-forget, server or offline practice
      timeUsedMs: Math.min(fin.elapsedMs, fin.limitMs), traps: sum.traps.length, completed: sum.completed.map((c) => c.set), unfinished: sum.unfinished.map((u) => u.set) }));
    if (quit) return;
    feel("end");
    if (!cur.sid && typeof performance !== "undefined" && performance.mark) performance.mark("m113-ready");
    setResult({ ...base, error: out.error, levels, round: out, reward });
    setPhase("results");
  }, [clock, put, best]);

  /** One entry through the engine with its running-time delta; returns false if it must wait (delta < 80 ms). */
  const queued = useRef<Entry | null>(null), qTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const apply = useCallback((entry: Entry, quiet = false): boolean => {
    const cur = g.current, r0 = rRef.current;
    if (!cur || !r0 || r0.over || ended.current || cur.moves.length >= maxEntries(cur.config)) return true; // nothing to step: dropped, never logged (per-round cap = rounds.max_entries)
    const n = clock.now(), delta = n - cur.lastE;
    if (delta < MIN_DELTA_MS) return false;
    const res = step(r0, entry, n - r0.elapsedMs, cur.content);
    if (entry !== "Z" && entry !== "H" && res.round.session === r0.session && res.events.every((e) => e.t === "noop")) return true; // a swipe that moved nothing: not an entry
    res.events.forEach((e) => { if (e.t === "timeout") cur.timeouts.push(cur.moves.length); }); // fired BEFORE this entry
    cur.moves += entry; cur.ms.push(delta); cur.lastE = n; // committed: exactly what step() was given
    persist(cur, res.round); // REQ-9508: one atomic record after every committed entry
    duelRef.current?.onEntry(logOf(cur, res.round.elapsedMs), res.round, res.round.score !== r0.score); // phase 96: progress / checkpoint
    if (__DEV__) devReplayCheck(cur, res.round);
    const ev = engineEvents(res.events);
    if (!quiet) {
      if (res.events.some((e) => e.t === "timeout")) say("time");
      const u = res.events.find((e) => e.t === "undo"), h = res.events.find((e) => e.t === "hint");
      if (u?.t === "undo" && u.ok) { setLearned((l) => l.slice(0, learnedAt.current)); setFx(null); say("undo"); }
      else if (h?.t === "hint") { if (h.ok && h.fact !== undefined && h.anchor !== undefined) { setHint({ fact: h.fact, anchor: h.anchor }); say("hint"); } }
      else if (ev.length && ev[0].t !== "noop") say(statusOf(ev));
      if (entry !== "Z" && entry !== "H" && ev[0]?.t !== "noop") learnedAt.current = learned.length;
      if (ev.some((e) => e.t === "trap")) feel("mismatch"); else if (ev.some((e) => e.t === "merge")) feel("match"); // REQ-11306/11307: one cue per entry
      for (const e of ev) {
        if (e.t === "complete") setLearned((l) => [...l, learnedOf(cur.byId, e.set, res.round.session)]);
        else if (e.t === "merge" && hint && e.fact === hint.fact) setHint(null);
        else if (e.t === "trap") {
          const f = cur.byId.get(e.set)?.fact_pool.find((x) => x.fact_id === e.factId);
          show({ key: ++seq.current, kind: "trap", title: `"${f?.text ?? ""}" isn't ${cur.byId.get(e.trapSet)?.anchor.text ?? "that anchor"}`, lines: trapLines(e.correction, cur.byId.get(e.set)?.anchor.text ?? "") });
        } else if (e.t === "rescue") {
          show({ key: ++seq.current, kind: "rescue", title: `Board stuck · −1 life (${e.lives} left)`, lines: e.sets.slice(0, 3).map((id) => `${cur.byId.get(id)?.anchor.text ?? ""} ← ${(res.round.session.facts[id] ?? []).map((f) => cur.byId.get(id)?.fact_pool.find((x) => x.fact_id === f)?.text ?? "").join(" · ")}`) });
        }
      }
      if (ev.length && ev[0].t !== "noop") { seq.current += 1; setFx({ events: ev, prev: r0.session, seq: seq.current }); }
    }
    put(res.round, true);
    if (res.round.over || cur.moves.length >= maxEntries(cur.config)) void end(false); // at the per-round cap (rounds.max_entries) the round closes (still verifiable)
    return true;
  }, [clock, put, say, show, end, learned.length, hint]);
  const applyRef = useRef(apply);
  useEffect(() => { applyRef.current = apply; }, [apply]);
  const enter = useCallback((entry: Entry) => { // hold an early entry until its delta reaches 80 ms (at most 1 queued)
    if (phase !== "playing") return;
    if (apply(entry)) return;
    queued.current = entry;
    if (qTimer.current) return;
    const retry = () => { qTimer.current = null; const q = queued.current; if (!q) return; if (applyRef.current(q)) queued.current = null; else qTimer.current = setTimeout(retry, 20); };
    qTimer.current = setTimeout(retry, 20);
  }, [apply, phase]);
  useEffect(() => () => { if (qTimer.current) clearTimeout(qTimer.current); }, []);

  const beat = useRef(0);
  useEffect(() => { // the 250 ms clock: due time-outs fire (-1 life, +15 s each; 0 lives ends the round)
    if (!running) return;
    const id = setInterval(() => {
      const cur = g.current, r0 = rRef.current;
      if (!cur || !r0 || r0.over) return;
      const d = clock.now() - r0.elapsedMs;
      if (d <= 0) return;
      const res = tick(r0, d);
      res.events.forEach((e) => { if (e.t === "timeout") cur.timeouts.push(cur.moves.length); });
      const out = res.events.some((e) => e.t === "timeout");
      if (out) say("time");
      if (out || ++beat.current % 8 === 0) { persist(cur, res.round); duelRef.current?.onEntry(logOf(cur, res.round.elapsedMs), res.round, false); if (__DEV__) devReplayCheck(cur, res.round); } // REQ-9508: the idle time (every 2 s, and on a time-out) as the record's clock: no entry, ms[] untouched
      put(res.round, res.events.length > 0);
      if (res.round.over) void end(false);
    }, 250);
    return () => clearInterval(id);
  }, [running, clock, put, say, end]);

  const swipe = useCallback((d: Dir) => enter(LETTER[d]), [enter]);
  useEffect(() => { enterRef.current = enter; }, [enter]);
  const undo = useCallback(() => { const x = rRef.current; if (!x || !x.undoLeft || !x.undoable || !x.prev) return false; enter("Z"); return true; }, [enter]);
  const useHint = useCallback(() => { const x = rRef.current; if (!x || !x.hintLeft) return false; enter("H"); return true; }, [enter]);
  useEffect(() => { if (!hint) return; const t = setTimeout(() => setHint(null), 6000); return () => clearTimeout(t); }, [hint]);
  const quit = useCallback(async () => { await end(true); }, [end]);

  /** DEV ONLY (exposed by the play screen when dev routes are on, never in production): n seeded-random swipes through
   *  the normal entry path in REAL time, 85 ms apart (the server checks the round clock against the wall clock). */
  const autoT = useRef<ReturnType<typeof setTimeout> | null>(null), enterRef = useRef<(e: Entry) => void>(() => {});
  const auto = useCallback((n: number) => {
    if (!__DEV__) return;
    let x = (Math.random() * 4294967296) >>> 0, i = 0;
    const go = () => { if (i++ >= n || !rRef.current || rRef.current.over || ended.current) return; x = (Math.imul(x, 1664525) + 1013904223) >>> 0; enterRef.current((["U", "L", "D", "R"] as const)[x >>> 30]); autoT.current = setTimeout(go, 85); };
    if (autoT.current) clearTimeout(autoT.current);
    go();
  }, []);
  /** PREVIEW_DEV ONLY (iteration_149): auto-solve - a greedy two-step look-ahead on the pure engine picks each swipe (most sets
   *  completed, then score, then fewest tiles), entered through the normal path 600 ms apart, so the round, its learned cards and
   *  the server's verify all run as in real play. */
  const solve = useCallback(() => {
    if (!PREVIEW_DEV) return;
    const D = ["U", "L", "D", "R"] as const, DIR: Record<(typeof D)[number], Dir> = { U: "up", L: "left", D: "down", R: "right" };
    const val = (s: Session) => s.completed.length * 1e6 + s.score * 10 - s.board.filter(Boolean).length;
    const go = () => {
      const r0 = rRef.current, cur = g.current;
      if (!r0 || r0.over || ended.current || !cur) return;
      let best: (typeof D)[number] = "U", bv = -Infinity;
      for (const a of D) {
        const s1 = move(r0.session, DIR[a], cur.content).session;
        if (s1 === r0.session || JSON.stringify(s1.board) === JSON.stringify(r0.session.board)) continue;
        let v = val(s1);
        for (const b of D) v = Math.max(v, val(move(s1, DIR[b], cur.content).session) - 1);
        if (v > bv) { bv = v; best = a; }
      }
      enterRef.current(best);
      autoT.current = setTimeout(go, 600); // ~600 ms a move (iteration_150) so every learned card renders for the tester
    };
    if (autoT.current) clearTimeout(autoT.current);
    go();
  }, []);
  /** DEV ONLY: run the clock to the next time-out now (adds the missing round time). The log stays self-consistent, but
   *  its clock then runs ahead of the wall clock, so the server rejects it (bad_timer) - the tampered-timer test seam. */
  const devTimeout = useCallback(() => {
    if (!__DEV__) return;
    const x = rRef.current; if (!x || x.over) return;
    clock.add(Math.max(0, x.limitMs - clock.now()) + 1);
  }, [clock]);
  /** DEV ONLY (Metro folds it away in production): a practice round seeded just before a trap (searched on rounds of this
   *  pack's own deck picks), then the trap entry through the normal path so the trap toast shows. */
  const pendTrap = useRef<Entry | null>(null);
  const forceTrap = useCallback((): boolean => {
    if (__DEV__) {
      const cur = g.current;
      if (!cur) return false;
      const all = cur.pack ?? [...cur.byId.values()];
      const groups = new Map<string, string[]>(); // look-alike sets (a trap needs a fact next to its look-alike anchor)
      all.forEach((x) => { if (x.lookalike_key) groups.set(x.lookalike_key, [...(groups.get(x.lookalike_key) ?? []), x.set_id]); });
      const pairs = [...groups.values()].filter((v) => v.length > 1);
      for (const lv of [45, 60, 30]) for (let seed = 1; seed <= 30; seed++) {
        const pair = pairs.length ? pairs[seed % pairs.length].slice(0, 2) : [];
        const deck = [...pair, ...localDeck(all.filter((x) => !pair.includes(x.set_id)), lv, seed)].slice(0, Math.max(pair.length, capFor(lv)));
        const config = makeRoundConfig({ seed, level: lv, chapter_id: cur.config.chapter_id, deck_set_ids: deck, round_no: 0 });
        const content = deckContent(config, all);
        let rr = startRound(config, all).round, y = seed;
        const es: Entry[] = [];
        for (let i = 0; i < 220 && !rr.over; i++) {
          y = (Math.imul(y, 1664525) + 1013904223) >>> 0;
          const e = (["U", "L", "D", "R"] as const)[y >>> 30], res = step(rr, e, 100, content);
          if (res.events.some((v) => v.t === "trap")) {
            let s0 = startRound(config, all).round;
            for (const p of es) s0 = step(s0, p, 100, content).round;
            g.current = { ...cur, byId: new Map(all.map((v) => [v.set_id, v])), content, config, sid: null, moves: es.join(""), ms: es.map(() => 100), timeouts: [], lastE: 100 * es.length };
            clock.reset(); clock.add(100 * es.length);
            pendTrap.current = e; ended.current = false;
            setPractice(true); setLearned([]); setResult(null); setToast(null); setFx(null); put(s0, true); setPhase("playing");
            return true;
          }
          es.push(e); rr = res.round;
        }
      }
    }
    return false;
  }, [clock, put]);
  useEffect(() => { if (__DEV__ && pendTrap.current && r && phase === "playing") { const e = pendTrap.current; pendTrap.current = null; enter(e); } }, [r, phase, enter]);

  const x = r;
  const round = {
    baseMs: x?.baseMs ?? 0, limitMs: x?.limitMs ?? 0, leftMs: x ? Math.max(0, x.limitMs - x.elapsedMs) : 0, running, timeouts: x?.timeouts ?? 0, lives: x?.session.lives ?? 5,
    undoLeft: x?.undoLeft ?? 0, canUndo: !!x && x.undoLeft === 1 && x.undoable && !!x.prev && running, hintLeft: x?.hintLeft ?? 0, hint,
    tiles: { total: x?.tilesTotal ?? 0, left: x?.tilesLeft ?? 0, cleared: x?.over === "cleared" }, score: x?.score ?? 0,
    best: Math.max(best?.score ?? 0, 0), status, outcome: result?.round ?? null, source: practice ? "practice" : "server",
  };
  return { revised, phase, err, s: x?.session ?? null, fx, toast, learned, result, practice, single, ceiling, game: g, swipe, auto, solve, forceTrap, quit, again: begin, setDeal: (ids: string[] | null) => { dealRef.current = ids; }, dismissToast: () => setToast(null), round, undo, hint: useHint, devTimeout };
}

function learnedOf(byId: Map<string, SetDef>, set: string, s: Session): Learned {
  const d0 = byId.get(set);
  return { set, anchor: d0?.anchor.text ?? "", facts: (s.facts[set] ?? []).map((f) => d0?.fact_pool.find((x) => x.fact_id === f)?.text ?? ""),
    why: d0?.learned_line || d0?.anchor.why || "", cards: (d0 as { source_card_ids?: string[] } | undefined)?.source_card_ids ?? [],
    ...(d0?.beyond_ncert ? { beyond: d0.beyond_ncert.source } : {}) };
}

const norm = (x: string) => x.normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "");
/** v2 (trap toast): the correction once; "It belongs to ..." only when the correction doesn't already name the right anchor. */
export function trapLines(correction: string, right: string): string[] {
  const c = (correction ?? "").trim();
  if (!c) return right ? [`It belongs to ${right}.`] : [];
  if (!right || /\bbelongs?\b/i.test(c) || norm(c).includes(norm(right))) return [c];
  return [c, `It belongs to ${right}.`];
}
