"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __exportStar = (this && this.__exportStar) || function(m, exports) {
    for (var p in m) if (p !== "default" && !Object.prototype.hasOwnProperty.call(exports, p)) __createBinding(exports, m, p);
};
Object.defineProperty(exports, "__esModule", { value: true });
exports.TUNING_V2 = exports.TIMEOUT_EXTEND_MS = exports.timeLimitMs = exports.TIME_BONUS_PER_S = exports.tick = exports.step = exports.startRound = exports.RULES_V2 = exports.replayRound = exports.MIN_DELTA_MS = exports.makeRoundConfig = exports.HINT_COST = exports.finishRound = exports.deckContent = exports.start = exports.RULES_VERSION = exports.RULES_TUNING = exports.replay = exports.mergeContent = exports.MatchError = exports.makeConfig = exports.encodeMoves = exports.decodeMoves = exports.canon = exports.seedState = exports.rngNext = exports.TV6_ICE = exports.TUNING_VERSION = exports.TUNING = exports.summary = exports.SCORE = exports.newGame = exports.move = exports.MAX_DRAW = exports.LIVES = exports.levelWindow = exports.invariants = exports.forceStuck = exports.drawFacts = exports.deckWindow = exports.contentCeiling = exports.capFor = exports.bandFor = void 0;
// Phase 90: the Match engine's public surface (F-57: liftable as a package - zero React / RN / Expo imports).
__exportStar(require("./types"), exports);
var engine_1 = require("./engine");
Object.defineProperty(exports, "bandFor", { enumerable: true, get: function () { return engine_1.bandFor; } });
Object.defineProperty(exports, "capFor", { enumerable: true, get: function () { return engine_1.capFor; } });
Object.defineProperty(exports, "contentCeiling", { enumerable: true, get: function () { return engine_1.contentCeiling; } });
Object.defineProperty(exports, "deckWindow", { enumerable: true, get: function () { return engine_1.deckWindow; } });
Object.defineProperty(exports, "drawFacts", { enumerable: true, get: function () { return engine_1.drawFacts; } });
Object.defineProperty(exports, "forceStuck", { enumerable: true, get: function () { return engine_1.forceStuck; } });
Object.defineProperty(exports, "invariants", { enumerable: true, get: function () { return engine_1.invariants; } });
Object.defineProperty(exports, "levelWindow", { enumerable: true, get: function () { return engine_1.levelWindow; } });
Object.defineProperty(exports, "LIVES", { enumerable: true, get: function () { return engine_1.LIVES; } });
Object.defineProperty(exports, "MAX_DRAW", { enumerable: true, get: function () { return engine_1.MAX_DRAW; } });
Object.defineProperty(exports, "move", { enumerable: true, get: function () { return engine_1.move; } });
Object.defineProperty(exports, "newGame", { enumerable: true, get: function () { return engine_1.newGame; } });
Object.defineProperty(exports, "SCORE", { enumerable: true, get: function () { return engine_1.SCORE; } });
Object.defineProperty(exports, "summary", { enumerable: true, get: function () { return engine_1.summary; } });
Object.defineProperty(exports, "TUNING", { enumerable: true, get: function () { return engine_1.TUNING; } });
Object.defineProperty(exports, "TUNING_VERSION", { enumerable: true, get: function () { return engine_1.TUNING_VERSION; } });
Object.defineProperty(exports, "TV6_ICE", { enumerable: true, get: function () { return engine_1.TV6_ICE; } });
var rng_1 = require("./rng");
Object.defineProperty(exports, "rngNext", { enumerable: true, get: function () { return rng_1.next; } });
Object.defineProperty(exports, "seedState", { enumerable: true, get: function () { return rng_1.seedState; } });
var v1_1 = require("./v1");
Object.defineProperty(exports, "canon", { enumerable: true, get: function () { return v1_1.canon; } });
Object.defineProperty(exports, "decodeMoves", { enumerable: true, get: function () { return v1_1.decodeMoves; } });
Object.defineProperty(exports, "encodeMoves", { enumerable: true, get: function () { return v1_1.encodeMoves; } });
Object.defineProperty(exports, "makeConfig", { enumerable: true, get: function () { return v1_1.makeConfig; } });
Object.defineProperty(exports, "MatchError", { enumerable: true, get: function () { return v1_1.MatchError; } });
Object.defineProperty(exports, "mergeContent", { enumerable: true, get: function () { return v1_1.mergeContent; } });
Object.defineProperty(exports, "replay", { enumerable: true, get: function () { return v1_1.replay; } });
Object.defineProperty(exports, "RULES_TUNING", { enumerable: true, get: function () { return v1_1.RULES_TUNING; } });
Object.defineProperty(exports, "RULES_VERSION", { enumerable: true, get: function () { return v1_1.RULES_VERSION; } });
Object.defineProperty(exports, "start", { enumerable: true, get: function () { return v1_1.start; } });
var v2_1 = require("./v2");
Object.defineProperty(exports, "deckContent", { enumerable: true, get: function () { return v2_1.deckContent; } });
Object.defineProperty(exports, "finishRound", { enumerable: true, get: function () { return v2_1.finishRound; } });
Object.defineProperty(exports, "HINT_COST", { enumerable: true, get: function () { return v2_1.HINT_COST; } });
Object.defineProperty(exports, "makeRoundConfig", { enumerable: true, get: function () { return v2_1.makeRoundConfig; } });
Object.defineProperty(exports, "MIN_DELTA_MS", { enumerable: true, get: function () { return v2_1.MIN_DELTA_MS; } });
Object.defineProperty(exports, "replayRound", { enumerable: true, get: function () { return v2_1.replayRound; } });
Object.defineProperty(exports, "RULES_V2", { enumerable: true, get: function () { return v2_1.RULES_V2; } });
Object.defineProperty(exports, "startRound", { enumerable: true, get: function () { return v2_1.startRound; } });
Object.defineProperty(exports, "step", { enumerable: true, get: function () { return v2_1.step; } });
Object.defineProperty(exports, "tick", { enumerable: true, get: function () { return v2_1.tick; } });
Object.defineProperty(exports, "TIME_BONUS_PER_S", { enumerable: true, get: function () { return v2_1.TIME_BONUS_PER_S; } });
Object.defineProperty(exports, "timeLimitMs", { enumerable: true, get: function () { return v2_1.timeLimitMs; } });
Object.defineProperty(exports, "TIMEOUT_EXTEND_MS", { enumerable: true, get: function () { return v2_1.TIMEOUT_EXTEND_MS; } });
Object.defineProperty(exports, "TUNING_V2", { enumerable: true, get: function () { return v2_1.TUNING_V2; } });
