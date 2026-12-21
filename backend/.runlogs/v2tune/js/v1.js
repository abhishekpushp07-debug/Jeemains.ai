"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.decodeMoves = exports.encodeMoves = exports.MatchError = exports.RULES_TUNING = exports.RULES_VERSION = void 0;
exports.mergeContent = mergeContent;
exports.makeConfig = makeConfig;
exports.start = start;
exports.replay = replay;
exports.canon = canon;
// Phase 91 (REQ-9102..9104): Match rules v1.0.0 - the session config object (the ONLY input besides moves), the compact move
// log and its exact replay. Rules v1.0.0 = engine tuning 4 (backend/features/match/RULES_v1.md). Pure: no React / RN / Expo.
const engine_1 = require("./engine");
exports.RULES_VERSION = "1.0.1"; // the default for new games; every version in RULES_TUNING still replays
exports.RULES_TUNING = { "1.0.0": 4, "1.0.1": 5 };
/** The content of a (multi-)chapter session: the chapters' pack sets concatenated in sorted chapter order, minus the excluded ids. */
function mergeContent(packs, excluded = []) {
    const out = new Set(excluded);
    return [...packs].sort((a, b) => (a.chapter < b.chapter ? -1 : a.chapter > b.chapter ? 1 : 0)).flatMap((p) => p.sets.filter((x) => !out.has(x.set_id)));
}
class MatchError extends Error {
    constructor(code, message) {
        super(message);
        this.code = code;
    }
}
exports.MatchError = MatchError;
const L2D = { U: "up", D: "down", L: "left", R: "right" };
const D2L = { up: "U", down: "D", left: "L", right: "R" };
const encodeMoves = (dirs) => dirs.map((d) => D2L[d]).join("");
exports.encodeMoves = encodeMoves;
const decodeMoves = (s) => [...s].map((c) => { const d = L2D[c]; if (!d)
    throw new MatchError("bad_moves", `bad move letter ${c}`); return d; });
exports.decodeMoves = decodeMoves;
function makeConfig(p) {
    const rv = p.rules_version ?? exports.RULES_VERSION;
    if (!(rv in exports.RULES_TUNING))
        throw new MatchError("rules_version_mismatch", `unknown rules ${rv}`);
    return { rules_version: rv, tuning: exports.RULES_TUNING[rv], rows: p.rows ?? 5, cols: p.cols ?? 5, lives: 5,
        seed: p.seed >>> 0, level: p.level, chapter_id: p.chapter_id, ...(p.content_hash ? { content_hash: p.content_hash } : {}),
        ...(p.chapter_ids && p.chapter_ids.length > 1 ? { chapter_ids: [...p.chapter_ids].sort(), excluded_set_ids: [...(p.excluded_set_ids ?? [])].sort() } : {}) };
}
function check(c) {
    if (!(c.rules_version in exports.RULES_TUNING))
        throw new MatchError("rules_version_mismatch", `log rules ${c.rules_version}, engine knows ${Object.keys(exports.RULES_TUNING)}`);
    if (c.tuning !== exports.RULES_TUNING[c.rules_version])
        throw new MatchError("bad_config", `rules ${c.rules_version} is tuning ${exports.RULES_TUNING[c.rules_version]}`);
    if (!(c.rows >= 3 && c.rows <= 8 && c.cols >= 3 && c.cols <= 8 && c.lives >= 1 && c.lives <= 9 && c.level >= 1 && c.level <= 100))
        throw new MatchError("bad_config", "config out of range");
}
/** A game from its config (content = the chapter's sets the config's content_hash pins). */
function start(config, content) {
    check(config);
    return (0, engine_1.newGame)(content, { level: config.level, seed: config.seed, rows: config.rows, cols: config.cols, tuning: exports.RULES_TUNING[config.rules_version], lives: config.lives });
}
/** REQ-9103 / REQ-9104: exact replay of a move log (no-ops included); a different rules version is refused. */
function replay(log, content) {
    if (!(log.rules_version in exports.RULES_TUNING) || log.config?.rules_version !== log.rules_version)
        throw new MatchError("rules_version_mismatch", `log rules ${log.rules_version}, engine knows ${Object.keys(exports.RULES_TUNING)}`);
    if (log.n !== log.moves.length)
        throw new MatchError("bad_moves", "n does not match the moves");
    let { session, events } = start(log.config, content);
    const all = [events];
    for (const d of (0, exports.decodeMoves)(log.moves)) {
        const r = (0, engine_1.move)(session, d, content);
        session = r.session;
        all.push(r.events);
    }
    return { session, events: all };
}
/** Canonical JSON (sorted keys) - the byte form both engines hash. */
function canon(x) {
    if (Array.isArray(x))
        return `[${x.map(canon).join(",")}]`;
    if (x && typeof x === "object")
        return `{${Object.keys(x).sort().filter((k) => x[k] !== undefined).map((k) => `${JSON.stringify(k)}:${canon(x[k])}`).join(",")}}`;
    return JSON.stringify(x);
}
