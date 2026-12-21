"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.findTrap = findTrap;
// DEV-ONLY (root 21 Dec): a deterministic trap seam for the lab and the tester. A pure search over the real engine - no rule,
// config or content change. It finds a (seed, move log) whose replay springs a trap, so the lab can start a game with that seed and
// play the moves to reach the trap toast, and a tester can assert the next swipe is not blocked. Never imported by production code.
const engine_1 = require("./engine");
const rng_1 = require("./rng");
const v1_1 = require("./v1");
const DIRS = ["up", "down", "left", "right"];
/** Scan seeds from firstSeed; play a seeded random swipe sequence; return the first game that springs a trap (or null). */
function findTrap(p) {
    const level = p.level ?? 60, rows = p.rows ?? 5; // traps are seated from L31 (rules 1.0.1)
    for (let seed = p.firstSeed ?? 1; seed < (p.firstSeed ?? 1) + (p.maxSeeds ?? 500); seed++) {
        const config = (0, v1_1.makeConfig)({ seed, level, chapter_id: p.chapter_id, rows, cols: rows, chapter_ids: p.chapter_ids, excluded_set_ids: p.excluded_set_ids });
        let { session } = (0, v1_1.start)(config, p.content);
        let st = (0, rng_1.seedState)((seed * 7919) >>> 0), r;
        const moves = [];
        for (let i = 0; i < (p.maxMoves ?? 400) && !session.over; i++) {
            [r, st] = (0, rng_1.next)(st);
            const d = DIRS[Math.floor(r * 4)];
            const res = (0, engine_1.move)(session, d, p.content);
            moves.push(d);
            session = res.session;
            const trap = res.events.find((e) => e.t === "trap");
            if (trap)
                return { log: { rules_version: config.rules_version, config, moves: (0, v1_1.encodeMoves)(moves), n: moves.length }, trapAt: moves.length, event: trap };
        }
    }
    return null;
}
