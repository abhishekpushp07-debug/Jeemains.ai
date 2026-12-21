// DEV-ONLY (root 21 Dec): a deterministic trap seam for the lab and the tester. A pure search over the real engine - no rule,
// config or content change. It finds a (seed, move log) whose replay springs a trap, so the lab can start a game with that seed and
// play the moves to reach the trap toast, and a tester can assert the next swipe is not blocked. Never imported by production code.
import { move } from "./engine";
import { next as rngNext, seedState } from "./rng";
import type { Dir, Event, SetDef } from "./types";
import { encodeMoves, makeConfig, start, type MoveLog } from "./v1";

const DIRS: Dir[] = ["up", "down", "left", "right"];
export type TrapSeed = { log: MoveLog; trapAt: number; event: Extract<Event, { t: "trap" }> };

/** Scan seeds from firstSeed; play a seeded random swipe sequence; return the first game that springs a trap (or null). */
export function findTrap(p: { content: SetDef[]; chapter_id: string; level?: number; rows?: number; firstSeed?: number; maxSeeds?: number; maxMoves?: number;
  chapter_ids?: string[]; excluded_set_ids?: string[] }): TrapSeed | null {
  const level = p.level ?? 60, rows = p.rows ?? 5; // traps are seated from L31 (rules 1.0.1)
  for (let seed = p.firstSeed ?? 1; seed < (p.firstSeed ?? 1) + (p.maxSeeds ?? 500); seed++) {
    const config = makeConfig({ seed, level, chapter_id: p.chapter_id, rows, cols: rows, chapter_ids: p.chapter_ids, excluded_set_ids: p.excluded_set_ids });
    let { session } = start(config, p.content);
    let st = seedState((seed * 7919) >>> 0), r: number;
    const moves: Dir[] = [];
    for (let i = 0; i < (p.maxMoves ?? 400) && !session.over; i++) {
      [r, st] = rngNext(st);
      const d = DIRS[Math.floor(r * 4)];
      const res = move(session, d, p.content);
      moves.push(d);
      session = res.session;
      const trap = res.events.find((e): e is Extract<Event, { t: "trap" }> => e.t === "trap");
      if (trap) return { log: { rules_version: config.rules_version, config, moves: encodeMoves(moves), n: moves.length }, trapAt: moves.length, event: trap };
    }
  }
  return null;
}
