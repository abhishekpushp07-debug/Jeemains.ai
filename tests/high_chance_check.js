// High chance questions: the counting on the phone (frontend/src/highchance/api.ts and ticks.ts), with the real
// src/choice/api.ts beside it. Run: node /app/tests/high_chance_check.js   (exit code 1 when a check fails).
// Nothing is read from any server.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
function load(file, mods) {
  const js = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
  const m = { exports: {} };
  new Function("module", "exports", "require", js)(m, m.exports, name => mods[name] || {});
  return m.exports;
}
const react = { useSyncExternalStore: (sub, get) => get() };
const choice = load("/app/frontend/src/choice/api.ts", {}); // its own imports are used only inside calls that are not made here
const hc = load("/app/frontend/src/highchance/api.ts", { "@/src/choice/api": choice, "@/src/api/client": { ApiError: class extends Error {} }, "@/src/useCached": {} });
const ticks = load("/app/frontend/src/highchance/ticks.ts", { react });
const { SUBJECTS, splitOf, totalOf } = choice;

let bad = 0, done = 0;
function ok(name, pass, info = "") { done++; if (!pass) bad++; console.log(pass ? "PASS" : "FAIL", name, pass ? "" : "  :: " + JSON.stringify(info)); }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const C = (p, c, m) => ({ Physics: p, Chemistry: c, Mathematics: m });
// A bank as our server hands it (backend/high_chance.py shape_bank): how many questions each subject has; 0 = closed.
const bank = (p, c, m, top = 75) => ({ max_questions: top, max_minutes: 180, minutes: C(2.4, 1.6, 3.2), marks: { correct: 4, wrong: -1 },
  subjects: [["Physics", p], ["Chemistry", c], ["Mathematics", m]].map(([name, count]) => ({ name, open: count > 0, count })) });

// --- which subjects are open
const some = bank(100, 0, 100);
ok("open: a subject is open only when the bank says so", hc.isOpen(some, "Physics") && !hc.isOpen(some, "Chemistry") && hc.isOpen(some, "Mathematics"));
ok("open: no bank yet = nothing open, nothing to give", !hc.isOpen(null, "Physics") && !hc.isOpen(undefined, "Physics") && hc.poolOf(null, "Physics") === 0);
ok("open: a bank without its subjects breaks nothing", !hc.isOpen({}, "Physics") && hc.poolOf({}, "Physics") === 0);
ok("box names and addresses", same(SUBJECTS.map(s => [hc.BOX[s], hc.SLUG[s]]), [["PHY 100", "physics"], ["CHEM 100", "chemistry"], ["MATHS 100", "mathematics"]])
  && hc.subjectOfSlug("chemistry") === "Chemistry" && hc.subjectOfSlug("biology") === undefined && hc.subjectOfSlug(undefined) === undefined);

// --- the most a mock can have
const full = bank(100, 100, 100);
ok("three subjects: 75 at most when each subject has enough", hc.mixMost(full) === 75);
ok("three subjects: the website's lower top is obeyed", hc.mixMost(bank(100, 100, 100, 30)) === 30);
ok("three subjects: never past 75, whatever the bank says", hc.mixMost(bank(100, 100, 100, 500)) === 75);
ok("three subjects: no subject is asked for more than it has (12 + 12 + 12)", hc.mixMost(bank(12, 12, 12)) === 36);
ok("three subjects: the smallest subject sets the top (25, 10, 25 -> 11 + 10 + 10)", hc.mixMost(bank(25, 10, 25)) === 31, hc.mixMost(bank(25, 10, 25)));
ok("three subjects: Physics takes the question left over only when it has it (5, 4, 4 -> 13)", hc.mixMost(bank(5, 4, 4)) === 13, hc.mixMost(bank(5, 4, 4)));
ok("three subjects: one question each is the least", hc.mixMost(bank(1, 1, 1)) === 3 && hc.LEAST_MIX === 3);
ok("three subjects: a closed subject = no three-subject mock", hc.mixMost(some) === 0);
let fits = true;
for (const b of [full, bank(12, 12, 12), bank(25, 10, 25), bank(5, 4, 4), bank(1, 1, 1), bank(7, 30, 9), bank(100, 100, 100, 40)])
  for (let n = hc.LEAST_MIX; n <= hc.mixMost(b); n++) {
    const c = splitOf(n, SUBJECTS);
    if (totalOf(c) !== n || SUBJECTS.some(s => c[s] < 1 || c[s] > hc.poolOf(b, s))) fits = false;
  }
ok("three subjects: every count from 3 to the top gives each subject at least one and never more than it has", fits);
ok("three subjects: shared equally, the one or two left over to Physics, then Chemistry", same(splitOf(10, SUBJECTS), C(4, 3, 3)) && same(splitOf(11, SUBJECTS), C(4, 4, 3)) && same(splitOf(75, SUBJECTS), C(25, 25, 25)));
ok("one subject: its questions, 75 at most", hc.subjectMost(full, "Physics") === 75 && hc.subjectMost(bank(12, 12, 12), "Chemistry") === 12 && hc.subjectMost(bank(100, 100, 100, 30), "Mathematics") === 30
  && hc.subjectMost(some, "Chemistry") === 0);
ok("one subject: the ask names only that subject", same(hc.onlyOf("Chemistry", 20), C(0, 20, 0)) && same(hc.onlyOf("Mathematics", 1), C(0, 0, 1)));

// --- time: the rule, three hours at most; the count is never lowered for it
const T = (c, b = full) => hc.mockMinutes(c, b);
ok("time: 10 + 10 + 10 = 1 hr 12 min", T(C(10, 10, 10)) === 72);
ok("time: 25 + 25 + 25 = 3 hr", T(C(25, 25, 25)) === 180 && !hc.timeCapped(C(25, 25, 25), full));
ok("time: Physics 75 = 3 hr, Chemistry 75 = 2 hr", T(C(75, 0, 0)) === 180 && T(C(0, 75, 0)) === 120 && !hc.timeCapped(C(75, 0, 0), full));
ok("time: Maths 56 = 3 hr (179.2 rounded up), not held back", T(C(0, 0, 56)) === 180 && !hc.timeCapped(C(0, 0, 56), full));
ok("time: Maths 57 and Maths 75 stop at 3 hr, and the screen is told", T(C(0, 0, 57)) === 180 && T(C(0, 0, 75)) === 180 && hc.timeCapped(C(0, 0, 57), full) && hc.timeCapped(C(0, 0, 75), full));
ok("time: one question is rounded up to whole minutes", T(C(1, 0, 0)) === 3 && T(C(0, 1, 0)) === 2 && T(C(0, 0, 1)) === 4);
ok("time: a bank that names no top still stops at 3 hr", hc.mockMinutes(C(0, 0, 75), { ...full, max_minutes: undefined }) === 180);
let never = true;
for (let p = 0; p <= 75; p += 5) for (let c = 0; c + p <= 75; c += 5) { const m = 75 - p - c; if (T(C(p, c, m)) > 180) never = false; }
ok("time: no mock of 75 questions gets more than 3 hr", never);

// --- "Sawaal khud chuno": the ticks, one list per account and subject, kept only while the app is open
ok("ticks: nothing ticked at first", same(ticks.ticksOf("u1", "Physics"), []));
ok("ticks: a tick is kept, in the order ticked", ticks.toggleTick("u1", "Physics", "q1", 3) && ticks.toggleTick("u1", "Physics", "q2", 3) && same(ticks.ticksOf("u1", "Physics"), ["q1", "q2"]));
ok("ticks: a second tap unticks", ticks.toggleTick("u1", "Physics", "q1", 3) && same(ticks.ticksOf("u1", "Physics"), ["q2"]));
ticks.toggleTick("u1", "Physics", "q3", 3); ticks.toggleTick("u1", "Physics", "q4", 3);
ok("ticks: the mock's top is kept (the tick is refused and said so)", ticks.toggleTick("u1", "Physics", "q5", 3) === false && same(ticks.ticksOf("u1", "Physics"), ["q2", "q3", "q4"]));
ok("ticks: at the top a ticked one can still be taken off", ticks.toggleTick("u1", "Physics", "q3", 3) === true && same(ticks.ticksOf("u1", "Physics"), ["q2", "q4"]));
ok("ticks: another subject and another account have their own list", same(ticks.ticksOf("u1", "Chemistry"), []) && same(ticks.ticksOf("u2", "Physics"), []));
ticks.toggleTick("u2", "Physics", "q9", 3);
ticks.clearTicks("u1", "Physics");
ok("ticks: after a mock is made its ticks go; the others stay", same(ticks.ticksOf("u1", "Physics"), []) && same(ticks.ticksOf("u2", "Physics"), ["q9"]));

// --- the Dream College meter (frontend/src/dream/store.ts): a High chance mock never counts, however long it is
const dream = load("/app/frontend/src/dream/store.ts", { react, "@/src/utils/storage": { storage: {} }, "@/src/api/client": { api: () => {}, ApiError: class extends Error {}, rf: () => {} } });
const paper = kind => ({ exam: "JEE Main", maximum: 300, questions: 75, kind });
ok("dream: a full mock of 75 questions and 300 marks counts", dream.isFullMock(paper("mock")) === true && dream.isFullMock(paper(undefined)) === true);
ok("dream: the same paper as a High chance mock never counts", dream.isFullMock(paper("high_chance")) === false);
ok("dream: the papers that never count still do not (chapter, choice, misfire)", ["chapter", "choice", "misfire"].every(k => dream.isFullMock(paper(k)) === false));
// The owner's rule of 30 Nov 2026: a Matched paper as long as a full paper counts, like any full mock; a short one does not.
ok("dream: a full-length Matched paper (75 questions, 300 marks; or 68+ questions) counts", dream.isFullMock(paper("matched")) === true && dream.isFullMock({ ...paper("matched"), questions: 68 }) === true);
ok("dream: a short Matched paper (60 of 75, or under half the marks) never counts", dream.isFullMock({ ...paper("matched"), questions: 60 }) === false && dream.isFullMock({ ...paper("matched"), maximum: 140 }) === false);

// --- Student Choice and Misfire Mock time (frontend/src/choice/api.ts paperMinutes): three hours at most
const per = { Physics: 2.4, Chemistry: 1.6, Mathematics: 3.2 };
const sum = c => c.Physics + c.Chemistry + c.Mathematics;
ok("paper time: 75 Maths questions get 180 minutes, not 240", choice.paperMinutes(C(0, 0, 75), per) === 180 && choice.minutesFor(C(0, 0, 75), per) === 240);
ok("paper time: 25 + 25 + 25 = 180, 10 Physics = 24, one Maths = 4", choice.paperMinutes(C(25, 25, 25), per) === 180 && choice.paperMinutes(C(10, 0, 0), per) === 24 && choice.paperMinutes(C(0, 0, 1), per) === 4);
ok("paper time: the subject shares add up to the paper's time (under 3 hr unchanged)", same(choice.splitMinutes(C(25, 25, 25), per), C(60, 40, 80)) && sum(choice.splitMinutes(C(7, 3, 11), per)) === choice.paperMinutes(C(7, 3, 11), per));
const capped = choice.splitMinutes(C(30, 0, 45), per);
ok("paper time: over 3 hr every share shrinks alike and they add up to 180", sum(capped) === 180 && capped.Physics === 60 && capped.Mathematics === 120 && sum(choice.splitMinutes(C(0, 0, 75), per)) === 180);
let under = true;
for (let p = 0; p <= 75; p += 5) for (let c = 0; c <= 75; c += 5) for (let m = 0; m <= 75; m += 5) { const s = choice.splitMinutes(C(p, c, m), per); if (sum(s) !== choice.paperMinutes(C(p, c, m), per) || choice.paperMinutes(C(p, c, m), per) > 180) under = false; }
ok("paper time: no paper of any mix gets more than 3 hr, and its shares always add up", under);

console.log(`\n${done - bad} / ${done} passed`);
process.exit(bad ? 1 : 0);
