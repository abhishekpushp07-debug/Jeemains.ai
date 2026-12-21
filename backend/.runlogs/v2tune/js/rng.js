"use strict";
// Phase 90 (REQ-9008, REQ-9014): a seeded RNG whose whole state is one uint32 kept in the Session, so a game is a pure
// function of (seed, content, moves). mulberry32: tiny, fast, well distributed; integer-only state stays byte-identical
// across JS engines (Hermes, V8, JSC).
Object.defineProperty(exports, "__esModule", { value: true });
exports.seedState = seedState;
exports.next = next;
exports.pick = pick;
function seedState(seed) {
    // mix the seed so 1, 2, 3 ... start far apart
    let h = (seed ^ 0x9e3779b9) >>> 0;
    h = Math.imul(h ^ (h >>> 16), 0x85ebca6b) >>> 0;
    h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35) >>> 0;
    return (h ^ (h >>> 16)) >>> 0;
}
/** Next value in [0, 1) and the next state. */
function next(state) {
    const s = (state + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return [((t ^ (t >>> 14)) >>> 0) / 4294967296, s];
}
/** A whole number in [0, n) and the next state. */
function pick(state, n) {
    const [r, s] = next(state);
    return [Math.floor(r * n), s];
}
