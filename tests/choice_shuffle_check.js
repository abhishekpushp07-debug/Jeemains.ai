// Student Choice's "Random sawaal": the counting (frontend/src/choice/shuffle.ts), with the real api.ts beside it.
// Run: node /app/tests/choice_shuffle_check.js   (exit code 1 when a check fails). Nothing is read from any server.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
function load(file, mods) {
  const js = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
  const m = { exports: {} };
  new Function("module", "exports", "require", js)(m, m.exports, name => mods[name] || {});
  return m.exports;
}
const api = load("/app/frontend/src/choice/api.ts", {}); // its own imports are used only inside calls that are not made here
const { poolOf, spread, bump, fit, quickTotals, shuffleAsk } = load("/app/frontend/src/choice/shuffle.ts", { "./api": api });
const { SUBJECTS, NONE, totalOf, splitOf, minutesFor } = api;

let bad = 0, done = 0;
function ok(name, pass, info = "") { done++; if (!pass) bad++; console.log(pass ? "PASS" : "FAIL", name, pass ? "" : "  :: " + JSON.stringify(info)); }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const C = (p, c, m) => ({ Physics: p, Chemistry: c, Mathematics: m });

// A bank like the website's: chapter ids p1.., c1.., m1.. with these question counts.
const bank = (per = null, top = 75) => ({ max_questions: top, max_per_subject: per, subjects: [
  { name: "Physics", chapters: [["p1", 68], ["p2", 66], ["p3", 7]].map(([id, count]) => ({ id, count })) },
  { name: "Chemistry", chapters: [["c1", 16], ["c2", 2], ["c3", 103]].map(([id, count]) => ({ id, count })) },
  { name: "Mathematics", chapters: [["m1", 13], ["m2", 86]].map(([id, count]) => ({ id, count })) }] });

// --- the pool: what the ticked chapters can give
let pool = poolOf(bank(), ["m2", "p3", "c1", "p1", "gone-chapter", "c2"]);
ok("pool: ids in the bank's order, a chapter the bank no longer has is left out", same(pool.ids, { Physics: ["p1", "p3"], Chemistry: ["c1", "c2"], Mathematics: ["m2"] }), pool.ids);
ok("pool: a subject can give what its ticked chapters hold", same(pool.room, C(75, 18, 86)), pool.room);
ok("pool: a paper has 75 at most", pool.most === 75, pool.most);
ok("pool: the website's top per subject is obeyed", same(poolOf(bank(25), ["p1", "c1", "m2"]).room, C(25, 16, 25)) && poolOf(bank(25), ["p1", "c1", "m2"]).most === 66);
ok("pool: the website's lower top for a paper is obeyed", poolOf(bank(null, 30), ["p1", "c1", "m2"]).most === 30);
ok("pool: a small pool gives only what it has", poolOf(bank(), ["p3", "c2"]).most === 9 && same(poolOf(bank(), ["p3", "c2"]).room, C(7, 2, 0)));
ok("pool: nothing ticked", poolOf(bank(), []).most === 0 && same(poolOf(bank(), []).room, NONE) && same(poolOf(bank(), []).ids, { Physics: [], Chemistry: [], Mathematics: [] }));
ok("pool: a subject the app does not know is left out", poolOf({ max_questions: 75, max_per_subject: null, subjects: [{ name: "Biology", chapters: [{ id: "b1", count: 9 }] }] }, ["b1"]).most === 0);

// --- a total shared out equally: with room everywhere it is exactly the Random mock's split
const big = poolOf(bank(), ["p1", "p2", "c3", "m2"]);
let split = true;
for (let n = 0; n <= 75; n++) if (!same(spread(n, big), n ? splitOf(n, SUBJECTS) : NONE)) split = false;
ok("spread: three subjects with room = the Random mock's split, 0 to 75", split);
ok("spread: 10 -> 4 + 3 + 3, 11 -> 4 + 4 + 3, 75 -> 25 each", same(spread(10, big), C(4, 3, 3)) && same(spread(11, big), C(4, 4, 3)) && same(spread(75, big), C(25, 25, 25)));
ok("spread: never past the paper's top", same(spread(400, big), C(25, 25, 25)) && same(spread(76, big), C(25, 25, 25)));
ok("spread: nothing, less than nothing, not a number", [0, -3, NaN, undefined, "x"].every(n => same(spread(n, big), NONE)));
ok("spread: 7.9 is 7", same(spread(7.9, big), C(3, 2, 2)));
const two = poolOf(bank(), ["p1", "m2"]);
ok("spread: two subjects ticked -> only those two, the odd one to the first", same(spread(11, two), C(6, 0, 5)) && same(spread(10, two), C(5, 0, 5)) && same(spread(1, two), C(1, 0, 0)));
const one = poolOf(bank(), ["c1", "c2"]);
ok("spread: one subject ticked -> all from it, at most what it has", same(spread(10, one), C(0, 10, 0)) && same(spread(60, one), C(0, 18, 0)));
const tight = poolOf(bank(), ["p3", "c3", "m2"]); // Physics can give only 7
ok("spread: a subject that cannot give its share gives what it has, the others make up the rest", same(spread(30, tight), C(7, 12, 11)) && same(spread(75, tight), C(7, 34, 34)), spread(30, tight));
ok("spread: a small pool is emptied, not more", same(spread(60, poolOf(bank(), ["p3", "c2"])), C(7, 2, 0)));
// every total on many pools: the sum is right, nobody gives more than it has, shares differ by at most one unless a subject ran out
let sound = true, why = "";
const picks = [["p1", "c1", "m1"], ["p3", "c2", "m1"], ["p2", "c3"], ["m1"], ["p3", "c1", "c2", "m2"], ["p1", "p2", "p3", "c1", "c2", "c3", "m1", "m2"]];
for (const per of [null, 25, 10]) for (const top of [75, 30]) for (const ids of picks) {
  const p = poolOf(bank(per, top), ids);
  for (let n = 0; n <= 80; n++) {
    const c = spread(n, p), sum = totalOf(c);
    const free = SUBJECTS.filter(s => p.room[s] > 0 && c[s] < p.room[s]).map(s => c[s]);
    if (sum !== Math.min(n, p.most) || SUBJECTS.some(s => c[s] < 0 || c[s] > p.room[s] || !Number.isInteger(c[s])) || (free.length && Math.max(...free) - Math.min(...free) > 1)
      || SUBJECTS.some(s => c[s] < p.room[s] && free.length && c[s] < Math.min(...free) && p.room[s] > 0)) { sound = false; why = JSON.stringify([per, top, ids, n, c]); }
  }
}
ok("spread: every total 0 to 80 on 36 pools adds up, fits, and is as equal as the chapters allow", sound, why);

// --- one subject's own count
ok("bump: +1, +5, -1, -5", same(bump(C(4, 3, 3), "Chemistry", 5, big), C(4, 8, 3)) && same(bump(C(4, 3, 3), "Physics", -1, big), C(3, 3, 3)) && same(bump(C(4, 3, 3), "Mathematics", 1, big), C(4, 3, 4)) && same(bump(C(4, 8, 3), "Chemistry", -5, big), C(4, 3, 3)));
ok("bump: never below zero", same(bump(C(4, 3, 3), "Chemistry", -5, big), C(4, 0, 3)));
ok("bump: never past what the subject's chapters hold", same(bump(C(5, 0, 0), "Physics", 5, tight), C(7, 0, 0)));
ok("bump: the paper never passes 75", same(bump(C(25, 25, 22), "Mathematics", 5, big), C(25, 25, 25)) && same(bump(C(25, 25, 25), "Physics", 1, big), C(25, 25, 25)) && same(bump(C(70, 0, 0), "Chemistry", 5, big), C(70, 5, 0)) && same(bump(C(70, 5, 0), "Mathematics", 5, big), C(70, 5, 0)));
ok("bump: a subject without a ticked chapter stays at zero", same(bump(C(5, 0, 5), "Chemistry", 5, two), C(5, 0, 5)));
ok("bump: one subject may take the whole paper", (() => { let c = { ...NONE }; for (let i = 0; i < 20; i++) c = bump(c, "Mathematics", 5, big); return same(c, C(0, 0, 75)) && minutesFor(c, { Physics: 2.4, Chemistry: 1.6, Mathematics: 3.2 }) === 240; })());

// --- the counts follow the chapters
ok("fit: nothing changes while everything still fits", same(fit(C(10, 5, 7), big), C(10, 5, 7)));
ok("fit: a chapter unticked leaves fewer: the count comes down to what is left", same(fit(C(20, 10, 10), tight), C(7, 10, 10)) && same(fit(C(20, 10, 10), two), C(20, 0, 10)));
ok("fit: a lower top for the paper: the last subjects give way", same(fit(C(20, 20, 20), poolOf(bank(null, 30), ["p1", "c3", "m2"])), C(20, 10, 0)));
ok("fit: nothing ticked any more", same(fit(C(20, 10, 10), poolOf(bank(), [])), NONE));

// --- the quick totals
ok("quick: three subjects 15 30 45 60 75, two 10 20 30 40 50, one 5 10 15 20 25", same(quickTotals(big), [15, 30, 45, 60, 75]) && same(quickTotals(two), [10, 20, 30, 40, 50]) && same(quickTotals(poolOf(bank(), ["m2"])), [5, 10, 15, 20, 25]));
ok("quick: only what the pool can give", same(quickTotals(one), [5, 10, 15]) && same(quickTotals(poolOf(bank(), ["p3", "c2"])), []) && same(quickTotals(poolOf(bank(), [])), []) && same(quickTotals(poolOf(bank(null, 30), ["p1", "c3", "m2"])), [15, 30]));
ok("quick: every quick total can be shared out in full", [big, two, one, tight].every(p => quickTotals(p).every(n => totalOf(spread(n, p)) === n)));

// --- what door C is asked
const ask = shuffleAsk(C(10, 0, 5), pool);
ok("ask: the mode, the three counts, and the chapters only of the subjects that give a question", same(ask, { mode: "shuffle", counts: C(10, 0, 5), chapters: { Physics: ["p1", "p3"], Mathematics: ["m2"] } }), ask);
ok("ask: the same choice gives the same words (one key for every retry)", JSON.stringify(shuffleAsk(C(10, 0, 5), pool)) === JSON.stringify(ask));
ok("ask: all three subjects", same(shuffleAsk(C(1, 2, 3), pool).chapters, { Physics: ["p1", "p3"], Chemistry: ["c1", "c2"], Mathematics: ["m2"] }));

console.log(`\n${done - bad} / ${done} passed`);
process.exit(bad ? 1 : 0);
