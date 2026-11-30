// The website's own analysis answers (its sync pack of 30 Nov 2026, handoff/website_to_app/namuna/05 and 06) read by
// the phone's level code (frontend/src/analysis/levels.ts) exactly as they come. Run: node /app/tests/website_namune_check.js
// Nothing is read from any server.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
function load(file, mods) {
  const js = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
  const m = { exports: {} };
  new Function("module", "exports", "require", js)(m, m.exports, name => mods[name] || {});
  return m.exports;
}
const levels = load("/app/frontend/src/analysis/levels.ts", {
  react: { useMemo: f => f() }, "@/src/theme": { colors: { custom_burgundy: "burgundy" } }, "@/src/tags/api": { useTags: () => null },
  "./format": { TONE: { good: { fill: "g" }, warn: { fill: "w" }, bad: { fill: "b" }, mute: { fill: "m" } } },
});
const pack = name => JSON.parse(fs.readFileSync(`/app/handoff/website_to_app/namuna/${name}`, "utf8"));

let bad = 0, done = 0;
function ok(name, pass, info = "") { done++; if (!pass) bad++; console.log(pass ? "PASS" : "FAIL", name, pass ? "" : "  :: " + JSON.stringify(info)); }

const card = { ...pack("05_level_chapter_test_analysis.json"), copy: { levels: {} } };
const lc = levels.levelsOf(card);
ok("card paper: drawn with the four levels", lc.four === true);
ok("card paper: every question Medium, as the website says", card.questions.every(q => lc.of(q) === "medium" && lc.name(q) === "Medium"), card.questions.map(lc.of));

const pyq = { ...pack("06_level_pyq_analysis_medium.json"), copy: { levels: {} } };
const lp = levels.levelsOf(pyq);
ok("PYQ paper: drawn with the four levels", lp.four === true);
ok("PYQ paper: hard, medium, and the one with no level yet (source none) is Medium", JSON.stringify(pyq.questions.map(lp.of)) === JSON.stringify(["hard", "medium", "medium"]), pyq.questions.map(lp.of));
ok("PYQ paper: \"Not rated\" is never written", pyq.questions.every(q => lp.name(q) !== "Not rated"), pyq.questions.map(lp.name));
const counted = levels.countLevels(pyq, lp);
ok("PYQ paper: no question is counted as not rated", !counted.unrated || !Object.values(counted.unrated).some(v => typeof v === "number" && v > 0), counted.unrated);
ok("no compare yet: compare_by_level null breaks nothing", Array.isArray(levels.compareRows({ ...pyq, compare: null }, lp)));

console.log(`\n${done - bad} / ${done} passed`);
process.exit(bad ? 1 : 0);
