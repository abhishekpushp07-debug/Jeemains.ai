// My Tests pocket (plan.md, Phase 1, pocket 4): the kind chips with the website's own numbers (kind_counts, 5 Dec 2026).
// frontend/src/mytests/kinds.ts checked on its own. Run: node /app/tests/my_tests_kinds_check.js (exit 1 when a check fails).
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
const js = ts.transpileModule(fs.readFileSync("/app/frontend/src/mytests/kinds.ts", "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
const m = { exports: {} };
new Function("module", "exports", "require", js)(m, m.exports, () => ({}));
const K = m.exports;
let ok = 0, bad = 0;
const check = (name, cond, info) => { if (cond) ok++; else bad++; console.log((cond ? "PASS " : "FAIL ") + name + (cond ? "" : "  " + JSON.stringify(info))); };
const keys = r => r.chips.map(c => c.key + (c.count === undefined ? "" : ":" + c.count)).join(" ");
const same = (a, b) => !!a && !!b && Object.keys(a).length === Object.keys(b).length && Object.keys(a).every(k => a[k] === b[k]);

// Reading the website's numbers
const site = { all: 11, chapter: 2, choice: 4, score200: 2, pyq: 3 };
check("read: the website's numbers", same(K.readKindCounts({ kind_counts: site }), site), K.readKindCounts({ kind_counts: site }));
check("read: none sent = null (today's row)", K.readKindCounts({ items: [] }) === null && K.readKindCounts(null) === null && K.readKindCounts(undefined) === null);
check("read: saved tab's {} = null", K.readKindCounts({ kind_counts: {} }) === null);
check("read: not numbers = null", [[], "x", 5, { all: "11" }, { all: -1 }, { all: 2.5 }, { chapter: 2 }].every(v => K.readKindCounts({ kind_counts: v }) === null));
const odd = K.readKindCounts({ kind_counts: { all: 5, chapter: 2, nope: 9, pyq: "3", choice: -1, matched: 0, high_chance: 1 } });
check("read: unknown kinds, non-numbers, 0 and less are left out", same(odd, { all: 5, chapter: 2, high_chance: 1 }), odd);
check("read: no student tests ({all: 0}) is still the website's answer", same(K.readKindCounts({ kind_counts: { all: 0 } }), { all: 0 }));

// The row with the website's numbers
const none = new Map();
let r = K.kindChips("", site, new Map([["chapter", 2], ["choice", 3]]), 0, 5);
check("site: Sab = the website's all", r.all === 11, r);
check("site: Chapter-wise, Student Choice, Score 200, PYQ always, in the website's order", keys(r) === "chapter:2 choice:4 score200:2 pyq:3", keys(r));
check("site: shown", r.show === true);
r = K.kindChips("", { all: 3, high_chance: 2, mock: 1 }, none, 0, 0);
check("site: a missing chip shows 0; other counted kinds follow", keys(r) === "chapter:0 choice:0 score200:0 pyq:0 high_chance:2 mock:1", keys(r));
r = K.kindChips("", { all: 4, chapter: 4 }, new Map([["chapter", 4], ["offline", 2]]), 2, 6);
check("site: Offline Misfires (this phone) are added to Sab and have their own chip", r.all === 6 && keys(r).endsWith("offline:2"), [r.all, keys(r)]);
r = K.kindChips("", { all: 7, chapter: 4 }, new Map([["chapter", 4], ["other", 3], ["brand_new", 1]]), 0, 7);
check("site: kinds the website does not count show without a number", keys(r).endsWith("other brand_new"), keys(r));
r = K.kindChips("choice", site, new Map([["choice", 4]]), 0, 4, ["other"]);
check("site: Baaki seen in the whole list stays while a narrowed list is open", keys(r).endsWith("pyq:3 other"), keys(r));
r = K.kindChips("other", site, new Map([["choice", 3], ["other", 1]]), 0, 4, ["other"]);
check("site: a kind is never twice", keys(r).split(" ").filter(k => k === "other").length === 1 && keys(r).startsWith("other "), keys(r));
check("uncounted: only kinds the website does not count", JSON.stringify(K.uncountedKinds(["chapter", "other", "offline", "score200", "brand_new"])) === '["other","brand_new"]');
r = K.kindChips("pyq", site, none, 0, 0);
check("site: the chosen chip goes first, as today", keys(r) === "pyq:3 chapter:2 choice:4 score200:2", keys(r));
r = K.kindChips("matched", { all: 2, chapter: 2 }, none, 0, 0);
check("site: a chosen kind with no tests shows 0", keys(r).startsWith("matched:0 "), keys(r));
check("site: no tests at all and nothing chosen: no row", K.kindChips("", { all: 0 }, none, 0, 0).show === false);
check("site: no tests at all but a kind chosen: the row stays", K.kindChips("chapter", { all: 0 }, none, 0, 0).show === true);

// Today's row (the website sent no numbers)
const rows = new Map([["chapter", 2], ["other", 1]]);
r = K.kindChips("", null, rows, 0, 3);
check("today: Sab = the rows on the phone", r.all === 3);
check("today: only the kinds in the list, with their counts", keys(r) === "chapter:2 other:1", keys(r));
check("today: shown with more than one kind", r.show === true);
check("today: one kind and nothing chosen: no row", K.kindChips("", null, new Map([["chapter", 3]]), 0, 3).show === false);
r = K.kindChips("pyq", null, new Map([["chapter", 3]]), 0, 3);
check("today: the chosen kind first, 0 when not in the list", keys(r) === "pyq:0 chapter:3" && r.show, keys(r));

// When the website narrows the list itself
check("narrow: a counted website kind", K.siteKind("chapter", site) === true && K.siteKind("score200", site) === true);
check("narrow: not when the website has no such tests (0)", K.siteKind("matched", site) === false);
check("narrow: never Offline Misfire, Baaki or unknown", ["offline", "other", "brand_new", ""].every(k => K.siteKind(k, site) === false));
check("narrow: never without the website's numbers", K.siteKind("chapter", null) === false);

console.log(`\n${ok} passed, ${bad} failed`);
process.exit(bad ? 1 : 0);
