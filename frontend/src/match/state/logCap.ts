// The server's per-round cap on a round log: backend features/match/rounds.py max_entries(cfg). Every entry takes
// >= MIN_DELTA_MS and the round clock cannot pass the base limit plus one TIMEOUT_EXTEND_MS extension per life, so
// (time_limit_s * 1000 + lives * TIMEOUT_EXTEND_MS) // MIN_DELTA_MS entries (L1 = 1,312, L100 = 2,550 with 5 lives).
// A longer log is refused with 422 log_too_long. Same constants as the engine (v2.ts); integer division as in Python.
import { MIN_DELTA_MS, type RoundConfig, TIMEOUT_EXTEND_MS } from "@/src/match/engine";

export const maxEntries = (cfg: Pick<RoundConfig, "time_limit_s" | "lives">): number =>
  Math.floor((cfg.time_limit_s * 1000 + cfg.lives * TIMEOUT_EXTEND_MS) / MIN_DELTA_MS);
