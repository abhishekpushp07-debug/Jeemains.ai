// Phase 90: the Match engine's public surface (F-57: liftable as a package - zero React / RN / Expo imports).
export * from "./types";
export { bandFor, capFor, contentCeiling, deckWindow, drawFacts, forceStuck, invariants, levelWindow, LIVES, MAX_DRAW, move, newGame, SCORE, summary, TUNING, TUNING_VERSION, TV6_ICE } from "./engine";
export { next as rngNext, seedState } from "./rng";
export { canon, decodeMoves, encodeMoves, makeConfig, MatchError, mergeContent, replay, RULES_TUNING, RULES_VERSION, start, type MoveLog, type SessionConfig } from "./v1";
export { deckContent, finishRound, HINT_COST, localDeck, makeRoundConfig, MIN_ROUND_SETS, openRound, MIN_DELTA_MS, replayRound, RULES_V2, startRound, step, tick, TIME_BONUS_PER_S, timeLimitMs, TIMEOUT_EXTEND_MS, TUNING_V2, type Entry, type Round, type RoundConfig, type RoundEvent, type RoundLog } from "./v2";
