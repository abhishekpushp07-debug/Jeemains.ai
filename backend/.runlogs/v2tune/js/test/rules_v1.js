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
exports.TRAP_SEEDS = exports.recordMulti = exports.GOLDEN_MULTI = exports.GOLDEN_RULES_V101 = exports.GOLDEN_RULES_V1 = void 0;
exports.randMoves = randMoves;
exports.digest = digest;
exports.recordRulesV1 = recordRulesV1;
exports.recordTrapSeeds = recordTrapSeeds;
exports.checkRulesV1 = checkRulesV1;
exports.parityGen = parityGen;
// Phase 91 (REQ-9105 / REQ-9107): rules v1.0.0 golden vectors + the TS side of the TS<->Python parity harness.
//   --record-rules-v1   write golden_rules_v1.json (>= 100 vectors by category; never overwrites an existing file)
//   --rules-v1          replay every v1 vector through start/replay and compare state / events / summary hashes
//   --parity-gen N out  N random games per frozen pilot chapter -> JSONL {content, config, moves, state/events/summary sha}
// Content: frozen copies (repro_phy.json, repro_chem.json) so vectors never drift with live content.
const crypto_1 = require("crypto");
const fs = __importStar(require("fs"));
const path = __importStar(require("path"));
const dev_1 = require("../dev");
const index_1 = require("../index");
const DIR = "/app/frontend/src/match/engine/test";
exports.GOLDEN_RULES_V1 = `${DIR}/golden_rules_v1.json`; // rules 1.0.0 (frozen)
exports.GOLDEN_RULES_V101 = `${DIR}/golden_rules_v1_0_1.json`; // rules 1.0.1
exports.GOLDEN_MULTI = `${DIR}/golden_multi_1_0_1.json`; // W5b: 2- and 5-chapter merged sessions, rules 1.0.1
const CONTENT = {
    phy: { chapter: "jee-phy-11-laws-of-motion", sets: JSON.parse(fs.readFileSync(`${DIR}/repro_phy.json`, "utf8")).sets },
    chem: { chapter: "jee-chem-11-chemical-bonding-and-molecular-structure", sets: JSON.parse(fs.readFileSync(`${DIR}/repro_chem.json`, "utf8")).sets },
};
// W5b: frozen multi-chapter fixture (per-chapter sets + the server's exclusions); content = mergeContent(...) exactly as the client does
const MULTI = JSON.parse(fs.readFileSync(`${DIR}/repro_multi.json`, "utf8"));
for (const [k, c] of Object.entries(MULTI.configs)) {
    CONTENT[k] = { chapter: c.chapter_ids[0], chapter_ids: c.chapter_ids, excluded: c.excluded_set_ids,
        sets: (0, index_1.mergeContent)(c.chapter_ids.map((ch) => ({ chapter: ch, sets: MULTI.chapters[ch] })), c.excluded_set_ids) };
}
const SINGLE = ["phy", "chem"], MULTIS = Object.keys(MULTI.configs);
const cfgOf = (c, p) => (0, index_1.makeConfig)({ ...p, chapter_id: c.chapter, ...(c.chapter_ids ? { chapter_ids: c.chapter_ids, excluded_set_ids: c.excluded } : {}) });
const sha = (s) => (0, crypto_1.createHash)("sha256").update(s, "utf8").digest("hex");
const DIRS = ["up", "down", "left", "right"];
function randMoves(n, seed) {
    let st = (0, index_1.seedState)(seed >>> 0), r;
    const out = [];
    for (let i = 0; i < n; i++) {
        [r, st] = (0, index_1.rngNext)(st);
        out.push(DIRS[Math.floor(r * 4)]);
    }
    return out;
}
function digest(s, events, content) {
    return { state_sha: sha((0, index_1.canon)(s)), events_sha: sha((0, index_1.canon)(events)), summary_sha: sha((0, index_1.canon)((0, index_1.summary)(s, content))),
        score: s.score, moves: s.moves, lives: s.lives, over: s.over };
}
const has = (e, t) => e.some((x) => x.t === t);
const CATS = {
    slide_order: (e) => e.filter((x) => x.t === "slide").length >= 3,
    noop_move: (e) => has(e, "noop"),
    merge_precedence: (e) => e.filter((x) => x.t === "merge").length >= 2,
    multi_absorb_combo: (e) => e.some((x) => x.t === "complete" && x.combo > 1),
    completion: (e) => has(e, "complete"),
    bump: (e) => has(e, "bump"),
    trap: (e) => has(e, "trap"),
    frost_thaw: (e) => has(e, "thaw"),
    ice_seat: (e) => e.some((x) => x.t === "spawn" && x.kind === "ice"),
    ice_thaw_melt: (e) => has(e, "melt") && !has(e, "rescue"),
    stuck_rescue: (e) => has(e, "rescue"),
    escalation_idle: (e, s) => (s.idle ?? 0) >= 40 && e.some((x) => x.t === "spawn" && x.kind === "ice"),
    escalation_late: (e, s) => s.moves >= 660 && e.some((x) => x.t === "spawn" && x.kind === "ice"),
    game_over: (e) => e.some((x) => x.t === "over" && x.reason === "full"),
    cleared_with_ice: (e, s) => s.over === "cleared" && s.board.some((t) => t?.kind === "ice"),
    cleared: (e, s) => s.over === "cleared",
    content_ceiling: (_e, s) => !!s.ceiling,
};
const PER = 4; // per category per chapter -> 17 x 2 x 4 = 136 vectors (+ 4x4 board variants)
function recordRulesV1(rules_version = "1.0.1", file = exports.GOLDEN_RULES_V101, keys = SINGLE) {
    if (fs.existsSync(file)) {
        console.log(`${file} exists (frozen) - not overwritten`);
        return;
    }
    const out = [];
    for (const [key, c] of Object.entries(CONTENT).filter(([k]) => keys.includes(k))) {
        const got = Object.fromEntries(Object.keys(CATS).map((k) => [k, 0]));
        for (let g = 0; g < 6000 && Object.values(got).some((n) => n < PER); g++) {
            const level = [10, 25, 40, 55, 70, 85, 95, 100][g % 8], rows = g % 13 === 0 ? 4 : 5;
            const cfg = cfgOf(c, { seed: 1000 + g, level, rows, cols: rows, rules_version });
            const dirs = randMoves(1500, 77 + g);
            let { session } = (0, index_1.start)(cfg, c.sets);
            const cats = new Set(), hitAt = {};
            if (session.ceiling) {
                cats.add("content_ceiling");
                hitAt.content_ceiling = 0;
            }
            for (let i = 0; i < dirs.length && !session.over; i++) {
                const prev = session, r = (0, index_1.move)(session, dirs[i], c.sets);
                session = r.session;
                for (const [k, f] of Object.entries(CATS))
                    if (!(k in hitAt) && got[k] < PER && f(r.events, session, prev))
                        hitAt[k] = i + 1;
            }
            for (const [k, at] of Object.entries(hitAt)) {
                if (got[k] >= PER)
                    continue;
                got[k]++;
                const n = k === "content_ceiling" ? Math.min(30, dirs.length) : Math.min(dirs.length, at + 3);
                const log = { rules_version: cfg.rules_version, config: cfg, moves: (0, index_1.encodeMoves)(dirs.slice(0, n)), n };
                const rp = (0, index_1.replay)(log, c.sets);
                out.push({ cat: k, content: key, log, ...digest(rp.session, rp.events, c.sets) });
            }
        }
        const short = Object.entries(got).filter(([, n]) => n < PER);
        if (short.length)
            console.log(`rules v1 goldens ${key}: categories short`, JSON.stringify(short));
    }
    if (rules_version === "1.0.1" && keys === SINGLE) { // the 1.0.0 trap_then_absorb games, replayed under 1.0.1 (the frosted bead is not absorbed)
        for (const v of JSON.parse(fs.readFileSync(exports.GOLDEN_RULES_V1, "utf8")).filter((x) => x.cat === "trap_then_absorb")) {
            const log = { ...v.log, rules_version, config: { ...v.log.config, rules_version, tuning: 5 } };
            const c = CONTENT[v.content], rp = (0, index_1.replay)(log, c.sets);
            out.push({ cat: "trap_then_absorb_v101", content: v.content, log, ...digest(rp.session, rp.events, c.sets) });
        }
    }
    fs.writeFileSync(file, JSON.stringify(out));
    console.log(`recorded ${out.length} rules ${rules_version} vectors`);
}
const recordMulti = () => recordRulesV1("1.0.1", exports.GOLDEN_MULTI, MULTIS);
exports.recordMulti = recordMulti;
// DEV trap seam (root 21 Dec): frozen (seed, moves) per content that spring a trap - the lab / tester replays them deterministically
exports.TRAP_SEEDS = `${DIR}/trap_seeds.json`;
function recordTrapSeeds() {
    const out = {};
    for (const [k, c] of Object.entries(CONTENT)) {
        let t = null;
        for (const [level, maxSeeds] of [[60, 500], [70, 2000], [55, 2000]]) {
            t = t ?? (0, dev_1.findTrap)({ content: c.sets, chapter_id: c.chapter, chapter_ids: c.chapter_ids, excluded_set_ids: c.excluded, level, maxSeeds });
        }
        if (t)
            out[k] = { log: t.log, trapAt: t.trapAt, trap: { factId: t.event.factId, set: t.event.set, trapSet: t.event.trapSet, correction: t.event.correction } };
    }
    fs.writeFileSync(exports.TRAP_SEEDS, JSON.stringify(out, null, 1));
    console.log("trap seeds", Object.fromEntries(Object.entries(out).map(([k, v]) => [k, v.log.config.seed + "@" + v.trapAt])));
}
function checkRulesV1(ok) {
    for (const f of [exports.GOLDEN_RULES_V1, exports.GOLDEN_RULES_V101, exports.GOLDEN_MULTI])
        checkFile(ok, f);
    if (fs.existsSync(exports.TRAP_SEEDS))
        for (const [k, v] of Object.entries(JSON.parse(fs.readFileSync(exports.TRAP_SEEDS, "utf8")))) {
            const ev = (0, index_1.replay)(v.log, CONTENT[k].sets).events;
            ok(ev.length === v.trapAt + 1 && ev[v.trapAt].some((e) => e.t === "trap" && e.factId === v.trap.factId), `trap seed ${k}: seed ${v.log.config.seed} springs ${v.trap.factId} at move ${v.trapAt}`);
        }
    for (const k of MULTIS) { // the merged content: sorted chapters, exclusions applied, no set id twice
        const c = CONTENT[k], ids = c.sets.map((x) => x.set_id);
        ok(new Set(ids).size === ids.length && !ids.some((i) => c.excluded.includes(i)) && ids.length === c.chapter_ids.reduce((n, ch) => n + MULTI.chapters[ch].length, 0) - c.excluded.length, `${k}: merged ${ids.length} sets from ${c.chapter_ids.length} chapters, ${c.excluded.length} excluded`);
    }
    // 1.0.1: no trap below L31 (1.0.0 allowed L30); counted over 300 random L30 Chemistry games in each version
    const traps = (rv) => {
        let n = 0;
        for (let g = 0; g < 300; g++) {
            const log = { rules_version: rv, config: (0, index_1.makeConfig)({ seed: 7000 + g, level: 30, chapter_id: CONTENT.chem.chapter, rules_version: rv }), moves: (0, index_1.encodeMoves)(randMoves(600, 40 + g)), n: 600 };
            n += (0, index_1.replay)(log, CONTENT.chem.sets).events.flat().filter((e) => e.t === "trap").length;
        }
        return n;
    };
    const t100 = traps("1.0.0"), t101 = traps("1.0.1");
    ok(t101 === 0, `rules 1.0.1: traps at L30 = ${t101} (1.0.0: ${t100})`);
    console.log(`L30 traps over 300 games: 1.0.0 ${t100}, 1.0.1 ${t101}`);
}
function checkFile(ok, file) {
    const g = JSON.parse(fs.readFileSync(file, "utf8"));
    let bad = 0;
    for (const v of g) {
        const c = CONTENT[v.content], rp = (0, index_1.replay)(v.log, c.sets), d = digest(rp.session, rp.events, c.sets);
        if (d.state_sha !== v.state_sha || d.events_sha !== v.events_sha || d.summary_sha !== v.summary_sha)
            bad++;
    }
    const cats = new Set(g.map((v) => v.cat));
    let refused = false;
    try {
        (0, index_1.replay)({ ...g[0].log, rules_version: "0.9.0", config: { ...g[0].log.config, rules_version: "0.9.0" } }, CONTENT[g[0].content].sets);
    }
    catch (e) {
        refused = e.code === "rules_version_mismatch";
    }
    ok(bad === 0 && g.length >= 100 && refused, `${path.basename(file)} ${g.length - bad}/${g.length} (${cats.size} categories; other version refused: ${refused})`);
    console.log(`${path.basename(file)} ${g.length - bad}/${g.length} (${cats.size} categories; unknown version refused: ${refused})`);
}
/** Parity input: N random games per chapter; every 10th plays 1,500 swipes (late ramp / game over), the rest 400. */
function parityGen(n, file, part = 0, parts = 1) {
    const fd = fs.openSync(file, "w");
    for (const [key, c] of Object.entries(CONTENT)) {
        for (let i = part; i < n; i += parts) {
            const cfg = cfgOf(c, { seed: 500000 + i, level: 1 + ((i * 37) % 100), ...(i % 50 === 7 ? { rows: 4, cols: 4 } : {}) });
            const dirs = randMoves(i % 10 === 0 ? 1500 : 400, 900000 + i);
            const log = { rules_version: cfg.rules_version, config: cfg, moves: (0, index_1.encodeMoves)(dirs), n: dirs.length };
            const rp = (0, index_1.replay)(log, c.sets);
            fs.writeSync(fd, JSON.stringify({ content: key, i, log, ...digest(rp.session, rp.events, c.sets) }) + "\n");
        }
    }
    fs.closeSync(fd);
}
