// Phase 90 (REQ-9001..9016): Match engine types. Pure TypeScript - no React / React Native / Expo import anywhere
// in src/match/engine/, so the folder lifts out as a package (F-57). Every value is plain JSON (serialisable).

export type Dir = "up" | "down" | "left" | "right";
export const DIRS: readonly Dir[] = ["up", "down", "left", "right"];

/** Content set v0 (docs/match/RULES.md; backend schema features/match/set_schema_v0.json). */
export type FactDef = {
  fact_id: string; text: string; level: number; level_reason?: string; type?: string; peek?: string; source_quote?: string;
  trap?: { anchor_set_id: string; correction: string } | null; // REQ-9040: its one designated look-alike anchor
};
export type SetDef = {
  set_id: string;
  kind?: string;
  anchor: { text: string; level: number; why?: string; peek?: string };
  fact_pool: FactDef[]; // 2-10 (a question: 1 answer); a game draws <= 5 in the level window (REQ-9039)
  level: number; // 1-100
  lookalike_key?: string | null;
  trap_key?: string | null;
  beyond_ncert?: { source: string }; // phase 139: a NEET-plus set (beyond NCERT, inside the NMC 2026 syllabus) - display only
  learned_line?: string; // served by the API (anchor.why, else a fallback) - the UI never renders an empty why // tv2: a verified confusable-but-distinct pair; seated together from L31, wrong contact = trap
};

export type Tile = {
  id: number;
  kind: "anchor" | "fact" | "ice"; // ice (tv2): a contentless frosted droplet - a wall that thaws after `thaw` changed moves
  set: string;
  fact?: string; // fact tiles: the fact id
  absorbed?: string[]; // anchor tiles: absorbed fact ids, in order
  thaw?: number; // ice: changed moves left before it melts
  frost?: number; // fact tiles after a trap hit: moves left frozen (immovable, unmergeable)
};

export type Event =
  | { t: "slide"; tile: number; from: number; to: number }
  | { t: "merge"; anchor: number; fact: number; factId: string; set: string; from: number; at: number; combo: number; points: number }
  | { t: "bump"; tile: number; into: number; at: number }
  | { t: "complete"; anchor: number; set: string; at: number; facts: number; combo: number; points: number }
  | { t: "spawn"; tile: number; kind: "anchor" | "fact" | "ice"; set: string; fact?: string; at: number }
  | { t: "melt"; tile: number; at: number }
  | { t: "trap"; tile: number; factId: string; set: string; trapSet: string; anchor: number; at: number; correction: string; points: number }
  | { t: "thaw"; tile: number; at: number }
  | { t: "rescue"; cells: number[]; sets: string[]; lives: number; tiles: Tile[] }
  | { t: "noop" }
  | { t: "over"; reason: "full" | "cleared" };

export type Window = { level: number; lo: number; hi: number; floor: number; widened: boolean; note?: string };

export type Session = {
  v: 0;
  iceThaw?: number; // tv4: this game's derived ice thaw (band thaw x window-size scale)
  ceiling?: number; // tv4: set when the chosen level is above the chapter's content ceiling (content dealt from this level)
  idle?: number; // tv4: changed moves since the last merge / completion (escalation)
  tv?: 1 | 2 | 3 | 4 | 5 | 6 | 7; // pressure-tuning version (6 = rules 2.0.0 rounds, 7 = rules 3.0.0) (engine TUNING); absent = v0
  rows: number;
  cols: number;
  level: number;
  seed: number;
  rng: number; // the RNG state (uint32)
  cap: number; // active anchors allowed at once (2 / 3 / 4 by level)
  window: Window;
  pool: string[]; // set ids in play order candidates (eligible for this level)
  facts: Record<string, string[]>; // set id -> the fact ids drawn for this game (<= 5, from the pool, in the window)
  board: (Tile | null)[]; // rows * cols, row-major
  nextId: number;
  dealt: string[]; // fact ids already spawned (never re-spawned)
  started: string[]; // set ids whose anchor has spawned
  completed: { set: string; combo: number; points: number; move: number }[];
  traps: { set: string; factId: string; trapSet: string; move: number }[];
  lives: number; // REQ-9013a: 5 per game, no refill
  rescues: { move: number; sets: string[]; cells: number[] }[];
  score: number;
  moves: number;
  over: false | "full" | "cleared";
};

export type Summary = {
  lives: number;
  livesUsed: number;
  rescued: string[];
  score: number;
  moves: number;
  level: number;
  window: Window;
  completed: { set: string; anchor: string; facts: string[]; combo: number; points: number }[];
  unfinished: { set: string; anchor: string; absorbed: string[]; missing: string[] }[];
  traps: { fact: string; hit: string; belongs: string; correction: string }[];
};
