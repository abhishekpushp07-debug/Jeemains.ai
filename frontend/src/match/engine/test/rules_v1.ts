// Phase 91 (REQ-9105 / REQ-9107): rules v1.0.0 golden vectors + the TS side of the TS<->Python parity harness.
//   --record-rules-v1   write golden_rules_v1.json (>= 100 vectors by category; never overwrites an existing file)
//   --rules-v1          replay every v1 vector through start/replay and compare state / events / summary hashes
//   --parity-gen N out  N random games per frozen pilot chapter -> JSONL {content, config, moves, state/events/summary sha}
// Content: frozen copies (repro_phy.json, repro_chem.json) so vectors never drift with live content.
import { createHash } from "crypto";
import * as fs from "fs";
import * as path from "path";
import { findTrap } from "../dev";
import { canon, encodeMoves, makeConfig, mergeContent, move, replay, rngNext, seedState, start, summary, type Dir, type Event, type MoveLog, type SetDef, type Session } from "../index";

const DIR = "/app/frontend/src/match/engine/test";
export const GOLDEN_RULES_V1 = `${DIR}/golden_rules_v1.json`; // rules 1.0.0 (frozen)
export const GOLDEN_RULES_V101 = `${DIR}/golden_rules_v1_0_1.json`; // rules 1.0.1
export const GOLDEN_MULTI = `${DIR}/golden_multi_1_0_1.json`; // W5b: 2- and 5-chapter merged sessions, rules 1.0.1
type Content = { chapter: string; sets: SetDef[]; chapter_ids?: string[]; excluded?: string[] };
const CONTENT: Record<string, Content> = {
  phy: { chapter: "jee-phy-11-laws-of-motion", sets: JSON.parse(fs.readFileSync(`${DIR}/repro_phy.json`, "utf8")).sets },
  chem: { chapter: "jee-chem-11-chemical-bonding-and-molecular-structure", sets: JSON.parse(fs.readFileSync(`${DIR}/repro_chem.json`, "utf8")).sets },
};
// W5b: frozen multi-chapter fixture (per-chapter sets + the server's exclusions); content = mergeContent(...) exactly as the client does
const MULTI = JSON.parse(fs.readFileSync(`${DIR}/repro_multi.json`, "utf8")) as { chapters: Record<string, SetDef[]>; configs: Record<string, { chapter_ids: string[]; excluded_set_ids: string[] }> };
for (const [k, c] of Object.entries(MULTI.configs)) {
  CONTENT[k] = { chapter: c.chapter_ids[0], chapter_ids: c.chapter_ids, excluded: c.excluded_set_ids,
    sets: mergeContent(c.chapter_ids.map((ch) => ({ chapter: ch, sets: MULTI.chapters[ch] })), c.excluded_set_ids) };
}
const SINGLE = ["phy", "chem"], MULTIS = Object.keys(MULTI.configs);
const cfgOf = (c: Content, p: { seed: number; level: number; rows?: number; cols?: number; rules_version?: string }) =>
  makeConfig({ ...p, chapter_id: c.chapter, ...(c.chapter_ids ? { chapter_ids: c.chapter_ids, excluded_set_ids: c.excluded } : {}) });
const sha = (s: string) => createHash("sha256").update(s, "utf8").digest("hex");
const DIRS: Dir[] = ["up", "down", "left", "right"];

export function randMoves(n: number, seed: number): Dir[] {
  let st = seedState(seed >>> 0), r: number;
  const out: Dir[] = [];
  for (let i = 0; i < n; i++) { [r, st] = rngNext(st); out.push(DIRS[Math.floor(r * 4)]); }
  return out;
}

export function digest(s: Session, events: Event[][], content: SetDef[]) {
  return { state_sha: sha(canon(s)), events_sha: sha(canon(events)), summary_sha: sha(canon(summary(s, content))),
    score: s.score, moves: s.moves, lives: s.lives, over: s.over };
}

type Cat = (e: Event[], s: Session, prev: Session) => boolean;
const has = (e: Event[], t: Event["t"]) => e.some((x) => x.t === t);
const CATS: Record<string, Cat> = {
  slide_order: (e) => e.filter((x) => x.t === "slide").length >= 3,
  noop_move: (e) => has(e, "noop"),
  merge_precedence: (e) => e.filter((x) => x.t === "merge").length >= 2,
  multi_absorb_combo: (e) => e.some((x) => x.t === "complete" && x.combo > 1),
  completion: (e) => has(e, "complete"),
  bump: (e) => has(e, "bump"),
  trap: (e) => has(e, "trap"),
  frost_thaw: (e) => has(e, "thaw"),
  ice_seat: (e) => e.some((x) => x.t === "spawn" && x.kind === "ice"),
  ice_thaw_melt: (e) => has(e, "melt") && !has(e, "rescue"),
  stuck_rescue: (e) => has(e, "rescue"),
  escalation_idle: (e, s) => (s.idle ?? 0) >= 40 && e.some((x) => x.t === "spawn" && x.kind === "ice"),
  escalation_late: (e, s) => s.moves >= 660 && e.some((x) => x.t === "spawn" && x.kind === "ice"),
  game_over: (e) => e.some((x) => x.t === "over" && x.reason === "full"),
  cleared_with_ice: (e, s) => s.over === "cleared" && s.board.some((t) => t?.kind === "ice"),
  cleared: (e, s) => s.over === "cleared",
  content_ceiling: (_e, s) => !!s.ceiling,
};
const PER = 4; // per category per chapter -> 17 x 2 x 4 = 136 vectors (+ 4x4 board variants)

export function recordRulesV1(rules_version = "1.0.1", file = GOLDEN_RULES_V101, keys = SINGLE) {
  if (fs.existsSync(file)) { console.log(`${file} exists (frozen) - not overwritten`); return; }
  const out: Record<string, unknown>[] = [];
  for (const [key, c] of Object.entries(CONTENT).filter(([k]) => keys.includes(k))) {
    const got: Record<string, number> = Object.fromEntries(Object.keys(CATS).map((k) => [k, 0]));
    for (let g = 0; g < 6000 && Object.values(got).some((n) => n < PER); g++) {
      const level = [10, 25, 40, 55, 70, 85, 95, 100][g % 8], rows = g % 13 === 0 ? 4 : 5;
      const cfg = cfgOf(c, { seed: 1000 + g, level, rows, cols: rows, rules_version });
      const dirs = randMoves(1500, 77 + g);
      let { session } = start(cfg, c.sets);
      const cats = new Set<string>(), hitAt: Record<string, number> = {};
      if (session.ceiling) { cats.add("content_ceiling"); hitAt.content_ceiling = 0; }
      for (let i = 0; i < dirs.length && !session.over; i++) {
        const prev = session, r = move(session, dirs[i], c.sets);
        session = r.session;
        for (const [k, f] of Object.entries(CATS)) if (!(k in hitAt) && got[k] < PER && f(r.events, session, prev)) hitAt[k] = i + 1;
      }
      for (const [k, at] of Object.entries(hitAt)) {
        if (got[k] >= PER) continue;
        got[k]++;
        const n = k === "content_ceiling" ? Math.min(30, dirs.length) : Math.min(dirs.length, at + 3);
        const log: MoveLog = { rules_version: cfg.rules_version, config: cfg, moves: encodeMoves(dirs.slice(0, n)), n };
        const rp = replay(log, c.sets);
        out.push({ cat: k, content: key, log, ...digest(rp.session, rp.events, c.sets) });
      }
    }
    const short = Object.entries(got).filter(([, n]) => n < PER);
    if (short.length) console.log(`rules v1 goldens ${key}: categories short`, JSON.stringify(short));
  }
  if (rules_version === "1.0.1" && keys === SINGLE) { // the 1.0.0 trap_then_absorb games, replayed under 1.0.1 (the frosted bead is not absorbed)
    for (const v of (JSON.parse(fs.readFileSync(GOLDEN_RULES_V1, "utf8")) as { cat: string; content: string; log: MoveLog }[]).filter((x) => x.cat === "trap_then_absorb")) {
      const log: MoveLog = { ...v.log, rules_version, config: { ...v.log.config, rules_version, tuning: 5 } };
      const c = CONTENT[v.content], rp = replay(log, c.sets);
      out.push({ cat: "trap_then_absorb_v101", content: v.content, log, ...digest(rp.session, rp.events, c.sets) });
    }
  }
  fs.writeFileSync(file, JSON.stringify(out));
  console.log(`recorded ${out.length} rules ${rules_version} vectors`);
}

export const recordMulti = () => recordRulesV1("1.0.1", GOLDEN_MULTI, MULTIS);

// DEV trap seam (root 21 Dec): frozen (seed, moves) per content that spring a trap - the lab / tester replays them deterministically
export const TRAP_SEEDS = `${DIR}/trap_seeds.json`;
export function recordTrapSeeds() {
  const out: Record<string, unknown> = {};
  for (const [k, c] of Object.entries(CONTENT)) {
    let t = null;
    for (const [level, maxSeeds] of [[60, 500], [70, 2000], [55, 2000]]) {
      t = t ?? findTrap({ content: c.sets, chapter_id: c.chapter, chapter_ids: c.chapter_ids, excluded_set_ids: c.excluded, level, maxSeeds });
    }
    if (t) out[k] = { log: t.log, trapAt: t.trapAt, trap: { factId: t.event.factId, set: t.event.set, trapSet: t.event.trapSet, correction: t.event.correction } };
  }
  fs.writeFileSync(TRAP_SEEDS, JSON.stringify(out, null, 1));
  console.log("trap seeds", Object.fromEntries(Object.entries(out).map(([k, v]) => [k, (v as { trapAt: number; log: MoveLog }).log.config.seed + "@" + (v as { trapAt: number }).trapAt])));
}

export function checkRulesV1(ok: (c: boolean, m: string) => void) {
  for (const f of [GOLDEN_RULES_V1, GOLDEN_RULES_V101, GOLDEN_MULTI]) checkFile(ok, f);
  if (fs.existsSync(TRAP_SEEDS)) for (const [k, v] of Object.entries(JSON.parse(fs.readFileSync(TRAP_SEEDS, "utf8")) as Record<string, { log: MoveLog; trapAt: number; trap: { factId: string } }>)) {
    const ev = replay(v.log, CONTENT[k].sets).events;
    ok(ev.length === v.trapAt + 1 && ev[v.trapAt].some((e) => e.t === "trap" && e.factId === v.trap.factId), `trap seed ${k}: seed ${v.log.config.seed} springs ${v.trap.factId} at move ${v.trapAt}`);
  }
  for (const k of MULTIS) { // the merged content: sorted chapters, exclusions applied, no set id twice
    const c = CONTENT[k], ids = c.sets.map((x) => x.set_id);
    ok(new Set(ids).size === ids.length && !ids.some((i) => c.excluded!.includes(i)) && ids.length === c.chapter_ids!.reduce((n, ch) => n + MULTI.chapters[ch].length, 0) - c.excluded!.length,
      `${k}: merged ${ids.length} sets from ${c.chapter_ids!.length} chapters, ${c.excluded!.length} excluded`);
  }
  // 1.0.1: no trap below L31 (1.0.0 allowed L30); counted over 300 random L30 Chemistry games in each version
  const traps = (rv: string) => { let n = 0; for (let g = 0; g < 300; g++) { const log: MoveLog = { rules_version: rv, config: makeConfig({ seed: 7000 + g, level: 30, chapter_id: CONTENT.chem.chapter, rules_version: rv }), moves: encodeMoves(randMoves(600, 40 + g)), n: 600 };
    n += replay(log, CONTENT.chem.sets).events.flat().filter((e) => e.t === "trap").length; } return n; };
  const t100 = traps("1.0.0"), t101 = traps("1.0.1");
  ok(t101 === 0, `rules 1.0.1: traps at L30 = ${t101} (1.0.0: ${t100})`);
  console.log(`L30 traps over 300 games: 1.0.0 ${t100}, 1.0.1 ${t101}`);
}

function checkFile(ok: (c: boolean, m: string) => void, file: string) {
  const g = JSON.parse(fs.readFileSync(file, "utf8")) as { cat: string; content: string; log: MoveLog; state_sha: string; events_sha: string; summary_sha: string }[];
  let bad = 0;
  for (const v of g) {
    const c = CONTENT[v.content], rp = replay(v.log, c.sets), d = digest(rp.session, rp.events, c.sets);
    if (d.state_sha !== v.state_sha || d.events_sha !== v.events_sha || d.summary_sha !== v.summary_sha) bad++;
  }
  const cats = new Set(g.map((v) => v.cat));
  let refused = false;
  try { replay({ ...g[0].log, rules_version: "0.9.0", config: { ...g[0].log.config, rules_version: "0.9.0" } }, CONTENT[g[0].content].sets); } catch (e) { refused = (e as { code?: string }).code === "rules_version_mismatch"; }
  ok(bad === 0 && g.length >= 100 && refused, `${path.basename(file)} ${g.length - bad}/${g.length} (${cats.size} categories; other version refused: ${refused})`);
  console.log(`${path.basename(file)} ${g.length - bad}/${g.length} (${cats.size} categories; unknown version refused: ${refused})`);
}

/** Parity input: N random games per chapter; every 10th plays 1,500 swipes (late ramp / game over), the rest 400. */
export function parityGen(n: number, file: string, part = 0, parts = 1) {
  const fd = fs.openSync(file, "w");
  for (const [key, c] of Object.entries(CONTENT)) {
    for (let i = part; i < n; i += parts) {
      const cfg = cfgOf(c, { seed: 500000 + i, level: 1 + ((i * 37) % 100), ...(i % 50 === 7 ? { rows: 4, cols: 4 } : {}) });
      const dirs = randMoves(i % 10 === 0 ? 1500 : 400, 900000 + i);
      const log: MoveLog = { rules_version: cfg.rules_version, config: cfg, moves: encodeMoves(dirs), n: dirs.length };
      const rp = replay(log, c.sets);
      fs.writeSync(fd, JSON.stringify({ content: key, i, log, ...digest(rp.session, rp.events, c.sets) }) + "\n");
    }
  }
  fs.closeSync(fd);
}
