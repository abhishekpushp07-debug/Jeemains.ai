// Solution pocket 2: the website's Solution block read on the phone (frontend/src/solution/state.ts), checked on the
// website's own samples (plan/website_pack_v7/samples) and on broken copies of them.
// Run: node /app/tests/solution_state_check.js   (exit code 1 when a check fails). Nothing is read from any server.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
function load(file) {
  const js = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
  const m = { exports: {} };
  new Function("module", "exports", "require", js)(m, m.exports, () => ({}));
  return m.exports;
}
const S = load("/app/frontend/src/solution/state.ts");
const DIR = "/app/plan/website_pack_v7/samples/";
const sample = n => JSON.parse(fs.readFileSync(DIR + fs.readdirSync(DIR).find(f => f.startsWith(n + "_")), "utf8")).response;
const copy = o => JSON.parse(JSON.stringify(o));

let bad = 0, done = 0;
function ok(name, pass, info = "") { done++; if (!pass) bad++; console.log(pass ? "PASS" : "FAIL", name, pass ? "" : "  :: " + JSON.stringify(info)); }

const s01 = sample("01").data.solution;
const r01 = S.readSolution(s01);
ok("01 paper: offered block is read", !!r01, s01);
ok("01 paper: 10 minutes a question, the paper's total and what is left", r01 && r01.per_question_seconds === 600 && r01.total_seconds === 17520 && r01.total_left === 17520);
ok("01 paper: no sheet open, every question read", r01 && r01.open === null && Object.keys(r01.questions).length === Object.keys(s01.questions).length);
ok("01 paper: a question's state", r01 && Object.values(r01.questions).every(q => q.has === true && q.locked === false && q.time_over === false && q.seconds_used === 0));
ok("02 state door: read the same way", !!S.readSolution(sample("02").data.solution));

const st04 = sample("04").data.state;
const r04 = S.readSolution(st04);
ok("04 open: the open sheet is read", r04 && r04.open && r04.open.question_id === st04.open.question_id && r04.open.until === st04.open.until && Math.abs(r04.open.paper_left - 479.818) < 0.01 && r04.open.ends_paper === false && r04.open.question_left === 600);
ok("04 open: version kept", r04 && r04.version === 1);
const r12 = S.readSolution(sample("12").data.state);
ok("12 close: no sheet open after closing", r12 && r12.open === null && r12.version === 2);

ok("21 normal student (offered false): no Solution", S.readSolution(sample("21").data.solution) === null);
ok("live switch_off shape: no Solution", S.readSolution({ offered: false, reason: "switch_off", reason_text: "x", server_now: 1, version: 0 }) === null);
ok("nothing / not an object: no Solution", [undefined, null, [], "yes", 1, true].every(x => S.readSolution(x) === null));

const broke = (fn) => { const c = copy(s01); fn(c); return S.readSolution(c); };
const q1 = Object.keys(s01.questions)[0];
ok("offered as text (not true): no Solution", broke(c => { c.offered = "true"; }) === null);
ok("questions missing: no Solution", broke(c => { delete c.questions; }) === null);
ok("questions as a list: no Solution", broke(c => { c.questions = []; }) === null);
ok("a question without has: no Solution", broke(c => { delete c.questions[q1].has; }) === null);
ok("a question with locked as text: no Solution", broke(c => { c.questions[q1].locked = "no"; }) === null);
ok("open without its end: no Solution", broke(c => { c.open = { question_id: q1, paper_left: 100 }; }) === null);
ok("open without paper_left: no Solution", broke(c => { c.open = { question_id: q1, until: 5 }; }) === null);
ok("open naming a question not in the paper: no Solution", broke(c => { c.open = { question_id: "elsewhere", until: 5, paper_left: 1 }; }) === null);
ok("timed paper without total_left: no Solution", broke(c => { delete c.total_left; }) === null);
ok("open of another kind (a list): no Solution", broke(c => { c.open = [q1]; }) === null);
const untimed = broke(c => { c.per_question_seconds = 0; delete c.total_left; delete c.total_seconds; });
ok("untimed paper (0 a question): read, no sheet clock", untimed && untimed.per_question_seconds === null && untimed.total_left === null);
const untimedNull = broke(c => { c.per_question_seconds = null; });
ok("untimed paper (null a question): read", untimedNull && untimedNull.per_question_seconds === null);
const ends = broke(c => { c.open = { question_id: q1, until: 9, paper_left: 3, ends_paper: true }; });
ok("ends_paper read only when true", ends && ends.open.ends_paper === true && broke(c => { c.open = { question_id: q1, until: 9, paper_left: 3, ends_paper: "yes" }; }).open.ends_paper === false);
const locked = broke(c => { c.questions[q1].locked = true; c.questions[q1].time_over = "x"; c.questions[q1].seconds_used = -4; });
ok("locked read; odd time_over / seconds_used fall back safely", locked && locked.questions[q1].locked && locked.questions[q1].time_over === false && locked.questions[q1].seconds_used === 0);
ok("reading never changes the website's block", JSON.stringify(s01) === JSON.stringify(sample("01").data.solution));

const v = (n, offered = true) => ({ offered, version: n });
ok("newer: a newer version wins", S.newerSolution(v(1), v(2)).version === 2);
ok("newer: an older read does not undo an open", S.newerSolution(v(2), v(1)).version === 2);
ok("newer: switch off (offered false, version 0) always wins", S.newerSolution(v(5), v(0, false)).offered === false);
ok("newer: switch off read as the website writes it (sample 21)", S.newerSolution(v(3), sample("21").data.solution).offered === false);
ok("newer: nothing before = the new block", S.newerSolution(undefined, v(0)).version === 0);
ok("save refusals kept apart: answer_locked, solution_open", S.SOLUTION_SAVE_REFUSALS.has("answer_locked") && S.SOLUTION_SAVE_REFUSALS.has("solution_open"));
ok("the old revision conflict is not one of them", !S.SOLUTION_SAVE_REFUSALS.has("conflict") && !S.SOLUTION_SAVE_REFUSALS.has("revision_conflict") && S.SOLUTION_SAVE_REFUSALS.size === 2);
ok("the sample refusals carry the codes", sample("14").error.code === "answer_locked" && sample("08").error.code === "solution_open");

console.log(`\n${done - bad} passed, ${bad} failed`);
process.exit(bad ? 1 : 0);
