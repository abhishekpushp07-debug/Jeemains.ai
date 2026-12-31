// Phase 94c (owner 21 Dec): rules 2.0.0 (timed rounds) - greedy-sim tuning, golden vectors, TS<->Python parity (dev tooling only).
//   --tune-v2 N            N greedy rounds per band level per frozen content: clear rate, median elapsed / limit, invariants
//   --record-rules-v2      write golden_rules_v2.json (never overwrites); --rules-v2 replays every vector (exact)
//   --parity-gen-v2 N out  N random rounds per content -> JSONL {content, log, round_sha, events_sha}
import { createHash } from "crypto";
import * as fs from "fs";
import { TUNING, TV6 } from "../engine";
import { canon, capFor, contentCeiling, invariants, levelWindow, mergeContent, move, seedState, type Dir, type SetDef, type Session } from "../index";
import { pick } from "../rng";
import { makeRoundConfig, replayRound, startRound, step, finishRound, type Entry, type Round, type RoundEvent, type RoundLog } from "../v2";

const DIR = "/app/frontend/src/match/engine/test";
export const GOLDEN_RULES_V2 = `${DIR}/golden_rules_v2.json`;
export const GOLDEN_RULES_V3 = `${DIR}/golden_rules_v3.json`; // phase 140: rules 3.0.0 / tuning 7 (300 s, the wall at 40 %)
let RULES = process.env.V2_RULES || "3.0.0"; // the rules new sim rounds play (2.0.0 goldens stay as recorded)
const sha = (s: string) => createHash("sha256").update(s, "utf8").digest("hex");
const sets = (f: string): SetDef[] => JSON.parse(fs.readFileSync(`${DIR}/${f}`, "utf8")).sets;
export function contents(): Record<string, SetDef[]> {
  const out: Record<string, SetDef[]> = { phy: sets("repro_phy.json"), chem: sets("repro_chem.json") };
  const M = JSON.parse(fs.readFileSync(`${DIR}/repro_multi.json`, "utf8"));
  for (const [k, c] of Object.entries(M.configs) as [string, { chapter_ids: string[]; excluded_set_ids: string[] }][])
    out[k] = mergeContent(c.chapter_ids.map((ch) => ({ chapter: ch, sets: M.chapters[ch] })), c.excluded_set_ids);
  return out;
}
export const SIM_MS = 1500;
const THINK = Number(process.env.V2_THINK || 0);
let SWIPE = Number(process.env.V2_SWIPE || 1500); // honest model 1.5 s/swipe (jitter +-400 ms); sensitivity runs use 2000 // tuning probe only: a fixed think time // the greedy sim's think time per entry (1100-1899 ms, mean ~1.5 s)

/** A deterministic deck like the server's rotation: the level window's sets, rotated by round_no, cap of them. */
export function simDeck(content: SetDef[], level: number, roundNo: number): string[] {
  const ids = levelWindow(content, Math.min(level, contentCeiling(content)), capFor(level)).sets.map((s) => s.set_id).sort(); // the highest window that can deal (as the server)
  const cap = capFor(level), k = ids.length ? (roundNo * cap) % ids.length : 0;
  return [...ids.slice(k), ...ids.slice(0, k)].slice(0, cap);
}

function greedy(s: Session, content: SetDef[]): Dir | null {
  let best: Dir | null = null, bs = -Infinity;
  for (const d of ["up", "left", "down", "right"] as Dir[]) {
    const r = move(s, d, content);
    if (r.session === s) continue;
    const v = (r.session.completed.length - s.completed.length) * 100 + (r.session.score - s.score) - r.events.reduce((n, e) => n + (e.t === "trap" || e.t === "rescue" ? 50 : 0), 0) - r.session.board.filter(Boolean).length;
    if (v > bs) { bs = v; best = d; }
  }
  return best;
}
/** The W1 routing greedy (features/match/sim.py): completions, merges, traps, the facts' distance to their anchors, free cells, and a
 *  seeded tie-break - a player who routes facts toward their anchors instead of oscillating on a static score. */
function route(s: Session, content: SetDef[], rnd: (n: number) => number): Dir | null {
  let best: Dir | null = null, bs = -Infinity;
  for (const d of ["up", "left", "down", "right"] as Dir[]) {
    const r = move(s, d, content);
    if (r.session === s) continue;
    const c = (t: string) => r.events.filter((e) => e.t === t).length, b = r.session.board, C = r.session.cols;
    let dist = 0;
    b.forEach((t, i) => { if (t && t.kind === "fact") { const a = b.findIndex((x) => !!x && x.kind === "anchor" && x.set === t.set); if (a >= 0) dist += Math.abs(Math.floor(i / C) - Math.floor(a / C)) + Math.abs((i % C) - (a % C)); } });
    const v = c("complete") * 1000 + c("merge") * 100 - c("trap") * 300 - c("rescue") * 300 - dist * 3 + b.filter((t) => !t).length + rnd(1000) / 200;
    if (v > bs) { bs = v; best = d; }
  }
  return best;
}
const POLICY = (process.env.V2_POLICY || "greedy") as "greedy" | "route";
const D2L: Record<Dir, Entry> = { up: "U", down: "D", left: "L", right: "R" };

/** One simulated round: greedy swipes, ~1.5 s each (seeded jitter), an optional hint / undo, a short tail. */
export function simRound(content: SetDef[], key: string, level: number, seed: number, roundNo: number, mode: "greedy" | "random" | "route" = "greedy", checkEvery = false) {
  const config = makeRoundConfig({ seed, level, chapter_id: key, deck_set_ids: simDeck(content, level, roundNo), round_no: roundNo, rules: RULES });
  let { round } = startRound(config, content);
  let rng = seedState(seed ^ 0x9e3779b9);
  const rnd = (n: number) => { const [v, st] = pick(rng, n); rng = st; return v; };
  let moves = "", hinted = false, undid = false;
  const ms: number[] = [], timeouts: number[] = [];
  const all: RoundEvent[][] = [];
  let inv = checkEvery ? invariants(round.session, content).length : 0; // the opening deal too
  for (let i = 0; i < 400 && !round.over; i++) {
    let e: Entry;
    if (!hinted && i === 3 && seed % 3 === 0) { e = "H"; hinted = true; }
    else if (!undid && i === 6 && seed % 4 === 0) { e = "Z"; undid = true; }
    else {
      const d = mode === "greedy" ? greedy(round.session, content) : mode === "route" ? route(round.session, content, rnd) : (["up", "down", "left", "right"] as Dir[])[rnd(4)];
      e = d ? D2L[d] : "U";
    }
    const t = THINK ? THINK : SWIPE - 400 + rnd(800) + (seed % 7 === 0 && i === 10 ? (config.rules_version === "2.0.0" ? 40000 : 310000) : 0); // some rounds idle once (a time-out)
    const r = step(round, e, t, content);
    r.events.forEach((x) => { if (x.t === "timeout") timeouts.push(i); });
    moves += e; ms.push(t); round = r.round; all.push(r.events);
    if (checkEvery) inv += invariants(round.session, content).length;
  }
  const tail = round.over ? 0 : 500;
  const f = finishRound(round, tail);
  f.events.forEach((x) => { if (x.t === "timeout") timeouts.push(moves.length); });
  round = f.round;
  const log: RoundLog = { rules_version: config.rules_version, config, moves, ms, tail_ms: tail, timeouts };
  return { log, round, inv };
}

type Probe = { ice?: { every: number; thaw: number }[]; tv6?: Partial<typeof TV6>; swipe?: number; policy?: "greedy" | "route"; seed0?: number };
const med = (a: number[]) => { const b = [...a].sort((x, y) => x - y); return b.length ? +b[Math.floor(b.length / 2)].toFixed(3) : null; };
/** Greedy-sim tuning: clear rate, median elapsed / base limit of CLEARED rounds, opening fill, deck size, invariants (every step). */
export function tuneV2(n: number, probe: Probe = process.env.V2_PROBE ? JSON.parse(process.env.V2_PROBE) : {}) {
  const C = contents(), out: Record<string, unknown> = {};
  const ice0 = TUNING[6].map((b) => ({ ...(b.ice as { every: number; thaw: number }) })), tv0 = { ...TV6 }, sw0 = SWIPE;
  if (process.env.V2_ICE) probe.ice = JSON.parse(process.env.V2_ICE);
  (probe.ice ?? []).forEach((ice, i) => { TUNING[6][i].ice = { ...ice }; });
  Object.assign(TV6, probe.tv6 ?? {});
  SWIPE = probe.swipe ?? SWIPE;
  for (const band of [[10, 20, 30], [40, 55, 70], [80, 90, 100]]) {
    let clr = 0, tot = 0, bad = 0, frozen = 0, clrTo = 0, failTo = 0, failRes = 0;
    const frac: number[] = [], fill: number[] = [], deck: number[] = [], moves: number[] = [];
    for (const key of Object.keys(C)) for (const L of band) for (let seed = 1 + (probe.seed0 ?? 0); seed <= n + (probe.seed0 ?? 0); seed++) {
      const { log, inv } = simRound(C[key], key, L, seed * 7919 + L, seed, probe.policy ?? POLICY, true);
      const { round, events } = replayRound(log, C[key]);
      const s0 = startRound(log.config, C[key]).round.session;
      fill.push(s0.board.filter(Boolean).length / s0.board.length);
      deck.push(Object.values(s0.facts).reduce((k, f) => k + f.length, 0));
      tot++; clr += round.over === "cleared" ? 1 : 0;
      if (round.over === "cleared") { frac.push(round.elapsedMs / round.baseMs); moves.push(round.session.moves); clrTo += round.timeouts ? 1 : 0; }
      else { failTo += round.timeouts; failRes += round.session.rescues.length; }
      bad += inv || invariants(round.session, C[key]).length ? 1 : 0; void events;
      frozen += round.over ? 0 : 1;
    }
    out[`L${band[0]}-${band[2]}`] = { rounds: tot, clear_rate: +(clr / tot).toFixed(3), median_cleared_elapsed_of_limit: med(frac), open_fill_median: med(fill), open_fill_min: +Math.min(...fill).toFixed(2), open_fill_max: +Math.max(...fill).toFixed(2), deck_facts_median: med(deck), cleared_moves_median: med(moves), cleared_with_timeout: +(clrTo / Math.max(1, clr)).toFixed(2), fail_timeouts_mean: +(failTo / Math.max(1, tot - clr)).toFixed(2), fail_rescues_mean: +(failRes / Math.max(1, tot - clr)).toFixed(2), invariant_fail: bad, unfinished: frozen };
  }
  TUNING[6].forEach((b, i) => { b.ice = ice0[i]; }); Object.assign(TV6, tv0); SWIPE = sw0;
  return out;
}
/** --sweep-v2 N file.json: a list of probes, one line of results each. */
export function sweepV2(n: number, file: string) {
  for (const p of JSON.parse(fs.readFileSync(file, "utf8")) as Probe[]) console.log(JSON.stringify({ probe: p, res: tuneV2(n, p) }));
}

const dig = (round: Round, events: RoundEvent[][]) => ({ round_sha: sha(canon(round)), events_sha: sha(canon(events)), score: round.score, stars: round.stars, over: round.over });
type Cat = (log: RoundLog, round: Round, ev: RoundEvent[][]) => boolean;
const flat = (ev: RoundEvent[][]) => ev.flat();
const CATS: Record<string, Cat> = {
  clear_3star: (_l, r) => r.stars === 3, clear_2star: (_l, r) => r.stars === 2, clear_1star: (_l, r) => r.stars === 1,
  fail_lives: (_l, r) => r.over === "lives", timeout: (l) => l.timeouts.length > 0, tail_timeout: (l) => l.timeouts.includes(l.moves.length),
  undo_ok: (_l, _r, e) => flat(e).some((x) => x.t === "undo" && x.ok), undo_refused: (_l, _r, e) => flat(e).some((x) => x.t === "undo" && !x.ok),
  hint_ok: (_l, _r, e) => flat(e).some((x) => x.t === "hint" && x.ok), trap: (_l, _r, e) => flat(e).some((x) => x.t === "trap"),
  unfinished: (_l, r) => !r.over,
};

export function recordV2(file = GOLDEN_RULES_V2, rules = "2.0.0") {
  if (fs.existsSync(file)) { console.log(`${file} exists - not overwritten`); return; }
  RULES = rules;
  const C = contents(), out: unknown[] = [], cnt: Record<string, number> = {};
  for (const key of Object.keys(C)) for (const L of [5, 20, 31, 45, 60, 75, 90, 100]) for (let seed = 1; seed <= 40; seed++) {
    for (const mode of ["greedy", "random"] as const) {
      const { log } = simRound(C[key], key, L, seed * 104729 + L, seed % 5, mode);
      const { round, events } = replayRound(log, C[key]);
      for (const [cat, f] of Object.entries(CATS)) if ((cnt[cat] ?? 0) < 12 && f(log, round, events)) {
        cnt[cat] = (cnt[cat] ?? 0) + 1; out.push({ cat, content: key, log, ...dig(round, events) }); break;
      }
    }
  }
  fs.writeFileSync(file, JSON.stringify(out));
  console.log(file, out.length, JSON.stringify(cnt));
}

export function checkV2(ok: (c: boolean, m: string) => void, file = GOLDEN_RULES_V2) {
  const C = contents(), g = JSON.parse(fs.readFileSync(file, "utf8")) as { cat: string; content: string; log: RoundLog; round_sha: string; events_sha: string }[];
  let bad = 0;
  for (const v of g) { const { round, events } = replayRound(v.log, C[v.content]); const d = dig(round, events); if (d.round_sha !== v.round_sha || d.events_sha !== v.events_sha) bad++; }
  ok(bad === 0, `rules ${g[0].log.rules_version} goldens ${g.length - bad}/${g.length} (${new Set(g.map((v) => v.cat)).size} categories)`);
  // a tampered timer is refused
  const v = g.find((x) => x.log.moves.length > 3)!;
  const bad80 = { ...v.log, ms: v.log.ms.map((m, i) => (i === 1 ? 79 : m)) };
  let code = ""; try { replayRound(bad80, C[v.content]); } catch (e) { code = (e as { code: string }).code; }
  ok(code === "bad_timer", "a delta under 80 ms -> bad_timer");
  const wrongTo = { ...v.log, timeouts: [...v.log.timeouts, 0] };
  code = ""; try { replayRound(wrongTo, C[v.content]); } catch (e) { code = (e as { code: string }).code; }
  ok(code === "bad_timer", "time-outs not at the crossings -> bad_timer");
}

export function parityGenV2(n: number, file: string) {
  const C = contents(), lines: string[] = [];
  for (const key of Object.keys(C)) for (let i = 1; i <= n; i++) {
    const L = 1 + ((i * 37) % 100);
    const { log } = simRound(C[key], key, L, i * 2654435761, i % 7, i % 2 ? "random" : "greedy");
    const { round, events } = replayRound(log, C[key]);
    lines.push(JSON.stringify({ content: key, log, ...dig(round, events) }));
  }
  fs.writeFileSync(file, lines.join("\n") + "\n");
  console.log("parity-gen-v2", lines.length, file);
}

/** Phase 140 --mix-v3 N: a typical round's score mix, rules 2.0.0 (tv6) vs 3.0.0 (tv7), at L1/30/70/100 (route sim, N seeds per content). */
export function mixV3(n: number) {
  const C = contents(), out: Record<string, unknown>[] = [], r0 = RULES;
  for (const rules of ["2.0.0", "3.0.0"]) for (const L of [1, 30, 70, 100]) {
    RULES = rules;
    const pair: number[] = [], bonus: number[] = [], share: number[] = [], el: number[] = [], ice: number[] = [];
    let clr = 0, tot = 0, t3 = 0, cap = 0;
    for (const key of Object.keys(C)) for (let seed = 1; seed <= n; seed++) {
      const { log } = simRound(C[key], key, L, seed * 7919 + L, seed, "route");
      const { round, events } = replayRound(log, C[key]);
      tot++; const tb = round.timeBonus, pp = round.score - tb;
      ice.push(events.flat().filter((e) => e.t === "spawn" && e.kind === "ice").length);
      if (round.over === "cleared") { clr++; cap += round.timeBonusCapped ? 1 : 0; t3 += round.stars === 3 ? 1 : 0; pair.push(pp); bonus.push(tb); share.push(round.score ? tb / round.score : 0); el.push(round.elapsedMs / 1000); }
    }
    out.push({ rules, L, rounds: tot, clear_rate: +(clr / tot).toFixed(2), three_star: +(t3 / Math.max(1, clr)).toFixed(2), median_pair_points: med(pair), median_time_bonus: med(bonus), median_bonus_share: med(share), median_elapsed_s: med(el), median_ice_events: med(ice), bonus_capped: +(cap / Math.max(1, clr)).toFixed(2) });
  }
  RULES = r0;
  return out;
}
