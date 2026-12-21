"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.bandFor = exports.TUNING_VERSION = exports.tv6Budget = exports.tv6PerSet = exports.TV6 = exports.TV6_ICE = exports.TRAPS_FROM_V5 = exports.ESC = exports.ICE_SCALE = exports.TUNING = exports.capFor = exports.MAX_DRAW = exports.RESCUE_FREE = exports.LIVES = exports.SCORE = void 0;
exports.drawFacts = drawFacts;
exports.levelWindow = levelWindow;
exports.deckWindow = deckWindow;
exports.contentCeiling = contentCeiling;
exports.newGame = newGame;
exports.move = move;
exports.forceStuck = forceStuck;
exports.summary = summary;
exports.invariants = invariants;
// Phase 90 (REQ-9001..9016): the Match rules engine v0 - see docs/match/RULES.md. Pure and deterministic:
// newGame(content, opts) and move(session, dir) never mutate their input and depend only on (seed, content, moves).
const rng_1 = require("./rng");
/** Score v0 (PLAN.md §2): a splash of n tiles scores splash[n] x combo (x1.5 per extra fact in one move) x (1 + L/100);
 *  a trap costs 20. Streak comes later. */
exports.SCORE = { splash: [0, 0, 10, 30, 60, 100, 150], comboStep: 0.5, trap: -20, frostMoves: 3, trapsFrom: 30 };
exports.LIVES = 5, exports.RESCUE_FREE = 5; // REQ-9013a-c: 5 lives; a rescue leaves >= 5 free cells
exports.MAX_DRAW = 5; // REQ-9039: a game draws at most 5 facts per anchor
const minFacts = (d) => (d.kind === "question" ? 1 : 2);
/** REQ-9039: the facts this game uses for one set - nearest to L inside [lo, hi], never below the floor. */
function drawFacts(d, L, floor, lo, hi, max = exports.MAX_DRAW) {
    const ok = d.fact_pool.filter((f) => f.level >= floor);
    const win = ok.filter((f) => f.level >= lo && f.level <= hi);
    const base = win.length >= minFacts(d) ? win : ok; // a thin pool: anything at or above the floor
    return [...base].sort((a, b) => Math.abs(a.level - L) - Math.abs(b.level - L) || a.level - b.level || (a.fact_id < b.fact_id ? -1 : a.fact_id > b.fact_id ? 1 : 0))
        .slice(0, max).map((f) => f.fact_id);
}
const capFor = (level) => (level <= 30 ? 3 : level <= 70 ? 4 : 5); // REQ-9011 (5x5 board)
exports.capFor = capFor;
/**  tv4 DERIVED ice (no per-chapter constants): each game scales its band's thaw by (target window / actual window)^p, clamped
 *       to ICE_SCALE - a window at its target size (cap x 3 sets) gets the band's ice; a thinner window gets longer-lived ice, a
 *       richer one less. Recorded in session.iceThaw. The anchor cap follows the content window actually dealt.
 *  escalate (tv4): after `idle` changed moves without a merge or completion, +1 ice every move (safe seat only); from `long`
 *       changed moves, +1 ice every 4 -> 3 -> 2 -> 1 moves (one step per `ramp` moves) that MAY wall the board in - the stuck
 *       check runs straight after, so it is a rescue / game over, never a freeze. Every game ends within a bounded length. */
/**  ice (tv2)  every `every`-th changed move one contentless ice droplet lands in a random empty cell (seeded); it is a wall
 *             (never moves, never merges, no text), thaws after `thaw` changed moves, and counts toward a stuck board. */
exports.TUNING = {
    0: [{ upTo: 100, spawn: [1], anchorFirst: false, far: false, lookalike: false }],
    1: [
        { upTo: 30, spawn: [1], anchorFirst: true, far: false, lookalike: false },
        { upTo: 59, spawn: [1, 2], anchorFirst: true, far: true, lookalike: false },
        { upTo: 70, spawn: [1, 2], anchorFirst: true, far: true, lookalike: true },
        { upTo: 100, spawn: [2], anchorFirst: true, far: true, lookalike: true },
    ],
    2: [
        { upTo: 30, spawn: [1], anchorFirst: true, far: false, lookalike: false, ice: { every: 2, thaw: 34 } }, // greedy sim: rescue 19-23%, over < 1%
        { upTo: 70, spawn: [1, 2], anchorFirst: true, far: true, lookalike: true, ice: { every: 2, thaw: 34 } }, // rescue 47-55%, over 16-18%
        { upTo: 100, spawn: [2], anchorFirst: true, far: true, lookalike: true, ice: { every: 2, thaw: 34 } }, // chem over 39%; phy has 1 set
    ],
    3: [
        // a level above the chapter's content ceiling deals the highest valid window (pressure still follows the chosen level)
        { upTo: 30, spawn: [1], anchorFirst: true, far: false, lookalike: false, ice: { every: 2, thaw: 28 } }, // greedy: rescue 13-23%, over 0%
        { upTo: 70, spawn: [1, 2], anchorFirst: true, far: true, lookalike: true, ice: { every: 3, thaw: 42 } }, // rescue 52-62%, over 6-10%
        { upTo: 100, spawn: [2], anchorFirst: true, far: true, lookalike: true, ice: { every: 1, thaw: 24 } }, // chem over 35%; phy content-capped
    ],
};
/** tv4 (root 21 Dec, W1 close): ONE derived ice formula + escalation, no per-chapter constants (grid-searched in --tune).
 *    thaw(game) = round(band.thaw x clamp((cap x 3 / windowSets)^p, min, max)) - a thin window (short game) gets longer-lived ice. */
exports.ICE_SCALE = { min: 0.85, max: 1.3, p: 0.5 };
exports.ESC = { idle: 40, long: 660, ramp: 40 };
const TV4_THAW = [32, 42, 20]; // band thaws (L1-30, L31-70, L71-100) before the derived scale; tv3 was 28 / 42 / 24
exports.TUNING[4] = exports.TUNING[3].map((b, i) => ({ ...b, ice: b.ice && { ...b.ice, thaw: TV4_THAW[i] }, escalate: { ...exports.ESC } }));
// tv5 = rules 1.0.1 (root 21 Dec, W2 batch 1): tv4 + (a) no trap below L31 (W1 decision: trap pairs from L31; 1.0.0 allowed L30)
// and (b) a fact frosted by a trap in a slide is not absorbed later in that same slide (frost = cannot move or merge).
exports.TUNING[5] = exports.TUNING[4].map((b) => ({ ...b, ice: b.ice && { ...b.ice }, escalate: b.escalate && { ...b.escalate } }));
exports.TRAPS_FROM_V5 = 31;
// tv6 = rules 2.0.0 (owner 21 Dec, timed rounds): a round deals a finite DECK (the server's deck_set_ids = cap sets, all their facts up
// to 5, nearest the level); the clock bounds the round, so no escalation ice. Band ice re-tuned for rounds (greedy sim, RULES_v2.md).
exports.TV6_ICE = [{ every: 2, thaw: 26 }, { every: 2, thaw: 31 }, { every: 2, thaw: 48 }]; // re-tune 21 Dec (RULES_v2.md)
exports.TUNING[6] = exports.TUNING[5].map((b, i) => ({ upTo: b.upTo, spawn: [...b.spawn], anchorFirst: b.anchorFirst, far: b.far, lookalike: b.lookalike, ice: { ...exports.TV6_ICE[i] } }));
/** tv6 deck + opening (root 21 Dec, rules 2.0.0 re-tune):
 *   perSet(L)  facts per set in the deck: 5 at L1-30, 4 from L31
 *   budgetPerS deck fact budget: total deck facts <= floor(budgetPerS x (29 + L)); trimmed one fact at a time from the set with
 *              the most facts (a seeded pick, so every fact is dealt over rounds), never below a set's minimum (null = no budget)
 *   openFill / openMin  the opening deal seats every deck anchor, then deck facts up to openFill tiles; ice tops the board up
 *              to openMin tiles (ice counts). The rest spawns per move. */
exports.TV6 = { from31: 4, budgetPerS: 0.08, openFill: 16, openMin: 14, openThaw: 10 };
const tv6PerSet = (L) => (L >= 31 ? exports.TV6.from31 : exports.MAX_DRAW);
exports.tv6PerSet = tv6PerSet;
const tv6Budget = (L) => (exports.TV6.budgetPerS == null ? Infinity : Math.floor(exports.TV6.budgetPerS * (29 + L)));
exports.tv6Budget = tv6Budget;
exports.TUNING_VERSION = 5;
const bandFor = (level, tv = exports.TUNING_VERSION) => exports.TUNING[tv].find((b) => level <= b.upTo);
exports.bandFor = bandFor;
const tvOf = (s) => (s.tv ?? 0);
const MIN_SETS_PER_CAP = 3; // too few eligible sets below cap x 3 -> widen (REQ-9016)
const ANCHOR_CHANCE = 0.3; // a free anchor slot fills with this chance when facts are also waiting
const norm = (s) => s.toLowerCase().replace(/\s+/g, " ").trim();
/** REQ-9015 / REQ-9016: the level window and the sets (with their window-filtered facts) a game at this level uses. */
function levelWindow(sets, level, cap = (0, exports.capFor)(level)) {
    const L = Math.max(1, Math.min(100, Math.round(level)));
    const floor = Math.max(1, L - 25);
    let lo = Math.max(1, L - 20), hi = Math.min(100, L + 10), widened = false;
    const pickSets = () => sets.filter((s) => s.level >= lo && s.level <= hi && s.level >= floor && drawFacts(s, L, floor, lo, hi).length >= minFacts(s));
    let got = pickSets();
    const need = cap * MIN_SETS_PER_CAP;
    while (got.length < need && hi < 100) {
        hi = Math.min(100, hi + 10);
        widened = true;
        got = pickSets();
    } // upward first
    while (got.length < need && lo > floor) {
        lo = Math.max(floor, lo - 5);
        widened = true;
        got = pickSets();
    } // never below L-25
    const window = { level: L, lo, hi, floor, widened, ...(widened ? { note: `widened to [${lo}, ${hi}]: ${got.length} sets` } : {}) };
    return { window, sets: got, facts: Object.fromEntries(got.map((s) => [s.set_id, drawFacts(s, L, floor, lo, hi)])) };
}
/** tv6 (rules 2.0.0): the content IS the round's deck (the server chose it from the level window) - every set, all its facts up to
 *  5 (nearest the level, any level). */
function deckWindow(sets, level, seed = 0) {
    const L = Math.max(1, Math.min(100, Math.round(level)));
    const per = (0, exports.tv6PerSet)(L);
    const got = sets.filter((s) => drawFacts(s, L, 1, 1, 100, per).length >= minFacts(s));
    const window = { level: L, lo: 1, hi: 100, floor: 1, widened: false };
    const facts = Object.fromEntries(got.map((s) => [s.set_id, drawFacts(s, L, 1, 1, 100, per)]));
    const ids = got.map((s) => s.set_id).sort(), min = new Map(got.map((s) => [s.set_id, minFacts(s)]));
    let rng = (0, rng_1.seedState)((seed ^ 0x5bd1e995) >>> 0);
    for (let total = ids.reduce((n, i) => n + facts[i].length, 0), budget = (0, exports.tv6Budget)(L); total > budget; total--) {
        let at = "";
        for (const i of ids)
            if (facts[i].length > min.get(i) && (!at || facts[i].length > facts[at].length))
                at = i;
        if (!at)
            break;
        let k; // a seeded fact of that set leaves this round, so over the rotation every verified fact is dealt
        [k, rng] = (0, rng_1.pick)(rng, facts[at].length);
        facts[at] = facts[at].filter((_f, j) => j !== k);
    }
    return { window, sets: got, facts };
}
/** The highest level whose window can deal a full anchor cap (falls back to the highest level with any set). Levels above it
 *  deal this window (root 21 Dec, owner decision 6a); the API serves it per chapter as content_ceiling. */
function contentCeiling(sets) {
    let any = 0;
    for (let L = 100; L >= 1; L--) {
        const n = levelWindow(sets, L).sets.length;
        if (n >= (0, exports.capFor)(L))
            return L;
        if (!any && n > 0)
            any = L;
    }
    return any || 1;
}
function lines(rows, cols, dir) {
    const out = [];
    if (dir === "left" || dir === "right") {
        for (let r = 0; r < rows; r++) {
            const l = Array.from({ length: cols }, (_, c) => r * cols + c);
            out.push(dir === "left" ? l : l.reverse());
        }
    }
    else {
        for (let c = 0; c < cols; c++) {
            const l = Array.from({ length: rows }, (_, r) => r * cols + c);
            out.push(dir === "up" ? l : l.reverse());
        }
    }
    return out;
}
const isFactOf = (a, f, need, frostBlocks = false) => a.kind === "anchor" && f.kind === "fact" && a.set === f.set && !!f.fact && !(frostBlocks && f.frost) && !(a.absorbed ?? []).includes(f.fact) && (need[a.set] ?? []).includes(f.fact);
const factDef = (byId, t) => byId.get(t.set)?.fact_pool.find((f) => f.fact_id === t.fact);
/** One slide in `dir` (REQ-9002..9006): every tile as far as it can, nearest-to-wall first; a fact merges into its own
 *  anchor whichever moves; one anchor may absorb several facts in one move (combo, chained); other contacts bump. */
function slide(s, dir, byId) {
    const board = s.board.map((t) => (t ? { ...t, ...(t.absorbed ? { absorbed: [...t.absorbed] } : {}) } : null));
    const next = board.map(() => null);
    const events = [];
    const combos = new Map();
    let changed = false, points = 0;
    const merged = [];
    const trapped = [];
    // REQ-9040: a frosted bead is a wall - it never moves; the line splits into segments around it
    const segs = [];
    for (const full of lines(s.rows, s.cols, dir)) {
        let seg = [];
        for (const cell of full) {
            const t = board[cell];
            if (t?.frost || t?.kind === "ice") {
                if (seg.length)
                    segs.push(seg);
                seg = [];
                next[cell] = t;
            }
            else
                seg.push(cell); // walls
        }
        if (seg.length)
            segs.push(seg);
    }
    // REQ-9040 / REQ-9041: a fact pushed into its one designated look-alike anchor (level >= 30 only)
    const look = (0, exports.bandFor)(s.level, tvOf(s)).lookalike;
    const isTrap = (f, a) => factDef(byId, f)?.trap?.anchor_set_id === a.set
        || (look && f.set !== a.set && !!pairKey(byId, f.set, tvOf(s)) && pairKey(byId, f.set, tvOf(s)) === pairKey(byId, a.set, tvOf(s)));
    const trapOf = (a, b) => {
        if (s.level < (tvOf(s) >= 5 ? exports.TRAPS_FROM_V5 : exports.SCORE.trapsFrom))
            return null;
        if (b.kind === "fact" && a.kind === "anchor" && isTrap(b, a))
            return { fact: b, anchor: a };
        if (a.kind === "fact" && b.kind === "anchor" && isTrap(a, b))
            return { fact: a, anchor: b };
        return null;
    };
    const fb = tvOf(s) >= 5; // tv5: a bead frosted earlier in this slide is not absorbed in it
    for (const line of segs) {
        const out = [];
        const absorb = (a, f) => {
            a.absorbed = [...(a.absorbed ?? []), f.tile.fact];
            const k = (combos.get(a.id) ?? 0) + 1;
            combos.set(a.id, k);
            const pts = 0; // score v0: a splash scores at completion
            merged.push({ anchor: a, fact: f.tile, from: f.from, combo: k, pts });
            changed = true;
        };
        for (const cell of line) {
            const t = board[cell];
            if (!t)
                continue;
            const last = out[out.length - 1];
            if (last && isFactOf(last.tile, t, s.facts, fb)) {
                absorb(last.tile, { tile: t, from: cell });
                continue;
            }
            if (last && isFactOf(t, last.tile, s.facts, fb)) {
                out.pop();
                absorb(t, last);
                // chain: the anchor flows on through every own fact ahead of it (REQ-9004 / REQ-9005)
                while (out.length && isFactOf(t, out[out.length - 1].tile, s.facts, fb))
                    absorb(t, out.pop());
                out.push({ tile: t, from: cell });
                continue;
            }
            out.push({ tile: t, from: cell });
            if (last && line[out.length - 1] !== cell) {
                const hit = trapOf(last.tile, t);
                if (hit && !hit.fact.frost) {
                    hit.fact.frost = exports.SCORE.frostMoves;
                    trapped.push(hit);
                    points += exports.SCORE.trap;
                    changed = true;
                }
                else
                    events.push({ t: "bump", tile: t.id, into: last.tile.id, at: line[out.length - 1] });
            }
        }
        out.forEach((o, i) => {
            const to = line[i];
            next[to] = o.tile;
            if (to !== o.from) {
                changed = true;
                events.unshift({ t: "slide", tile: o.tile.id, from: o.from, to });
            }
        });
    }
    const at = new Map();
    next.forEach((t, i) => t && at.set(t.id, i));
    for (const m of merged) {
        events.push({ t: "merge", anchor: m.anchor.id, fact: m.fact.id, factId: m.fact.fact, set: m.anchor.set, from: m.from, at: at.get(m.anchor.id), combo: m.combo, points: m.pts });
    }
    for (const h of trapped) {
        events.push({ t: "trap", tile: h.fact.id, factId: h.fact.fact, set: h.fact.set, trapSet: h.anchor.set, anchor: h.anchor.id, at: at.get(h.fact.id),
            correction: correctionFor(byId, h.fact, h.anchor), points: exports.SCORE.trap });
    }
    // stable event order for byte-identical replays: slides by tile id, then bumps, merges as made
    const order = (e) => (e.t === "slide" ? 0 : e.t === "bump" ? 1 : 2);
    events.sort((a, b) => order(a) - order(b) || (a.t === "slide" && b.t === "slide" ? a.tile - b.tile : 0));
    return { board: next, events, changed, combos, points, traps: trapped.map((h) => ({ set: h.fact.set, factId: h.fact.fact, trapSet: h.anchor.set })) };
}
/** A trap's correction: the fact's own reviewed correction when this anchor is its designated look-alike, else a plain
 *  "belongs to" line built from the two anchors (look-alike seating, L >= 60). */
function correctionFor(byId, f, a) {
    const d = factDef(byId, f);
    if (d?.trap?.anchor_set_id === a.set && d.trap.correction)
        return d.trap.correction;
    return `Belongs to ${byId.get(f.set)?.anchor.text ?? f.set}, not ${byId.get(a.set)?.anchor.text ?? a.set}.`;
}
/** The key that pairs two sets as a deliberate trap: tv2 = trap_key (verified pairs; lookalike_key only keeps sets apart),
 *  tv1 = lookalike_key (kept for the frozen v1 replays). */
function pairKey(byId, id, tv) {
    const d = byId.get(id);
    return (tv >= 2 ? d?.trap_key : d?.lookalike_key) || null;
}
function activeSets(board) {
    return board.filter((t) => !!t && t.kind === "anchor").map((t) => t.set);
}
/** REQ-9010..9012: the next tile to spawn, or null. A fact only while its anchor is on the board; anchors within the
 *  cap; never two active sets sharing a lookalike key or a fact text, never two identical fact texts on the board. */
function choose(s, byId, rng, preferAnchor) {
    const active = activeSets(s.board);
    const onBoardText = new Set(s.board.filter((t) => !!t && t.kind === "fact").map((t) => norm(factText(byId, t.set, t.fact))));
    const facts = [];
    for (const set of active) {
        for (const f of s.facts[set] ?? []) {
            if (s.dealt.includes(f))
                continue;
            if (onBoardText.has(norm(factText(byId, set, f))))
                continue;
            facts.push({ set, fact: f });
        }
    }
    const band = (0, exports.bandFor)(s.level, tvOf(s));
    const activeKeys = new Set(active.map((id) => byId.get(id)?.lookalike_key).filter(Boolean));
    const activeTexts = new Set(active.flatMap((id) => (s.facts[id] ?? []).map((f) => norm(factText(byId, id, f)))));
    const free = active.length < s.cap
        ? s.pool.filter((id) => {
            if (s.started.includes(id))
                return false;
            const d = byId.get(id);
            if (d.lookalike_key && activeKeys.has(d.lookalike_key)) { // look-alikes stay apart, except a deliberate trap pair in a trap band
                const clash = active.filter((a) => byId.get(a)?.lookalike_key === d.lookalike_key);
                const ok = band.lookalike && (tvOf(s) < 2 || (!!d.trap_key && clash.every((a) => byId.get(a)?.trap_key === d.trap_key)));
                if (!ok)
                    return false;
            }
            return !(s.facts[id] ?? []).some((f) => activeTexts.has(norm(factText(byId, id, f)))); // never an identical tile text
        })
        : [];
    // look-alike band: a waiting look-alike of an anchor on the board is seated first (the designated trap pairing)
    const activePairs = new Set(active.map((id) => pairKey(byId, id, tvOf(s))).filter(Boolean));
    const anchor = (band.lookalike ? free.find((id) => activePairs.has(pairKey(byId, id, tvOf(s)))) : undefined) ?? free[0];
    let r = rng, roll;
    [roll, r] = (0, rng_1.pick)(r, 1000);
    if (anchor && (preferAnchor || band.anchorFirst || active.length === 0 || facts.length === 0 || roll < ANCHOR_CHANCE * 1000))
        return [{ kind: "anchor", set: anchor }, r];
    if (facts.length) {
        let i;
        [i, r] = (0, rng_1.pick)(r, facts.length);
        return [{ kind: "fact", ...facts[i] }, r];
    }
    return [anchor ? { kind: "anchor", set: anchor } : null, r];
}
function factText(byId, set, fact) {
    return byId.get(set)?.fact_pool.find((f) => f.fact_id === fact)?.text ?? fact;
}
/** REQ-9008: exactly one tile in a random empty cell (nothing when no content can be placed). */
function spawn(s, byId, preferAnchor = false) {
    const empty = s.board.map((t, i) => (t ? -1 : i)).filter((i) => i >= 0);
    if (!empty.length)
        return null;
    const [c, r1] = choose(s, byId, s.rng, preferAnchor);
    s.rng = r1;
    if (!c)
        return null;
    let cells = empty;
    if (c.kind === "fact" && (0, exports.bandFor)(s.level, tvOf(s)).far) { // land far from its own anchor (harder routing, more wrong contacts)
        const ai = s.board.findIndex((t) => t?.kind === "anchor" && t.set === c.set);
        const d = (i) => Math.abs(Math.floor(i / s.cols) - Math.floor(ai / s.cols)) + Math.abs((i % s.cols) - (ai % s.cols));
        const best = Math.max(...empty.map(d));
        cells = empty.filter((i) => d(i) === best);
    }
    const [k, r2] = (0, rng_1.pick)(s.rng, cells.length);
    s.rng = r2;
    const tile = c.kind === "anchor" ? { id: s.nextId++, kind: "anchor", set: c.set, absorbed: [] } : { id: s.nextId++, kind: "fact", set: c.set, fact: c.fact };
    s.board[cells[k]] = tile;
    if (c.kind === "anchor")
        s.started.push(c.set);
    else
        s.dealt.push(c.fact);
    return { t: "spawn", tile: tile.id, kind: c.kind, set: c.set, ...(c.fact ? { fact: c.fact } : {}), at: cells[k] };
}
/** tv2: one contentless ice droplet in a random empty cell (seeded); never on a full board. */
function spawnIce(s, thaw, byId) {
    let empty = s.board.map((t, i) => (t ? -1 : i)).filter((i) => i >= 0);
    if (!empty.length)
        return null;
    const tile = { id: s.nextId++, kind: "ice", set: "", thaw };
    if (byId) { // tv3: ice never seats a move-less board (it may only add pressure, never wall the board in by itself)
        empty = empty.filter((i) => { s.board[i] = tile; const ok = canMove(s, byId); s.board[i] = null; return ok; });
        if (!empty.length) {
            s.nextId--;
            return null;
        }
    }
    const [k, r] = (0, rng_1.pick)(s.rng, empty.length);
    s.rng = r;
    s.board[empty[k]] = tile;
    return { t: "spawn", tile: tile.id, kind: "ice", set: "", at: empty[k] };
}
function canMove(s, byId) {
    return ["up", "down", "left", "right"].some((d) => slide(s, d, byId).changed);
}
function newGame(content, opts) {
    const rows = opts.rows ?? 5, cols = opts.cols ?? 5; // REQ-9001: 5x5 by default, R x C configurable
    const tv0 = opts.tuning ?? exports.TUNING_VERSION;
    const eff = tv0 >= 6 ? Math.max(1, Math.min(100, Math.round(opts.level))) : tv0 >= 3 ? Math.min(Math.round(opts.level), contentCeiling(content)) : opts.level; // content ceiling (tv3)
    const cap = (0, exports.capFor)(tv0 >= 4 ? eff : opts.level); // tv4: the anchor cap follows the content window actually dealt (pressure follows the chosen level)
    const { window, sets, facts } = tv0 >= 6 ? deckWindow(content, eff, opts.seed >>> 0) : levelWindow(content, eff, cap);
    let rng = (0, rng_1.seedState)(opts.seed >>> 0);
    const pool = sets.map((x) => x.set_id).sort();
    for (let i = pool.length - 1; i > 0; i--) {
        let j;
        [j, rng] = (0, rng_1.pick)(rng, i + 1);
        [pool[i], pool[j]] = [pool[j], pool[i]];
    }
    const tv = opts.tuning ?? exports.TUNING_VERSION;
    const need = cap * MIN_SETS_PER_CAP, scale = Math.min(exports.ICE_SCALE.max, Math.max(exports.ICE_SCALE.min, Math.pow(need / Math.max(1, sets.length), exports.ICE_SCALE.p)));
    const bandIce = exports.TUNING[tv]?.find((b) => Math.round(opts.level) <= b.upTo)?.ice;
    const s = { v: 0, ...(tv ? { tv } : {}), ...(tv >= 4 && bandIce ? { iceThaw: Math.round(bandIce.thaw * scale), idle: 0 } : {}), ...(tv >= 4 && eff < Math.round(opts.level) ? { ceiling: eff } : {}), rows, cols, level: tv >= 3 ? Math.max(1, Math.min(100, Math.round(opts.level))) : window.level, seed: opts.seed >>> 0, rng, cap, window, pool, facts, board: Array(rows * cols).fill(null), nextId: 1, dealt: [], started: [], completed: [], traps: [], lives: opts.lives ?? exports.LIVES, rescues: [], score: 0, moves: 0, over: false };
    const byId = new Map(content.map((x) => [x.set_id, x]));
    const events = [];
    if (tv >= 6) { // tv6: every deck anchor, then deck facts up to openFill tiles; ice tops up to openMin (safe seats only)
        const filled = () => s.board.filter(Boolean).length;
        while (filled() < exports.TV6.openFill) {
            const e = spawn(s, byId, s.started.length < cap);
            if (!e)
                break;
            events.push(e);
        }
        while (s.board.some(Boolean) && filled() < exports.TV6.openMin) {
            const e = spawnIce(s, exports.TV6.openThaw ?? s.iceThaw, byId);
            if (!e)
                break;
            events.push(e);
        }
    }
    else
        for (let i = 0; i < cap * 2; i++) {
            const e = spawn(s, byId, i < cap);
            if (e)
                events.push(e);
        }
    if (!s.board.some(Boolean)) {
        s.over = "cleared";
        events.push({ t: "over", reason: "cleared" });
    }
    return { session: s, events };
}
/** REQ-9002..9013: apply one swipe. A move that changes nothing returns the same session (no spawn, no move). */
function move(prev, dir, content) {
    if (prev.over)
        return { session: prev, events: [{ t: "noop" }] };
    const byId = new Map(content.map((x) => [x.set_id, x]));
    const sl = slide(prev, dir, byId);
    if (!sl.changed)
        return { session: prev, events: [{ t: "noop" }] }; // REQ-9009
    const s = { ...prev, board: sl.board, dealt: [...prev.dealt], started: [...prev.started], completed: [...prev.completed], moves: prev.moves + 1,
        score: Math.max(0, prev.score + sl.points), traps: [...prev.traps, ...sl.traps.map((x) => ({ ...x, move: prev.moves + 1 }))] };
    const events = [...sl.events];
    const was = new Set(prev.board.filter((t) => t?.frost).map((t) => t.id));
    const was0 = new Set(prev.board.filter((t) => t?.kind === "ice").map((t) => t.id));
    s.board.forEach((t, i) => {
        if (!t?.frost || !was.has(t.id))
            return;
        t.frost -= 1;
        if (!t.frost) {
            delete t.frost;
            events.push({ t: "thaw", tile: t.id, at: i });
        }
    });
    s.board.forEach((t, i) => {
        if (t?.kind !== "ice" || !was0.has(t.id))
            return;
        const n = (t.thaw ?? 1) - 1;
        if (n > 0)
            s.board[i] = { ...t, thaw: n };
        else {
            s.board[i] = null;
            events.push({ t: "melt", tile: t.id, at: i });
        }
    });
    s.board.forEach((t, i) => {
        if (!t || t.kind !== "anchor")
            return;
        const need = s.facts[t.set] ?? [];
        if ((t.absorbed ?? []).length < need.length)
            return;
        const combo = sl.combos.get(t.id) ?? 1;
        const points = Math.round(exports.SCORE.splash[Math.min(6, need.length + 1)] * (1 + exports.SCORE.comboStep * (combo - 1)) * (1 + s.level / 100)); // REQ-9007
        s.board[i] = null;
        s.score += points;
        s.completed.push({ set: t.set, combo, points, move: s.moves });
        events.push({ t: "complete", anchor: t.id, set: t.set, at: i, facts: need.length, combo, points });
    });
    const band = (0, exports.bandFor)(s.level, tvOf(s));
    for (let n = band.spawn[(s.moves - 1) % band.spawn.length]; n > 0; n--) {
        const e = spawn(s, byId);
        if (!e)
            break;
        events.push(e);
    }
    if (tvOf(s) >= 4)
        s.idle = events.some((e) => e.t === "merge" || e.t === "complete") ? 0 : (s.idle ?? 0) + 1;
    if (band.ice) {
        const thaw = s.iceThaw ?? band.ice.thaw;
        if (s.moves % band.ice.every === 0) {
            const e = spawnIce(s, thaw, tvOf(s) >= 3 ? byId : null);
            if (e)
                events.push(e);
        }
        // tv4 escalation ice may seat a move-less board: the stuck check below runs straight after, so that is a rescue (or game
        // over), never a freeze - this is what bounds game length.
        if (tvOf(s) >= 4 && band.escalate) {
            if ((s.idle ?? 0) >= band.escalate.idle) {
                const e = spawnIce(s, thaw, byId);
                if (e)
                    events.push(e);
            } // stalling: +1 ice / move (safe seat)
            const over = s.moves - band.escalate.long; // long game: +1 ice every 4 -> 3 -> 2 -> 1 moves (a step every `ramp` moves); may wall in
            if (over >= 0 && over % Math.max(1, 4 - Math.floor(over / band.escalate.ramp)) === 0) {
                const e = spawnIce(s, thaw, null);
                if (e)
                    events.push(e);
            }
        }
    }
    if (cleared(s)) {
        s.over = "cleared";
        events.push({ t: "over", reason: "cleared" });
    }
    else if ((tvOf(s) >= 3 || !s.board.includes(null)) && !canMove(s, byId)) { // tv3: move-less = stuck, full or not
        stuck(s, events);
        if (tvOf(s) >= 3) {
            unstick(s, byId, events);
            if (!s.over && cleared(s)) {
                s.over = "cleared";
                events.push({ t: "over", reason: "cleared" });
            }
        }
    }
    return { session: s, events };
}
/** tv3: after a rescue the board must offer a move - melt the oldest ice first, else spawn legal tiles, until one exists (never a 2nd life). */
function unstick(s, byId, events) {
    for (let guard = 0; !s.over && !canMove(s, byId) && guard < 40; guard++) {
        const ice = s.board.map((t, i) => [t, i]).filter(([t]) => t?.kind === "ice").sort((a, b) => a[0].id - b[0].id);
        if (ice.length) {
            const [t, i] = ice[0];
            events.push({ t: "melt", tile: t.id, at: i });
            s.board[i] = null;
            continue;
        } // the walls go first (oldest)
        const e = spawn(s, byId);
        if (!e)
            break;
        events.push(e);
    }
}
/** Cleared: no content left on the board (and the spawner just had nothing to deal). tv3: ice is not content - leftover ice
 *  never keeps a finished game alive; v0-v2 keep their original "empty board" rule for the frozen replays. */
function cleared(s) {
    return tvOf(s) >= 3 ? !s.board.some((t) => t && t.kind !== "ice") && s.board.includes(null) : !s.board.some(Boolean); // room + nothing dealt
}
function stuck(s, events) {
    if (s.lives > 0)
        events.push(rescue(s)); // REQ-9013b: a stuck board with lives left -> -1 life + a rescue
    else {
        s.over = "full";
        events.push({ t: "over", reason: "full" });
    } // REQ-9013c: stuck with 0 lives
}
/** LAB ONLY (REQ-9035a test aid, root 20 Dec): treat the current board as stuck - the same branch move() takes on a real
 *  stuck board (-1 life + rescue, or game over at 0 lives). Not used by any game screen. */
function forceStuck(prev, content) {
    if (prev.over)
        return { session: prev, events: [{ t: "noop" }] };
    const s = { ...prev, board: [...prev.board], dealt: [...prev.dealt], started: [...prev.started] };
    const byId = new Map(content.map((x) => [x.set_id, x]));
    const events = [];
    for (let e = spawn(s, byId); e; e = spawn(s, byId))
        events.push(e); // first fill with legal spawns (every invariant holds)
    stuck(s, events);
    if (tvOf(s) >= 3)
        unstick(s, byId, events);
    return { session: s, events };
}
/** REQ-9013b: deterministic rescue - oldest facts first (each goes back to the pool, so its anchor stays completable); if
 *  that frees < 4 cells, the oldest anchors go with every fact of theirs on the board (never an orphan). Mutates s. */
function rescue(s) {
    s.lives -= 1;
    s.board = [...s.board];
    const cells = [], sets = new Set(), gone = [];
    const clear = (i) => { const t = s.board[i]; s.board[i] = null; cells.push(i); gone.push(t); if (t.set)
        sets.add(t.set); if (t.kind === "fact")
        s.dealt = s.dealt.filter((f) => f !== t.fact); };
    const by = (k) => s.board.map((t, i) => [t, i]).filter(([t]) => t?.kind === k).sort((a, b) => a[0].id - b[0].id);
    for (const [, i] of by("fact")) {
        if (cells.length >= exports.RESCUE_FREE)
            break;
        clear(i);
    }
    const enough = () => (tvOf(s) >= 3 ? cells.length : s.board.filter((t) => !t).length) >= exports.RESCUE_FREE; // tv3: >= 5 tiles actually evaporate
    for (const [, i] of by("ice")) {
        if (enough())
            break;
        clear(i);
    } // ice only after the facts are safe
    for (const [a, i] of by("anchor")) {
        if (enough())
            break;
        clear(i);
        s.board.forEach((t, j) => { if (t && t.kind === "fact" && t.set === a.set)
            clear(j); });
    }
    const list = [...sets].sort();
    s.rescues = [...s.rescues, { move: s.moves, sets: list, cells: [...cells].sort((x, y) => x - y) }];
    return { t: "rescue", cells: [...cells].sort((x, y) => x - y), sets: list, lives: s.lives, tiles: gone.sort((a, b) => a.id - b.id) };
}
/** REQ-9013: the end-of-game summary (also usable mid-game). */
function summary(s, content) {
    const byId = new Map(content.map((x) => [x.set_id, x]));
    const txt = (set, f) => factText(byId, set, f);
    const onBoard = new Map(s.board.filter((t) => !!t && t.kind === "anchor").map((t) => [t.set, t]));
    return {
        lives: s.lives, livesUsed: exports.LIVES - s.lives, rescued: [...new Set(s.rescues.flatMap((r) => r.sets))].sort(),
        score: s.score, moves: s.moves, level: s.level, window: s.window,
        completed: s.completed.map((c) => ({ set: c.set, anchor: byId.get(c.set)?.anchor.text ?? c.set, facts: (s.facts[c.set] ?? []).map((f) => txt(c.set, f)), combo: c.combo, points: c.points })),
        traps: s.traps.map((x) => ({ fact: txt(x.set, x.factId), hit: byId.get(x.trapSet)?.anchor.text ?? x.trapSet, belongs: byId.get(x.set)?.anchor.text ?? x.set,
            correction: byId.get(x.set)?.fact_pool.find((f) => f.fact_id === x.factId)?.trap?.correction ?? "" })),
        unfinished: s.started.filter((id) => !s.completed.some((c) => c.set === id)).map((id) => {
            const got = onBoard.get(id)?.absorbed ?? [];
            return { set: id, anchor: byId.get(id)?.anchor.text ?? id, absorbed: got.map((f) => txt(id, f)), missing: (s.facts[id] ?? []).filter((f) => !got.includes(f)).map((f) => txt(id, f)) };
        }),
    };
}
/** Invariants the headless sim checks after every step (Q-9002): no orphan fact, anchors within cap, no duplicate fact text. */
function invariants(s, content) {
    const byId = new Map(content.map((x) => [x.set_id, x]));
    const bad = [];
    const anchors = new Set(activeSets(s.board));
    const texts = new Map();
    for (const t of s.board) {
        if (!t || t.kind !== "fact")
            continue;
        if (!anchors.has(t.set))
            bad.push(`orphan fact ${t.fact}`);
        const k = norm(factText(byId, t.set, t.fact));
        if (texts.has(k) && texts.get(k) !== t.set)
            bad.push(`ambiguous text "${k}"`);
        texts.set(k, t.set);
    }
    if (anchors.size > s.cap)
        bad.push(`anchors ${anchors.size} > cap ${s.cap}`);
    const keys = [...anchors].map((id) => byId.get(id)?.lookalike_key).filter(Boolean);
    if (new Set(keys).size !== keys.length && !(0, exports.bandFor)(s.level, tvOf(s)).lookalike)
        bad.push("two active sets share a lookalike key");
    if (tvOf(s) >= 3 && !s.over && !canMove(s, byId))
        bad.push("move-less without rescue");
    if (tvOf(s) >= 2) { // tv2: sets sharing a lookalike_key may only sit together as a verified trap pair (same trap_key)
        const ids = [...anchors];
        for (const a of ids)
            for (const b of ids) {
                const A = byId.get(a), B = byId.get(b);
                if (a < b && A?.lookalike_key && A.lookalike_key === B?.lookalike_key && !(A.trap_key && A.trap_key === B?.trap_key))
                    bad.push("look-alikes together without a trap pair");
            }
    }
    return bad;
}
