"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.deckContent = exports.timeLimitMs = exports.TIME_BONUS_PER_S = exports.HINT_COST = exports.MIN_DELTA_MS = exports.TIMEOUT_EXTEND_MS = exports.TUNING_V2 = exports.RULES_V2 = void 0;
exports.makeRoundConfig = makeRoundConfig;
exports.startRound = startRound;
exports.tick = tick;
exports.step = step;
exports.finishRound = finishRound;
exports.replayRound = replayRound;
// Phase 94c (owner 21 Dec): Match rules 2.0.0 - timed rounds. A round is a finite deck (the server's deck_set_ids: cap sets, all
// their facts up to 5), a clock of 29 + L seconds (a time-out = -1 life and +15 s), 1 undo (Z) and 1 hint (H), stars and a time
// bonus on clear. Pure TS; the board engine is the 1.0.x engine at tuning 6. Python port: backend/features/match/engine/v2.py.
const engine_1 = require("./engine");
const v1_1 = require("./v1");
exports.RULES_V2 = "2.0.0";
exports.TUNING_V2 = 6;
exports.TIMEOUT_EXTEND_MS = 15000, exports.MIN_DELTA_MS = 80, exports.HINT_COST = 10, exports.TIME_BONUS_PER_S = 2;
const timeLimitMs = (level) => (29 + Math.max(1, Math.min(100, Math.round(level)))) * 1000;
exports.timeLimitMs = timeLimitMs;
const L2D = { U: "up", D: "down", L: "left", R: "right" };
function makeRoundConfig(p) {
    const level = Math.max(1, Math.min(100, Math.round(p.level)));
    return { rules_version: exports.RULES_V2, tuning: exports.TUNING_V2, rows: 5, cols: 5, lives: 5, seed: p.seed >>> 0, level, chapter_id: p.chapter_id,
        ...(p.content_hash ? { content_hash: p.content_hash } : {}),
        ...(p.chapter_ids && p.chapter_ids.length > 1 ? { chapter_ids: [...p.chapter_ids].sort(), excluded_set_ids: [...(p.excluded_set_ids ?? [])].sort() } : {}),
        deck_set_ids: [...p.deck_set_ids].sort(), round_no: p.round_no, time_limit_s: 29 + level };
}
function check(c) {
    if (c.rules_version !== exports.RULES_V2)
        throw new v1_1.MatchError("rules_version_mismatch", `log rules ${c.rules_version}, rounds play ${exports.RULES_V2}`);
    if (c.tuning !== exports.TUNING_V2 || c.time_limit_s !== 29 + c.level || !Array.isArray(c.deck_set_ids) || !c.deck_set_ids.length)
        throw new v1_1.MatchError("bad_config", "bad 2.0.0 config");
    if (!(c.rows >= 3 && c.rows <= 8 && c.cols >= 3 && c.cols <= 8 && c.lives >= 1 && c.lives <= 9 && c.level >= 1 && c.level <= 100))
        throw new v1_1.MatchError("bad_config", "config out of range");
}
/** The round's content: the deck's sets, in deck (sorted) order. */
const deckContent = (c, content) => { const by = new Map(content.map((x) => [x.set_id, x])); return c.deck_set_ids.map((id) => by.get(id)).filter(Boolean); };
exports.deckContent = deckContent;
function tiles(s) {
    const total = Object.values(s.facts).reduce((n, f) => n + f.length, 0);
    const done = s.completed.reduce((n, c) => n + (s.facts[c.set] ?? []).length, 0) + s.board.reduce((n, t) => n + (t?.kind === "anchor" ? (t.absorbed ?? []).length : 0), 0);
    return [total, total - done];
}
function settle(r) {
    const [tot, left] = tiles(r.session);
    const out = { ...r, tilesTotal: tot, tilesLeft: left };
    if (!out.over && r.session.over === "cleared")
        out.over = "cleared";
    if (!out.over && (r.session.over === "full" || r.session.lives <= 0))
        out.over = "lives";
    let bonus = 0, stars = 0;
    if (out.over === "cleared") {
        const leftMs = Math.max(0, out.limitMs - out.elapsedMs);
        bonus = exports.TIME_BONUS_PER_S * Math.floor(leftMs / 1000);
        const lost = out.lives0 - r.session.lives;
        stars = lost === 0 && leftMs * 2 >= out.baseMs ? 3 : lost <= 1 ? 2 : 1;
    }
    out.timeBonus = bonus;
    out.stars = stars;
    out.score = Math.max(0, r.session.score - (r.hintLeft ? 0 : exports.HINT_COST)) + bonus;
    return out;
}
function startRound(config, content) {
    check(config);
    const { session, events } = (0, engine_1.newGame)((0, exports.deckContent)(config, content), { level: config.level, seed: config.seed, rows: config.rows, cols: config.cols, tuning: exports.TUNING_V2, lives: config.lives });
    const base = config.time_limit_s * 1000;
    const r = settle({ session, prev: null, undoable: false, elapsedMs: 0, baseMs: base, limitMs: base, timeouts: 0, lives0: config.lives, undoLeft: 1, hintLeft: 1,
        tilesTotal: 0, tilesLeft: 0, over: false, stars: 0, timeBonus: 0, score: 0 });
    return { round: r, events: [...events, ...(r.over ? [{ t: "round", over: r.over }] : [])] };
}
/** The clock only: every time-out the elapsed time has crossed fires (-1 life, +15 s each); 0 lives ends the round. */
function clock(r0, ms, events) {
    let r = { ...r0, elapsedMs: r0.elapsedMs + ms };
    while (!r.over && r.elapsedMs >= r.limitMs) {
        const session = { ...r.session, lives: r.session.lives - 1 };
        r = { ...r, session, limitMs: r.limitMs + exports.TIMEOUT_EXTEND_MS, timeouts: r.timeouts + 1, undoable: false, prev: null };
        events.push({ t: "timeout", lives: session.lives, limitMs: r.limitMs });
        if (session.lives <= 0) {
            r = settle({ ...r, over: "lives" });
            events.push({ t: "round", over: "lives" });
        }
    }
    return r;
}
function tick(round, ms) {
    if (round.over)
        return { round, events: [] };
    const events = [];
    return { round: settle(clock(round, ms, events)), events };
}
/** One logged entry after `ms` milliseconds: due time-outs first, then the swipe / undo / hint. */
function step(round, entry, ms, content) {
    if (round.over)
        throw new v1_1.MatchError("bad_moves", "entry after the round ended");
    const events = [];
    let r = clock(round, ms, events);
    if (r.over)
        return { round: r, events };
    if (entry === "Z") {
        const ok = r.undoLeft === 1 && r.undoable && !!r.prev;
        events.push({ t: "undo", ok });
        if (ok)
            r = { ...r, session: r.prev, prev: null, undoable: false, undoLeft: 0 };
    }
    else if (entry === "H") {
        const hit = r.hintLeft ? hintPair(r.session) : null;
        events.push(hit ? { t: "hint", ok: true, fact: hit[0], anchor: hit[1] } : { t: "hint", ok: false });
        if (hit)
            r = { ...r, hintLeft: 0 };
    }
    else {
        const d = L2D[entry];
        if (!d)
            throw new v1_1.MatchError("bad_moves", `bad entry ${entry}`);
        const res = (0, engine_1.move)(r.session, d, content);
        events.push(...res.events);
        if (res.session !== r.session) {
            const risky = res.events.some((e) => e.t === "trap" || e.t === "rescue") || res.session.lives < r.session.lives;
            r = { ...r, prev: risky ? null : r.session, undoable: !risky, session: res.session };
        }
    }
    const out = settle(r);
    if (out.over && !round.over)
        events.push({ t: "round", over: out.over });
    return { round: out, events };
}
function hintPair(s) {
    const anchors = new Map();
    s.board.forEach((t) => { if (t?.kind === "anchor")
        anchors.set(t.set, t.id); });
    for (const t of s.board)
        if (t?.kind === "fact" && !t.frost && anchors.has(t.set))
            return [t.id, anchors.get(t.set)];
    return null;
}
/** Close the clock at the round's end (clear, fail or quit): the tail can still fire time-outs. */
function finishRound(round, tailMs) {
    return tick(round, tailMs);
}
/** Exact replay of a round log; the client's time-out indices must equal the recomputed crossings (bad_timer otherwise). */
function replayRound(log, content) {
    if (log.rules_version !== exports.RULES_V2 || log.config?.rules_version !== exports.RULES_V2)
        throw new v1_1.MatchError("rules_version_mismatch", `log rules ${log.rules_version}, rounds play ${exports.RULES_V2}`);
    if (!Array.isArray(log.ms) || log.ms.length !== log.moves.length)
        throw new v1_1.MatchError("bad_moves", "one ms delta per entry");
    if (log.ms.some((m) => !Number.isInteger(m) || m < exports.MIN_DELTA_MS) || !Number.isInteger(log.tail_ms) || log.tail_ms < 0)
        throw new v1_1.MatchError("bad_timer", `deltas must be integers >= ${exports.MIN_DELTA_MS} ms`);
    const c = (0, exports.deckContent)(log.config, content);
    let { round, events } = startRound(log.config, content);
    const all = [events], tos = [];
    [...log.moves].forEach((ch, i) => {
        const res = step(round, ch, log.ms[i], c);
        res.events.forEach((e) => { if (e.t === "timeout")
            tos.push(i); });
        round = res.round;
        all.push(res.events);
    });
    const fin = finishRound(round, log.tail_ms);
    fin.events.forEach((e) => { if (e.t === "timeout")
        tos.push(log.moves.length); });
    round = fin.round;
    all.push(fin.events);
    if (round.elapsedMs > round.limitMs)
        throw new v1_1.MatchError("bad_timer", "elapsed beyond the limit and its extensions");
    if (tos.length !== (log.timeouts ?? []).length || tos.some((x, i) => x !== log.timeouts[i]))
        throw new v1_1.MatchError("bad_timer", `time-outs ${JSON.stringify(log.timeouts)} != crossings ${JSON.stringify(tos)}`);
    return { round, events: all, timeouts: tos };
}
