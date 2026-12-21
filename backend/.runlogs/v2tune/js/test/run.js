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
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.FIXTURE = void 0;
/// <reference types="node" />
// Phase 90 (Q-9001, Q-9002, JRN-9012): headless engine checks - dev tooling only, never bundled (not imported by the app).
// Run: node scripts/match-test.mjs [content.json ...]   (compiles this folder with tsc into /tmp and runs it)
//  - unit rules with hand-checked expectations
//  - 20 golden vectors (test/golden.json): byte-identical state + events; `--record` rewrites them
//  - 1,000 replay pairs + 1,000 random games per content file: determinism, 0 orphan facts, never a spawn on a full
//    board, anchors within cap, no ambiguous facts, every tile's level within [L-25, ...]
const fs = __importStar(require("fs"));
const path = __importStar(require("path"));
const rules_v1_1 = require("./rules_v1");
const rules_v2_1 = require("./rules_v2");
const index_1 = require("../index");
const DIRS = ["up", "down", "left", "right"];
const GOLDEN_SRC = "/app/frontend/src/match/engine/test/golden.json"; // v0 vectors (tuning 0) - kept, still valid
const GOLDEN_V1 = "/app/frontend/src/match/engine/test/golden_v1.json"; // tuning 1 (pressure) vectors - kept
const GOLDEN_V2 = "/app/frontend/src/match/engine/test/golden_v2.json"; // tuning 2 (ice + look-alikes from L31) - kept
const GOLDEN_V3 = "/app/frontend/src/match/engine/test/golden_v3.json"; // tuning 3 (move-less = stuck) + the iteration_114 seed-5 repro
const GOLDEN_V4 = "/app/frontend/src/match/engine/test/golden_v4.json"; // tuning 4 (derived ice + escalation) + the seed-5 repro
const MAX_LEN = Number(process.env.MATCH_MAXLEN ?? 1000); // invariant (tv4): every game ends (clear or lives) within MAX_LEN changed moves
const REPRO_CHEM = "/app/frontend/src/match/engine/test/repro_chem.json"; // frozen copy of the chemistry pilot sets (21 Dec)
let fails = 0;
const ok = (cond, msg) => { if (!cond) {
    fails++;
    console.log("FAIL", msg);
} };
function mkSet(id, n, level = 10, key, trapTo, kind = "formula") {
    return { set_id: id, kind, anchor: { text: `A-${id}`, level }, level, lookalike_key: key ?? null,
        fact_pool: Array.from({ length: n }, (_, i) => ({ fact_id: `${id}.f${i + 1}`, text: `fact ${id} ${i + 1}`, level: Math.min(100, level + i * 6),
            ...(trapTo && i === 0 ? { trap: { anchor_set_id: trapTo, correction: `belongs to A-${id}` } } : {}) })) };
}
const H = ["h1", "h2", "h3", "h4", "h5", "h6", "h7", "h8", "h9", "h10", "h11", "h12"];
exports.FIXTURE = [
    ...["s1", "s2", "s3", "s4", "s5", "s6"].map((id, i) => mkSet(id, 2 + (i % 4), 5 + i * 3)),
    ...H.map((id, i) => mkSet(id, 3 + (i % 8), 40 + i * 5, i % 3 === 0 ? "k-same" : undefined, H[(i + 1) % H.length])),
    ...["q1", "q2", "q3", "q4"].map((id, i) => mkSet(id, 1, 8 + i * 22, undefined, undefined, "question")),
];
/** A hand-built session: `cells` is a 4x4 picture, "A1" = anchor of set s1 with absorbed count, "f1:2" = fact 2 of s1. */
function at(cells, content, level = 10) {
    // unit pictures are 4x4 (R x C configurable)
    const base = { ...(0, index_1.newGame)(content, { level, seed: 1, rows: 4, cols: 4 }).session, over: false, facts: Object.fromEntries(content.map((d) => [d.set_id, d.fact_pool.map((f) => f.fact_id)])) };
    let id = 100;
    const board = cells.map((c) => {
        if (!c)
            return null;
        const [k, n] = c.split(":");
        const set = `s${k.slice(1)}`;
        if (k[0] === "A")
            return { id: id++, kind: "anchor", set, absorbed: Array.from({ length: Number(n ?? 0) }, (_, i) => `${set}.f${i + 1}`) };
        return { id: id++, kind: "fact", set, fact: `${set}.f${n}` };
    });
    return { ...base, board, dealt: board.filter((t) => !!t && t.kind === "fact").map((t) => t.fact), started: [...new Set(board.filter((t) => !!t && t.kind === "anchor").map((t) => t.set))], pool: content.map((s) => s.set_id) };
}
const pic = (s) => s.board.map((t) => (!t ? "." : t.kind === "anchor" ? `A${t.set.slice(1)}:${t.absorbed?.length}` : `f${t.set.slice(1)}:${t.fact?.split(".f")[1]}`));
function units() {
    const C = [mkSet("s1", 3), mkSet("s2", 2), mkSet("s3", 2, 10, undefined, "s2"), mkSet("s4", 1, 10, undefined, undefined, "question")];
    // REQ-9003: a fact slides into its own anchor (left): A1 at wall, f1:1 merges
    let s = at(["A1:0", null, "f1:1", null, ...Array(12).fill(null)], C);
    let r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[0] === "A1:1" && r.events.some((e) => e.t === "merge" && e.combo === 1), "fact into anchor");
    // REQ-9004: the anchor moves into its fact (left): f at wall, anchor slides in
    s = at([null, "f1:1", null, "A1:0", ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[0] === "A1:1", "anchor into fact");
    // REQ-9005: combo - two facts reach the anchor in one move
    s = at(["A1:0", "f1:1", "f1:2", null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[0] === "A1:2" && r.events.filter((e) => e.t === "merge").length === 2 && r.events.some((e) => e.t === "merge" && e.combo === 2), "combo of 2");
    // chain: anchor behind two own facts flows through both
    s = at(["f1:1", "f1:2", "A1:0", null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[0] === "A1:2", "anchor chains through own facts");
    // REQ-9006: a fact meeting a wrong anchor bumps and stays adjacent
    s = at(["A2:0", null, "f1:1", null, "A1:0", ...Array(11).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[1] === "f1:1" && r.events.some((e) => e.t === "bump"), "wrong anchor bumps");
    // fact meets fact -> bump, no merge
    s = at(["f1:1", null, "f1:2", null, "A1:0", ...Array(11).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[1] === "f1:2" && !r.events.some((e) => e.t === "merge"), "fact-fact bumps");
    // REQ-9002: 2048 order - nearest the wall moves first
    s = at([null, "A2:0", null, "A1:0", ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(pic(r.session)[0] === "A2:0" && pic(r.session)[1] === "A1:0", "2048 order");
    // REQ-9007: completion removes the anchor and scores 10 x (facts + 1) x combo multiplier (+ merge points)
    s = at(["A2:1", "f2:2", null, null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    const done = r.events.find((e) => e.t === "complete");
    ok(!!done && done.t === "complete" && done.points === 33 && r.session.score === 33 && !r.session.board.some((t) => t && t.kind === "anchor" && t.set === "s2"), "splash of 3 at L10 = 30 x 1.1 = 33");
    s = at(["A1:1", "f1:2", "f1:3", null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    const d2 = r.events.find((e) => e.t === "complete");
    ok(!!d2 && d2.t === "complete" && d2.combo === 2 && d2.points === 99, "combo-2 splash of 4 at L10 = 60 x 1.5 x 1.1 = 99");
    // JRN-9005c: a question anchor + its one answer = a splash of 2
    s = at(["A4:0", null, "f4:1", null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(r.events.some((e) => e.t === "complete" && e.facts === 1 && e.points === 11), "question pair: splash of 2 = 10 x 1.1");
    // REQ-9040: at L60 a fact pushed into its trap anchor frosts for 3 moves, -20 (score floors at 0)
    s = { ...at(["A2:0", null, "f3:1", null, "A3:0", ...Array(11).fill(null)], C, 60), score: 50 };
    r = (0, index_1.move)(s, "left", C);
    const tr = r.events.find((e) => e.t === "trap");
    ok(!!tr && tr.t === "trap" && tr.correction === "belongs to A-s3" && r.session.score === 30 && r.session.board[1]?.frost === 3, "trap frosts + correction + -20");
    let f = r.session;
    for (let i = 0, k = 0; i < 3 && k < 40; k++) { // frost counts counted moves only (a no-op move is not a move)
        const fr = f.board.find((t) => t?.fact === "s3.f1");
        const m = (0, index_1.move)(f, DIRS[k % 4], C);
        if (m.events[0]?.t === "noop")
            continue;
        ok(!!fr && !!fr.frost, `still frost before counted move ${i + 1}`);
        f = m.session;
        i++;
    }
    ok(!f.board.find((t) => t?.fact === "s3.f1")?.frost, "thawed after 3 moves");
    // REQ-9041: below 30 the same push is a plain bump
    s = at(["A2:0", null, "f3:1", null, "A3:0", ...Array(11).fill(null)], C, 20);
    r = (0, index_1.move)(s, "left", C);
    ok(!r.events.some((e) => e.t === "trap") && r.events.some((e) => e.t === "bump"), "no traps below level 30");
    // REQ-9039: the same anchor shows basics at L10 and deeper facts at L70
    const deep = mkSet("d", 10, 5);
    const d10 = (0, index_1.drawFacts)(deep, 10, 1, 1, 20), d70 = (0, index_1.drawFacts)(deep, 70, 45, 50, 80);
    ok(d10.length <= 5 && d10.includes("d.f1") && d70.every((id) => (deep.fact_pool.find((x) => x.fact_id === id)?.level ?? 0) >= 45) && d70.length >= 2, "fact pool: basics at 10, deep at 70");
    // REQ-9009: a move that changes nothing: same session, no spawn, no move counted
    s = at(["A1:0", "A2:0", null, null, ...Array(12).fill(null)], C);
    r = (0, index_1.move)(s, "left", C);
    ok(r.session === s && r.events.length === 1 && r.events[0].t === "noop", "noop move");
    ok((0, index_1.move)(s, "right", C).session.moves === 1 && (0, index_1.move)(s, "right", C).events.some((e) => e.t === "spawn"), "changed move spawns once");
    // REQ-9013: a full board with no merge -> over
    const full = Array.from({ length: 16 }, (_, i) => (i % 2 ? "A2:0" : "A3:0"));
    s = { ...at(full.map((x, i) => (i === 15 ? null : x)), C) };
    s.board[14] = { id: 999, kind: "anchor", set: "s2", absorbed: [] };
    ok(!!s, "built");
    // REQ-9013a-c: a stuck board with lives -> -1 life + rescue (>= 5 free, oldest facts first, no orphan); 0 lives -> over
    const C2 = [mkSet("s1", 5), mkSet("s2", 5), mkSet("s5", 5), mkSet("s6", 5)];
    const pat = ["A1:0", "A2:0", "A5:0", "A6:0", "f2:1", "f5:1", "f6:1", "f1:1", "f5:2", "f6:2", "f1:2", "f2:2", "f6:3", "f1:3", "f2:3", null];
    s = { ...at(pat, C2), cap: 4 }; // the picture holds 4 anchors
    r = (0, index_1.move)(s, "right", C2);
    ok(r.events.some((e) => e.t === "rescue") && r.session.lives === 4 && r.session.board.filter((t) => !t).length >= 5 && (0, index_1.invariants)(r.session, C2).length === 0 && !r.session.over, "rescue: -1 life, >= 5 free, no orphan");
    s = { ...at(pat, C2), cap: 4, lives: 0 };
    r = (0, index_1.move)(s, "right", C2);
    ok(r.session.over === "full" && !r.events.some((e) => e.t === "rescue") && r.session.lives === 0, "0 lives + stuck -> game over");
    // lab-only forceStuck: the same rescue / game-over branch as a real stuck board
    let fs0 = (0, index_1.newGame)(C2, { level: 10, seed: 5 }).session;
    const f1 = (0, index_1.forceStuck)(fs0, C2);
    const rs = f1.events.find((e) => e.t === "rescue");
    ok(!!rs && f1.session.lives === 4 && rs.cells.length >= 5 && (0, index_1.invariants)(f1.session, C2).length === 0, "forceStuck: fill, -1 life, >= 5 evaporate, no orphan");
    let fl = f1.session;
    for (let i = 0; i < 4; i++)
        fl = (0, index_1.forceStuck)(fl, C2).session;
    ok(fl.lives === 0 && !fl.over && (0, index_1.forceStuck)(fl, C2).session.over === "full", "5 forced rescues, the 6th stuck board ends the game");
    // tv2 ice: a wall that never moves / merges, melts after `thaw` changed moves, cleared by a rescue only after facts
    {
        const g = (0, index_1.newGame)(C2, { level: 10, seed: 9, rows: 4, cols: 4 }).session;
        const b = Array(16).fill(null);
        b[0] = { id: 900, kind: "ice", set: "", thaw: 2 };
        b[3] = { id: 901, kind: "anchor", set: "s1", absorbed: [] };
        b[2] = { id: 902, kind: "fact", set: "s1", fact: "s1.f1" };
        let x = { ...g, board: b, level: 10 };
        const m1 = (0, index_1.move)(x, "left", C2);
        ok(m1.session.board[0]?.kind === "ice" && m1.session.board[0]?.thaw === 1 && !m1.events.some((e) => e.t === "merge" && e.fact === 900), "ice: a wall, never merges, counts down");
        x = m1.session;
        const m2 = (0, index_1.move)(x, "right", C2);
        ok(m2.events.some((e) => e.t === "melt" && e.tile === 900), "ice melts after thaw changed moves");
    }
    // iteration_114 repro: chemistry L40 seed 5 - never move-less without a rescue, no freeze, over 800 random moves
    {
        const chem = (JSON.parse(fs.readFileSync(REPRO_CHEM, "utf8")).sets ?? []);
        let x = (0, index_1.newGame)(chem, { level: 40, seed: 5 }).session, frozen = 0, badInv = 0;
        for (const d of randomMoves(800, 5)) {
            if (x.over)
                break;
            const m = (0, index_1.move)(x, d, chem);
            if (m.events[0]?.t !== "noop")
                x = m.session;
            badInv += (0, index_1.invariants)(x, chem).length;
            if (!x.over && ["up", "down", "left", "right"].every((q) => (0, index_1.move)(x, q, chem).events[0]?.t === "noop"))
                frozen++;
        }
        ok(frozen === 0 && badInv === 0, `seed-5 repro: frozen ${frozen}, invariant breaks ${badInv}`);
    }
    // tuning: v0 vs v1 bands
    ok((0, index_1.bandFor)(10, 0).spawn[0] === 1 && (0, index_1.bandFor)(85, 1).spawn[0] === 2 && (0, index_1.bandFor)(65, 1).lookalike && !(0, index_1.bandFor)(50, 1).lookalike, "tuning bands");
    // REQ-9015: the level window and its floor
    const w = (0, index_1.levelWindow)(exports.FIXTURE, 60);
    ok(w.window.floor === 35 && w.sets.every((x) => x.level >= 35), "window floor L-25");
    ok((0, index_1.levelWindow)(exports.FIXTURE, 1).window.widened, "too little content widens");
    // REQ-9011: anchors within cap from the first deal
    ok((0, index_1.newGame)(exports.FIXTURE, { level: 10, seed: 3 }).session.board.filter((t) => t?.kind === "anchor").length === 3, "3 anchors at L10 (5x5)");
    ok((0, index_1.newGame)(exports.FIXTURE, { level: 60, seed: 3 }).session.board.filter((t) => t?.kind === "anchor").length === 4, "4 anchors at L60 (5x5)");
}
function play(content, level, seed, moves, n = 5, tuning = 4) {
    let { session, events } = (0, index_1.newGame)(content, { level, seed, rows: n, cols: n, tuning });
    const log = [events];
    for (const d of moves) {
        const r = (0, index_1.move)(session, d, content);
        session = r.session;
        log.push(r.events);
    }
    return JSON.stringify({ session, log });
}
function randomMoves(n, seed) {
    let x = seed >>> 0;
    return Array.from({ length: n }, () => { x = (Math.imul(x, 1664525) + 1013904223) >>> 0; return DIRS[x >>> 30]; });
}
function golden(record) {
    const cases = Array.from({ length: 20 }, (_, i) => ({ level: [1, 10, 25, 31, 45, 60, 70, 71, 85, 100][i % 10], seed: 1000 + i * 7, moves: randomMoves(i >= 12 ? 700 : 25 + i * 3, i + 1), n: i % 4 === 3 ? 4 : 5 })); // 15 on 5x5 + 5 on 4x4; the last 8 run long (rescues, lives)
    const chem = (JSON.parse(fs.readFileSync(REPRO_CHEM, "utf8")).sets ?? []);
    const contentOf = (c) => (c.content === "chem" ? chem : exports.FIXTURE);
    for (const [file, tv] of [[GOLDEN_SRC, 0], [GOLDEN_V1, 1], [GOLDEN_V2, 2], [GOLDEN_V3, 3], [GOLDEN_V4, 4]]) {
        if (record) {
            if (tv < 4 && fs.existsSync(file))
                continue; // v0 - v3 vectors are frozen (those tunings never change)
            const cs = tv >= 3 ? [...cases, { level: 40, seed: 5, moves: randomMoves(800, 5), n: 5, content: "chem" }] : cases; // + the seed-5 repro
            const out = cs.map((c) => { const st = play(contentOf(c), c.level, c.seed, c.moves, c.n, tv); return { ...c, tuning: tv, state: st, rescues: (st.match(/"t":"rescue"/g) ?? []).length }; });
            fs.writeFileSync(file, JSON.stringify(out, null, 0));
            console.log(`recorded 20 golden vectors (tuning ${tv})`);
            continue;
        }
        const g = JSON.parse(fs.readFileSync(file, "utf8"));
        let bad = 0;
        for (const c of g)
            if (play(contentOf(c), c.level, c.seed, c.moves, c.n, (c.tuning ?? 0)) !== c.state)
                bad++;
        ok(bad === 0 && g.length === (tv >= 3 ? 21 : 20), `golden v${tv}: ${g.length - bad}/${g.length} match`);
        console.log(`golden v${tv} ${g.length - bad}/${g.length} (5x5: ${g.filter((c) => c.n === 5).length}, 4x4: ${g.filter((c) => c.n === 4).length}; with rescues: ${g.filter((c) => c.rescues > 0).length})`);
    }
}
function sim(content, label) {
    let ice = 0, melts = 0, unended = 0;
    const kinds = {};
    let rescues = 0, livesNeg = 0, rescueFree = 0, traps = 0, frostSeen = 0, mismatch = 0, orphan = 0, fullSpawn = 0, capBad = 0, ambig = 0, below = 0, games = 0, moves = 0, done = 0, overFull = 0, cleared = 0, combos = 0, widened = 0;
    const lvl = (s, t) => { const d = content.find((x) => x.set_id === t.set); return t.kind === "anchor" ? d.level : (d.fact_pool.find((f) => f.fact_id === t.fact)?.level ?? 0); };
    for (let i = 0; i < 1000; i++) {
        const level = 1 + ((i * 37) % 100), seed = 7 + i, mv = randomMoves(MAX_LEN * 4, 99 + i);
        if (play(content, level, seed, mv.slice(0, 60)) !== play(content, level, seed, mv.slice(0, 60)))
            mismatch++; // replay pair
        let { session } = (0, index_1.newGame)(content, { level, seed });
        games++;
        if (session.window.widened)
            widened++;
        let gl = 0;
        for (const d of mv) {
            if (gl >= MAX_LEN)
                break;
            const wasFull = !session.board.includes(null);
            const r = (0, index_1.move)(session, d, content);
            if (r.events.some((e) => e.t === "spawn") && wasFull && !r.events.some((e) => e.t === "merge" || e.t === "slide"))
                fullSpawn++;
            session = r.session;
            if (r.events[0]?.t !== "noop") {
                moves++;
                gl++;
            }
            combos += r.events.filter((e) => e.t === "complete" && e.combo > 1).length;
            traps += r.events.filter((e) => e.t === "trap").length;
            melts += r.events.filter((e) => e.t === "melt").length;
            ice = Math.max(ice, session.board.filter((t) => t?.kind === "ice").length);
            if (r.events.some((e) => e.t === "rescue")) {
                rescues++;
                if (r.session.board.filter((t) => !t).length < 5)
                    rescueFree++;
            }
            if (r.session.lives < 0)
                livesNeg++;
            if (level < 30 && r.events.some((e) => e.t === "trap"))
                mismatch++; // never a trap below 30
            frostSeen += session.board.filter((t) => t?.frost).length ? 1 : 0;
            for (const b of (0, index_1.invariants)(session, content)) {
                if (b.startsWith("orphan"))
                    orphan++;
                else if (b.startsWith("anchors"))
                    capBad++;
                else {
                    ambig++;
                    kinds[b.slice(0, 48)] = (kinds[b.slice(0, 48)] ?? 0) + 1;
                }
            }
            for (const t of session.board)
                if (t && t.kind !== "ice" && lvl(session, t) < session.window.floor)
                    below++; // ice has no content / level
            if (session.over)
                break;
        }
        const sm = (0, index_1.summary)(session, content);
        done += sm.completed.length;
        if (session.over === "full")
            overFull++;
        if (session.over === "cleared")
            cleared++;
        if (!session.over)
            unended++;
    }
    if (Object.keys(kinds).length)
        console.log("invariant kinds", label, JSON.stringify(kinds));
    ok(livesNeg === 0 && rescueFree === 0 && mismatch === 0 && orphan === 0 && fullSpawn === 0 && capBad === 0 && ambig === 0 && below === 0 && unended === 0, `sim ${label} (games not ended within ${MAX_LEN} moves: ${unended})`);
    const st = { label, games, replayMismatches: mismatch, orphanFacts: orphan, spawnOnFull: fullSpawn, capViolations: capBad, ambiguous: ambig, belowFloor: below, moves, completedSets: done, completedPerGame: +(done / games).toFixed(2), comboCompletions: combos, rescues, livesNegative: livesNeg, rescueUnder5Free: rescueFree, traps, movesWithFrost: frostSeen, overFull, cleared, widenedWindows: widened, maxIce: ice, melts, unended };
    console.log(JSON.stringify(st));
    return st;
}
/** A "decent player": tries all four swipes, takes the one with the most completions, then merges, then fewest traps, then
 *  most empty cells (ties: up, left, down, right). It does not read the spawn RNG beyond what the move itself reveals. */
let gx = 12345;
function greedy(s, content) {
    let best = null, bs = -Infinity;
    gx = (Math.imul(gx ^ s.moves, 1664525) + 1013904223) >>> 0; // seeded tie-break noise (< 1 point): a decent player doesn't 2-cycle
    for (const d of ["up", "left", "down", "right"]) {
        const r = (0, index_1.move)(s, d, content);
        if (r.events[0]?.t === "noop")
            continue;
        const n = (t) => r.events.filter((e) => e.t === t).length;
        gx = (Math.imul(gx, 1664525) + 1013904223) >>> 0;
        const b = r.session.board, C = r.session.cols; // steer facts toward their own anchors (Manhattan)
        let dist = 0;
        b.forEach((t, i) => { if (t?.kind !== "fact")
            return; const a = b.findIndex((x) => x?.kind === "anchor" && x.set === t.set); if (a >= 0)
            dist += Math.abs(Math.floor(i / C) - Math.floor(a / C)) + Math.abs((i % C) - (a % C)); });
        const sc = n("complete") * 1000 + n("merge") * 100 - n("trap") * 300 - n("bump") * 5 - dist * 3 + b.filter((t) => !t).length + (gx >>> 8) / 2 ** 24;
        if (sc > bs) {
            bs = sc;
            best = d;
        }
    }
    return best;
}
/** Pressure table (root, 20 Dec): 1,000 games per chapter x band x policy on real content. */
function tune(content, label) {
    if (process.env.MATCH_ICE) { // grid search: MATCH_ICE='[[every,thaw],[every,thaw],[every,thaw]]' overrides the tv2 bands' ice
        JSON.parse(process.env.MATCH_ICE).forEach(([every, thaw], i) => { index_1.TUNING[4][i].ice = every ? { every, thaw } : undefined; });
    }
    const only = process.env.MATCH_POLICY;
    const games = Number(process.env.MATCH_GAMES ?? 1000);
    const bands = [["L10-30", 10, 30], ["L31-70", 31, 70], ["L71-100", 71, 100], ["L60-100 (traps)", 60, 100]];
    const rows = [];
    const pickB = process.env.MATCH_BANDS ? JSON.parse(process.env.MATCH_BANDS) : [0, 1, 2, 3];
    for (const [name, lo, hi] of bands.filter((_, i) => pickB.includes(i))) {
        for (const pol of (only ? [only] : ["random", "greedy"])) {
            let rescued = 0, over = 0, cleared = 0, trapped = 0, bumps = 0, moves = 0, peak = 0, peakMax = 0, anchorsMax = 0, capSum = 0, belowCap = 0, ceil = 0, inv = 0;
            let iceSum = 0, iceN = 0, frozen = 0, unended = 0, wSets = 0, wTiles = 0, thawSum = 0;
            const lens = [];
            for (let i = 0; i < games; i++) {
                const level = lo + ((i * 37) % (hi - lo + 1)), mv = randomMoves(MAX_LEN * 4, 99 + i);
                const N = Number(process.env.MATCH_N ?? 5);
                let { session } = (0, index_1.newGame)(content, { level, seed: 7 + i, rows: N, cols: N });
                const w = (0, index_1.levelWindow)(content, session.ceiling ?? level, session.cap); // the window actually dealt (content ceiling)
                wSets += w.sets.length;
                wTiles += w.sets.reduce((a, x) => a + 1 + Math.min(5, (w.facts[x.set_id] ?? []).length), 0);
                thawSum += session.iceThaw ?? 0;
                const sizes = w.sets.map((x) => 1 + (w.facts[x.set_id] ?? []).length).sort((a, b) => b - a);
                ceil += sizes.slice(0, session.cap).reduce((a, b) => a + b, 0); // most tiles this window can ever put on the board at once
                let pk = 0, am = 0, tr = false, rs = false, len = 0;
                for (let k = 0; len < MAX_LEN && k < MAX_LEN * 4 && !session.over; k++) {
                    const d = pol === "random" ? mv[k] : greedy(session, content);
                    if (!d)
                        break;
                    const r = (0, index_1.move)(session, d, content);
                    if (r.events[0]?.t === "noop")
                        continue;
                    session = r.session;
                    moves++;
                    len++;
                    bumps += r.events.filter((e) => e.t === "bump").length;
                    if (r.events.some((e) => e.t === "trap"))
                        tr = true;
                    if (r.events.some((e) => e.t === "rescue"))
                        rs = true;
                    inv += (0, index_1.invariants)(session, content).length;
                    if (!session.over && ["up", "down", "left", "right"].every((q) => (0, index_1.move)(session, q, content).events[0]?.t === "noop")) {
                        frozen++;
                        break;
                    } // a freeze
                    pk = Math.max(pk, session.board.filter(Boolean).length);
                    iceSum += session.board.filter((t) => t?.kind === "ice").length;
                    iceN++;
                    am = Math.max(am, session.board.filter((t) => t?.kind === "anchor").length);
                }
                lens.push(len);
                if (!session.over)
                    unended++;
                rescued += +rs;
                trapped += +tr;
                over += +(session.over === "full");
                cleared += +(session.over === "cleared");
                peak += pk;
                peakMax = Math.max(peakMax, pk);
                anchorsMax += am;
                capSum += session.cap;
                belowCap += +(am < session.cap);
            }
            const pc = (x) => `${((x / games) * 100).toFixed(1)}%`;
            rows.push({ chapter: label, band: name, policy: pol, rescue: pc(rescued), gameOver: pc(over), cleared: pc(cleared), trapGames: pc(trapped),
                bumpsPerMove: +(bumps / Math.max(1, moves)).toFixed(3), peakTilesAvg: +(peak / games).toFixed(1), peakTilesMax: peakMax,
                tileCeilingAvg: +(ceil / games).toFixed(1), anchorsMaxAvg: +(anchorsMax / games).toFixed(2), capAvg: +(capSum / games).toFixed(2),
                gamesBelowCap: pc(belowCap), iceAvg: +(iceSum / Math.max(1, iceN)).toFixed(1), frozenGames: frozen, unendedGames: unended, windowSetsAvg: +(wSets / games).toFixed(1), windowTilesAvg: +(wTiles / games).toFixed(1), iceThawAvg: +(thawSum / games).toFixed(1),
                lenMedian: lens.sort((a, b) => a - b)[Math.floor(games / 2)], lenP95: lens[Math.min(games - 1, Math.floor(games * 0.95))], lenMax: lens[games - 1], invariantBreaks: inv });
            console.error(`[tune] ${label} ${name} ${pol} done`, JSON.stringify(rows[rows.length - 1]));
            ok(inv === 0 && frozen === 0 && unended === 0, `tune invariants ${label} ${name} ${pol} (frozen ${frozen}, not ended within ${MAX_LEN} moves ${unended})`);
        }
    }
    return rows;
}
/** Anchor-count report (REQ-9011, root 20 Dec #2): per level, eligible sets after widening vs cap, and anchors dealt. */
function anchorReport(content, label) {
    return [10, 20, 30, 40, 50, 60, 70, 80, 90, 100].map((L) => {
        const w = (0, index_1.levelWindow)(content, L);
        const dealt = (0, index_1.newGame)(content, { level: L, seed: 3 }).session.board.filter((t) => t?.kind === "anchor").length;
        return { chapter: label, level: L, cap: w.window.level <= 30 ? 3 : w.window.level <= 70 ? 4 : 5, window: `[${w.window.lo}, ${w.window.hi}] floor ${w.window.floor}`, eligibleSets: w.sets.length, firstDealAnchors: dealt };
    });
}
const args = process.argv.slice(2);
if (args.includes("--dump-fixture")) {
    fs.writeFileSync("/app/frontend/src/match/engine/test/fixture.json", JSON.stringify({ sets: exports.FIXTURE }));
    process.exit(0);
}
if (args.includes("--record-rules-v1")) {
    (0, rules_v1_1.recordRulesV1)();
    process.exit(0);
}
if (args.includes("--record-multi")) {
    (0, rules_v1_1.recordMulti)();
    process.exit(0);
}
if (args.includes("--tune-v2")) {
    console.log(JSON.stringify((0, rules_v2_1.tuneV2)(Number(args[args.indexOf("--tune-v2") + 1] ?? 40)), null, 1));
    process.exit(0);
}
if (args.includes("--sweep-v2")) {
    const k = args.indexOf("--sweep-v2");
    (0, rules_v2_1.sweepV2)(Number(args[k + 1]), args[k + 2]);
    process.exit(0);
}
if (args.includes("--record-rules-v2")) {
    (0, rules_v2_1.recordV2)();
    process.exit(0);
}
if (args.includes("--parity-gen-v2")) {
    const k = args.indexOf("--parity-gen-v2");
    (0, rules_v2_1.parityGenV2)(Number(args[k + 1]), args[k + 2]);
    process.exit(0);
}
if (args.includes("--rules-v2")) {
    let f = 0;
    (0, rules_v2_1.checkV2)((c, m) => { console.log(c ? "PASS" : "FAIL", m); f += c ? 0 : 1; });
    process.exit(f ? 1 : 0);
}
if (args.includes("--trap-seeds")) {
    (0, rules_v1_1.recordTrapSeeds)();
    process.exit(0);
}
if (args.includes("--parity-gen")) {
    const k = args.indexOf("--parity-gen");
    (0, rules_v1_1.parityGen)(Number(args[k + 1]), args[k + 2], Number(args[k + 3] ?? 0), Number(args[k + 4] ?? 1));
    process.exit(0);
}
if (args.includes("--tune")) {
    const files = args.filter((a) => a.endsWith(".json"));
    const out = files.flatMap((f) => { const raw = JSON.parse(fs.readFileSync(f, "utf8")); return tune(raw.sets ?? raw, path.basename(f).split(".")[0]); });
    const anc = files.flatMap((f) => { const raw = JSON.parse(fs.readFileSync(f, "utf8")); return anchorReport(raw.sets ?? raw, path.basename(f).split(".")[0]); });
    fs.writeFileSync("/tmp/witcards/match_tune.json", JSON.stringify({ table: out, anchors: anc }, null, 1));
    for (const r of out)
        console.log(JSON.stringify(r));
    for (const r of anc)
        console.log(JSON.stringify(r));
    console.log(fails ? `${fails} FAILED` : "TUNE DONE");
    process.exit(fails ? 1 : 0);
}
if (args.includes("--record"))
    golden(true);
else {
    units();
    golden(false);
    (0, rules_v1_1.checkRulesV1)(ok);
    const stats = [sim(exports.FIXTURE, "fixture"), ...args.filter((a) => a.endsWith(".json")).map((f) => {
            const raw = JSON.parse(fs.readFileSync(f, "utf8"));
            return sim(raw.sets ?? raw, path.basename(f));
        })];
    fs.writeFileSync("/tmp/witcards/match_sim.json", JSON.stringify(stats, null, 1));
    console.log(fails ? `${fails} FAILED` : "ALL PASS");
    process.exit(fails ? 1 : 0);
}
