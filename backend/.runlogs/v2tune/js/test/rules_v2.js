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
exports.SIM_MS = exports.GOLDEN_RULES_V2 = void 0;
exports.contents = contents;
exports.simDeck = simDeck;
exports.simRound = simRound;
exports.tuneV2 = tuneV2;
exports.sweepV2 = sweepV2;
exports.recordV2 = recordV2;
exports.checkV2 = checkV2;
exports.parityGenV2 = parityGenV2;
// Phase 94c (owner 21 Dec): rules 2.0.0 (timed rounds) - greedy-sim tuning, golden vectors, TS<->Python parity (dev tooling only).
//   --tune-v2 N            N greedy rounds per band level per frozen content: clear rate, median elapsed / limit, invariants
//   --record-rules-v2      write golden_rules_v2.json (never overwrites); --rules-v2 replays every vector (exact)
//   --parity-gen-v2 N out  N random rounds per content -> JSONL {content, log, round_sha, events_sha}
const crypto_1 = require("crypto");
const fs = __importStar(require("fs"));
const engine_1 = require("../engine");
const index_1 = require("../index");
const rng_1 = require("../rng");
const v2_1 = require("../v2");
const DIR = "/app/frontend/src/match/engine/test";
exports.GOLDEN_RULES_V2 = `${DIR}/golden_rules_v2.json`;
const sha = (s) => (0, crypto_1.createHash)("sha256").update(s, "utf8").digest("hex");
const sets = (f) => JSON.parse(fs.readFileSync(`${DIR}/${f}`, "utf8")).sets;
function contents() {
    const out = { phy: sets("repro_phy.json"), chem: sets("repro_chem.json") };
    const M = JSON.parse(fs.readFileSync(`${DIR}/repro_multi.json`, "utf8"));
    for (const [k, c] of Object.entries(M.configs))
        out[k] = (0, index_1.mergeContent)(c.chapter_ids.map((ch) => ({ chapter: ch, sets: M.chapters[ch] })), c.excluded_set_ids);
    return out;
}
exports.SIM_MS = 1500;
const THINK = Number(process.env.V2_THINK || 0);
let SWIPE = Number(process.env.V2_SWIPE || 1500); // honest model 1.5 s/swipe (jitter +-400 ms); sensitivity runs use 2000 // tuning probe only: a fixed think time // the greedy sim's think time per entry (1100-1899 ms, mean ~1.5 s)
/** A deterministic deck like the server's rotation: the level window's sets, rotated by round_no, cap of them. */
function simDeck(content, level, roundNo) {
    const ids = (0, index_1.levelWindow)(content, Math.min(level, (0, index_1.contentCeiling)(content)), (0, index_1.capFor)(level)).sets.map((s) => s.set_id).sort(); // the highest window that can deal (as the server)
    const cap = (0, index_1.capFor)(level), k = ids.length ? (roundNo * cap) % ids.length : 0;
    return [...ids.slice(k), ...ids.slice(0, k)].slice(0, cap);
}
function greedy(s, content) {
    let best = null, bs = -Infinity;
    for (const d of ["up", "left", "down", "right"]) {
        const r = (0, index_1.move)(s, d, content);
        if (r.session === s)
            continue;
        const v = (r.session.completed.length - s.completed.length) * 100 + (r.session.score - s.score) - r.events.reduce((n, e) => n + (e.t === "trap" || e.t === "rescue" ? 50 : 0), 0) - r.session.board.filter(Boolean).length;
        if (v > bs) {
            bs = v;
            best = d;
        }
    }
    return best;
}
/** The W1 routing greedy (features/match/sim.py): completions, merges, traps, the facts' distance to their anchors, free cells, and a
 *  seeded tie-break - a player who routes facts toward their anchors instead of oscillating on a static score. */
function route(s, content, rnd) {
    let best = null, bs = -Infinity;
    for (const d of ["up", "left", "down", "right"]) {
        const r = (0, index_1.move)(s, d, content);
        if (r.session === s)
            continue;
        const c = (t) => r.events.filter((e) => e.t === t).length, b = r.session.board, C = r.session.cols;
        let dist = 0;
        b.forEach((t, i) => { if (t && t.kind === "fact") {
            const a = b.findIndex((x) => !!x && x.kind === "anchor" && x.set === t.set);
            if (a >= 0)
                dist += Math.abs(Math.floor(i / C) - Math.floor(a / C)) + Math.abs((i % C) - (a % C));
        } });
        const v = c("complete") * 1000 + c("merge") * 100 - c("trap") * 300 - c("rescue") * 300 - dist * 3 + b.filter((t) => !t).length + rnd(1000) / 200;
        if (v > bs) {
            bs = v;
            best = d;
        }
    }
    return best;
}
const POLICY = (process.env.V2_POLICY || "greedy");
const D2L = { up: "U", down: "D", left: "L", right: "R" };
/** One simulated round: greedy swipes, ~1.5 s each (seeded jitter), an optional hint / undo, a short tail. */
function simRound(content, key, level, seed, roundNo, mode = "greedy", checkEvery = false) {
    const config = (0, v2_1.makeRoundConfig)({ seed, level, chapter_id: key, deck_set_ids: simDeck(content, level, roundNo), round_no: roundNo });
    let { round } = (0, v2_1.startRound)(config, content);
    let rng = (0, index_1.seedState)(seed ^ 0x9e3779b9);
    const rnd = (n) => { const [v, st] = (0, rng_1.pick)(rng, n); rng = st; return v; };
    let moves = "", hinted = false, undid = false;
    const ms = [], timeouts = [];
    const all = [];
    let inv = checkEvery ? (0, index_1.invariants)(round.session, content).length : 0; // the opening deal too
    for (let i = 0; i < 400 && !round.over; i++) {
        let e;
        if (!hinted && i === 3 && seed % 3 === 0) {
            e = "H";
            hinted = true;
        }
        else if (!undid && i === 6 && seed % 4 === 0) {
            e = "Z";
            undid = true;
        }
        else {
            const d = mode === "greedy" ? greedy(round.session, content) : mode === "route" ? route(round.session, content, rnd) : ["up", "down", "left", "right"][rnd(4)];
            e = d ? D2L[d] : "U";
        }
        const t = THINK ? THINK : SWIPE - 400 + rnd(800) + (seed % 7 === 0 && i === 10 ? 40000 : 0); // some rounds idle once (a time-out)
        const r = (0, v2_1.step)(round, e, t, content);
        r.events.forEach((x) => { if (x.t === "timeout")
            timeouts.push(i); });
        moves += e;
        ms.push(t);
        round = r.round;
        all.push(r.events);
        if (checkEvery)
            inv += (0, index_1.invariants)(round.session, content).length;
    }
    const tail = round.over ? 0 : 500;
    const f = (0, v2_1.finishRound)(round, tail);
    f.events.forEach((x) => { if (x.t === "timeout")
        timeouts.push(moves.length); });
    round = f.round;
    const log = { rules_version: "2.0.0", config, moves, ms, tail_ms: tail, timeouts };
    return { log, round, inv };
}
const med = (a) => { const b = [...a].sort((x, y) => x - y); return b.length ? +b[Math.floor(b.length / 2)].toFixed(3) : null; };
/** Greedy-sim tuning: clear rate, median elapsed / base limit of CLEARED rounds, opening fill, deck size, invariants (every step). */
function tuneV2(n, probe = process.env.V2_PROBE ? JSON.parse(process.env.V2_PROBE) : {}) {
    const C = contents(), out = {};
    const ice0 = engine_1.TUNING[6].map((b) => ({ ...b.ice })), tv0 = { ...engine_1.TV6 }, sw0 = SWIPE;
    if (process.env.V2_ICE)
        probe.ice = JSON.parse(process.env.V2_ICE);
    (probe.ice ?? []).forEach((ice, i) => { engine_1.TUNING[6][i].ice = { ...ice }; });
    Object.assign(engine_1.TV6, probe.tv6 ?? {});
    SWIPE = probe.swipe ?? SWIPE;
    for (const band of [[10, 20, 30], [40, 55, 70], [80, 90, 100]]) {
        let clr = 0, tot = 0, bad = 0, frozen = 0, clrTo = 0, failTo = 0, failRes = 0;
        const frac = [], fill = [], deck = [], moves = [];
        for (const key of Object.keys(C))
            for (const L of band)
                for (let seed = 1 + (probe.seed0 ?? 0); seed <= n + (probe.seed0 ?? 0); seed++) {
                    const { log, inv } = simRound(C[key], key, L, seed * 7919 + L, seed, probe.policy ?? POLICY, true);
                    const { round, events } = (0, v2_1.replayRound)(log, C[key]);
                    const s0 = (0, v2_1.startRound)(log.config, C[key]).round.session;
                    fill.push(s0.board.filter(Boolean).length / s0.board.length);
                    deck.push(Object.values(s0.facts).reduce((k, f) => k + f.length, 0));
                    tot++;
                    clr += round.over === "cleared" ? 1 : 0;
                    if (round.over === "cleared") {
                        frac.push(round.elapsedMs / round.baseMs);
                        moves.push(round.session.moves);
                        clrTo += round.timeouts ? 1 : 0;
                    }
                    else {
                        failTo += round.timeouts;
                        failRes += round.session.rescues.length;
                    }
                    bad += inv || (0, index_1.invariants)(round.session, C[key]).length ? 1 : 0;
                    void events;
                    frozen += round.over ? 0 : 1;
                }
        out[`L${band[0]}-${band[2]}`] = { rounds: tot, clear_rate: +(clr / tot).toFixed(3), median_cleared_elapsed_of_limit: med(frac), open_fill_median: med(fill), open_fill_min: +Math.min(...fill).toFixed(2), open_fill_max: +Math.max(...fill).toFixed(2), deck_facts_median: med(deck), cleared_moves_median: med(moves), cleared_with_timeout: +(clrTo / Math.max(1, clr)).toFixed(2), fail_timeouts_mean: +(failTo / Math.max(1, tot - clr)).toFixed(2), fail_rescues_mean: +(failRes / Math.max(1, tot - clr)).toFixed(2), invariant_fail: bad, unfinished: frozen };
    }
    engine_1.TUNING[6].forEach((b, i) => { b.ice = ice0[i]; });
    Object.assign(engine_1.TV6, tv0);
    SWIPE = sw0;
    return out;
}
/** --sweep-v2 N file.json: a list of probes, one line of results each. */
function sweepV2(n, file) {
    for (const p of JSON.parse(fs.readFileSync(file, "utf8")))
        console.log(JSON.stringify({ probe: p, res: tuneV2(n, p) }));
}
const dig = (round, events) => ({ round_sha: sha((0, index_1.canon)(round)), events_sha: sha((0, index_1.canon)(events)), score: round.score, stars: round.stars, over: round.over });
const flat = (ev) => ev.flat();
const CATS = {
    clear_3star: (_l, r) => r.stars === 3, clear_2star: (_l, r) => r.stars === 2, clear_1star: (_l, r) => r.stars === 1,
    fail_lives: (_l, r) => r.over === "lives", timeout: (l) => l.timeouts.length > 0, tail_timeout: (l) => l.timeouts.includes(l.moves.length),
    undo_ok: (_l, _r, e) => flat(e).some((x) => x.t === "undo" && x.ok), undo_refused: (_l, _r, e) => flat(e).some((x) => x.t === "undo" && !x.ok),
    hint_ok: (_l, _r, e) => flat(e).some((x) => x.t === "hint" && x.ok), trap: (_l, _r, e) => flat(e).some((x) => x.t === "trap"),
    unfinished: (_l, r) => !r.over,
};
function recordV2() {
    if (fs.existsSync(exports.GOLDEN_RULES_V2)) {
        console.log("golden_rules_v2.json exists - not overwritten");
        return;
    }
    const C = contents(), out = [], cnt = {};
    for (const key of Object.keys(C))
        for (const L of [5, 20, 31, 45, 60, 75, 90, 100])
            for (let seed = 1; seed <= 40; seed++) {
                for (const mode of ["greedy", "random"]) {
                    const { log } = simRound(C[key], key, L, seed * 104729 + L, seed % 5, mode);
                    const { round, events } = (0, v2_1.replayRound)(log, C[key]);
                    for (const [cat, f] of Object.entries(CATS))
                        if ((cnt[cat] ?? 0) < 12 && f(log, round, events)) {
                            cnt[cat] = (cnt[cat] ?? 0) + 1;
                            out.push({ cat, content: key, log, ...dig(round, events) });
                            break;
                        }
                }
            }
    fs.writeFileSync(exports.GOLDEN_RULES_V2, JSON.stringify(out));
    console.log("golden_rules_v2:", out.length, JSON.stringify(cnt));
}
function checkV2(ok) {
    const C = contents(), g = JSON.parse(fs.readFileSync(exports.GOLDEN_RULES_V2, "utf8"));
    let bad = 0;
    for (const v of g) {
        const { round, events } = (0, v2_1.replayRound)(v.log, C[v.content]);
        const d = dig(round, events);
        if (d.round_sha !== v.round_sha || d.events_sha !== v.events_sha)
            bad++;
    }
    ok(bad === 0, `rules 2.0.0 goldens ${g.length - bad}/${g.length} (${new Set(g.map((v) => v.cat)).size} categories)`);
    // a tampered timer is refused
    const v = g.find((x) => x.log.moves.length > 3);
    const bad80 = { ...v.log, ms: v.log.ms.map((m, i) => (i === 1 ? 79 : m)) };
    let code = "";
    try {
        (0, v2_1.replayRound)(bad80, C[v.content]);
    }
    catch (e) {
        code = e.code;
    }
    ok(code === "bad_timer", "a delta under 80 ms -> bad_timer");
    const wrongTo = { ...v.log, timeouts: [...v.log.timeouts, 0] };
    code = "";
    try {
        (0, v2_1.replayRound)(wrongTo, C[v.content]);
    }
    catch (e) {
        code = e.code;
    }
    ok(code === "bad_timer", "time-outs not at the crossings -> bad_timer");
}
function parityGenV2(n, file) {
    const C = contents(), lines = [];
    for (const key of Object.keys(C))
        for (let i = 1; i <= n; i++) {
            const L = 1 + ((i * 37) % 100);
            const { log } = simRound(C[key], key, L, i * 2654435761, i % 7, i % 2 ? "random" : "greedy");
            const { round, events } = (0, v2_1.replayRound)(log, C[key]);
            lines.push(JSON.stringify({ content: key, log, ...dig(round, events) }));
        }
    fs.writeFileSync(file, lines.join("\n") + "\n");
    console.log("parity-gen-v2", lines.length, file);
}
