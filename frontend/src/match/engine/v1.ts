// Phase 91 (REQ-9102..9104): Match rules v1.0.0 - the session config object (the ONLY input besides moves), the compact move
// log and its exact replay. Rules v1.0.0 = engine tuning 4 (backend/features/match/RULES_v1.md). Pure: no React / RN / Expo.
import { move, newGame } from "./engine";
import type { Dir, Event, SetDef, Session } from "./types";

export const RULES_VERSION = "1.0.1" as const; // the default for new games; every version in RULES_TUNING still replays
export const RULES_TUNING: Record<string, 4 | 5> = { "1.0.0": 4, "1.0.1": 5 };

export type SessionConfig = {
  rules_version: string; tuning: number; rows: number; cols: number; lives: number; seed: number; level: number;
  chapter_id: string; content_hash?: string;
  // multi-chapter sessions (W5b backend contract): sorted chapter_ids (chapter_id = the first), the combined content_hash, and the
  // set ids the server's cross-chapter ambiguity check left out. The content is mergeContent(packs, excluded_set_ids).
  chapter_ids?: string[]; excluded_set_ids?: string[];
};

/** The content of a (multi-)chapter session: the chapters' pack sets concatenated in sorted chapter order, minus the excluded ids. */
export function mergeContent(packs: { chapter: string; sets: SetDef[] }[], excluded: string[] = []): SetDef[] {
  const out = new Set(excluded);
  return [...packs].sort((a, b) => (a.chapter < b.chapter ? -1 : a.chapter > b.chapter ? 1 : 0)).flatMap((p) => p.sets.filter((x) => !out.has(x.set_id)));
}
export type MoveLog = { rules_version: string; config: SessionConfig; moves: string; n: number };

export class MatchError extends Error {
  constructor(public code: "rules_version_mismatch" | "bad_config" | "bad_moves" | "bad_timer", message: string) { super(message); }
}

const L2D: Record<string, Dir> = { U: "up", D: "down", L: "left", R: "right" };
const D2L: Record<Dir, string> = { up: "U", down: "D", left: "L", right: "R" };
export const encodeMoves = (dirs: Dir[]) => dirs.map((d) => D2L[d]).join("");
export const decodeMoves = (s: string): Dir[] => [...s].map((c) => { const d = L2D[c]; if (!d) throw new MatchError("bad_moves", `bad move letter ${c}`); return d; });

export function makeConfig(p: { seed: number; level: number; chapter_id: string; rows?: number; cols?: number; content_hash?: string; rules_version?: string;
  chapter_ids?: string[]; excluded_set_ids?: string[] }): SessionConfig {
  const rv = p.rules_version ?? RULES_VERSION;
  if (!(rv in RULES_TUNING)) throw new MatchError("rules_version_mismatch", `unknown rules ${rv}`);
  return { rules_version: rv, tuning: RULES_TUNING[rv], rows: p.rows ?? 5, cols: p.cols ?? 5, lives: 5,
    seed: p.seed >>> 0, level: p.level, chapter_id: p.chapter_id, ...(p.content_hash ? { content_hash: p.content_hash } : {}),
    ...(p.chapter_ids && p.chapter_ids.length > 1 ? { chapter_ids: [...p.chapter_ids].sort(), excluded_set_ids: [...(p.excluded_set_ids ?? [])].sort() } : {}) };
}

function check(c: SessionConfig) {
  if (!(c.rules_version in RULES_TUNING)) throw new MatchError("rules_version_mismatch", `log rules ${c.rules_version}, engine knows ${Object.keys(RULES_TUNING)}`);
  if (c.tuning !== RULES_TUNING[c.rules_version]) throw new MatchError("bad_config", `rules ${c.rules_version} is tuning ${RULES_TUNING[c.rules_version]}`);
  if (!(c.rows >= 3 && c.rows <= 8 && c.cols >= 3 && c.cols <= 8 && c.lives >= 1 && c.lives <= 9 && c.level >= 1 && c.level <= 100)) throw new MatchError("bad_config", "config out of range");
}

/** A game from its config (content = the chapter's sets the config's content_hash pins). */
export function start(config: SessionConfig, content: SetDef[]): { session: Session; events: Event[] } {
  check(config);
  return newGame(content, { level: config.level, seed: config.seed, rows: config.rows, cols: config.cols, tuning: RULES_TUNING[config.rules_version], lives: config.lives });
}

/** REQ-9103 / REQ-9104: exact replay of a move log (no-ops included); a different rules version is refused. */
export function replay(log: MoveLog, content: SetDef[]): { session: Session; events: Event[][] } {
  if (!(log.rules_version in RULES_TUNING) || log.config?.rules_version !== log.rules_version) throw new MatchError("rules_version_mismatch", `log rules ${log.rules_version}, engine knows ${Object.keys(RULES_TUNING)}`);
  if (log.n !== log.moves.length) throw new MatchError("bad_moves", "n does not match the moves");
  let { session, events } = start(log.config, content);
  const all: Event[][] = [events];
  for (const d of decodeMoves(log.moves)) { const r = move(session, d, content); session = r.session; all.push(r.events); }
  return { session, events: all };
}

/** Canonical JSON (sorted keys) - the byte form both engines hash. */
export function canon(x: unknown): string {
  if (Array.isArray(x)) return `[${x.map(canon).join(",")}]`;
  if (x && typeof x === "object") return `{${Object.keys(x).sort().filter((k) => (x as Record<string, unknown>)[k] !== undefined).map((k) => `${JSON.stringify(k)}:${canon((x as Record<string, unknown>)[k])}`).join(",")}}`;
  return JSON.stringify(x);
}
