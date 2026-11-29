// Student Choice's "Random sawaal", chapter by chapter: the marks a student makes on a ticked chapter ("Zyada ×2", or a
// count of its own: frontend/src/choice/marks.ts, kept on the phone), how they are read against the bank and what door C
// is asked (plan.ts), how the counts obey a subject's fixed questions (shuffle.ts), and that a chapter that is unticked
// loses its marks (store.ts). The real files are run here with a phone's storage made of a plain object.
// Run: node /app/tests/choice_plan_check.js   (exit code 1 when a check fails). Nothing is read from any server.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
function load(file, mods) {
  const js = ts.transpileModule(fs.readFileSync(file, "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
  const m = { exports: {} };
  new Function("module", "exports", "require", js)(m, m.exports, name => mods[name] || {});
  return m.exports;
}
const DIR = "/app/frontend/src/choice/";
// The phone's storage: what is kept, and every write. `wait` holds a read back until it is let go (a slow phone).
function phone(kept = {}) {
  const p = { kept, writes: [], wait: null };
  p.storage = {
    getItem: (key, fallback) => { const give = () => (key in p.kept ? p.kept[key] : fallback); return p.wait ? new Promise(done => p.wait.push(() => done(give()))) : Promise.resolve(give()); },
    setItem: (key, value) => { p.kept[key] = value; p.writes.push(key); return Promise.resolve(true); },
  };
  return p;
}
const react = { useSyncExternalStore: (sub, get) => get(), useEffect: fn => { fn(); } };
const api = load(DIR + "api.ts", {});
const shuffle = load(DIR + "shuffle.ts", { "./api": api });
// A fresh app: its own marks and ticks (the modules keep their state, like the app while it is open).
function app(p) {
  const marks = load(DIR + "marks.ts", { react, "@/src/utils/storage": { storage: p.storage } });
  const store = load(DIR + "store.ts", { react, "@/src/utils/storage": { storage: p.storage }, "./api": api, "./marks": marks });
  const plan = load(DIR + "plan.ts", { "./api": api, "./marks": marks, "./shuffle": shuffle });
  return { marks, store, plan };
}
const tick = () => new Promise(done => setTimeout(done, 0));

let bad = 0, done = 0;
function ok(name, pass, info = "") { done++; if (!pass) bad++; console.log(pass ? "PASS" : "FAIL", name, pass ? "" : "  :: " + JSON.stringify(info)); }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const C = (p, c, m) => ({ Physics: p, Chemistry: c, Mathematics: m });
const bank = (per = null, top = 75) => ({ max_questions: top, max_per_subject: per, subjects: [
  { name: "Physics", chapters: [["p1", 68], ["p2", 66], ["p3", 7]].map(([id, count]) => ({ id, count, title: "T " + id })) },
  { name: "Chemistry", chapters: [["c1", 16], ["c2", 2], ["c3", 103]].map(([id, count]) => ({ id, count, title: "T " + id })) },
  { name: "Mathematics", chapters: [["m1", 13], ["m2", 86]].map(([id, count]) => ({ id, count, title: "T " + id })) }] });
const mark = (plan, s) => plan.rows[s].map(r => r.id + (r.fixed ? "=" + r.fixed : r.canMore ? (r.more ? "+" : "-") : ""));
const M = (more = [], fixed = {}) => ({ more, fixed });
const kept = (p, uid) => JSON.parse(p.kept["choice.marks." + uid]);

(async () => {
  // ---------- plan.ts: "Zyada ×2" read against the bank
  const { planOf, planAsk } = app(phone()).plan;
  const ticked = ["m2", "p3", "c1", "p1", "gone-chapter", "c2"];
  let plan = planOf(bank(), ticked, M([]), { more: true });
  ok("plan: the pool is exactly the one the counts always used", same(plan.pool, shuffle.poolOf(bank(), ticked)));
  ok("plan: the rows are the ticked chapters in the bank's order, with their names and sizes",
    same(plan.rows.Physics, [{ id: "p1", title: "T p1", count: 68, fixed: 0, canMore: true, more: false }, { id: "p3", title: "T p3", count: 7, fixed: 0, canMore: true, more: false }])
    && same(mark(plan, "Chemistry"), ["c1-", "c2-"]));
  ok("plan: a subject with one ticked chapter has no chip (nothing to be weighed against)", same(mark(plan, "Mathematics"), ["m2"]));
  plan = planOf(bank(), ticked, M(["p3", "m2", "c1", "c2", "p2", "gone-chapter", "nobody"]), { more: true });
  ok("plan: the marks of ticked chapters are on; an unticked or unknown chapter's mark does nothing", same([mark(plan, "Physics"), mark(plan, "Chemistry"), mark(plan, "Mathematics")], [["p1-", "p3+"], ["c1+", "c2+"], ["m2"]]));
  ok("plan: the website does not take Zyada (switch not said): no chip, nothing on", SUBJECTS_ALL(planOf(bank(), ticked, M(["p3", "c1"]), {}), r => !r.canMore && !r.more)
    && SUBJECTS_ALL(planOf(bank(), ticked, M(["p3", "c1"]), { more: false }), r => !r.canMore && !r.more));
  ok("plan: nothing ticked", same(planOf(bank(), [], M(["p1"]), { more: true }).rows, { Physics: [], Chemistry: [], Mathematics: [] }));
  ok("plan: a subject the app does not know is left out", same(planOf({ max_questions: 75, max_per_subject: null, subjects: [{ name: "Biology", chapters: [{ id: "b1", count: 9, title: "B" }, { id: "b2", count: 9, title: "B2" }] }] }, ["b1", "b2"], M(["b1"]), { more: true }).rows, { Physics: [], Chemistry: [], Mathematics: [] }));

  // ---------- plan.ts: what door C is asked
  const none = planOf(bank(), ticked, M([]), { more: true });
  ok("ask: nothing marked = exactly the words asked before (the same request, the same key)", JSON.stringify(planAsk(C(10, 0, 5), none)) === JSON.stringify(shuffle.shuffleAsk(C(10, 0, 5), none.pool)));
  ok("ask: the switch off = exactly the words asked before, whatever is marked", JSON.stringify(planAsk(C(10, 4, 5), planOf(bank(), ticked, M(["p3", "c1"]), {}))) === JSON.stringify(shuffle.shuffleAsk(C(10, 4, 5), none.pool)));
  let ask = planAsk(C(10, 4, 5), plan);
  ok("ask: `more` names the Zyada chapters by subject, in the bank's order", same(ask, { mode: "shuffle", counts: C(10, 4, 5), chapters: { Physics: ["p1", "p3"], Chemistry: ["c1", "c2"], Mathematics: ["m2"] }, more: { Physics: ["p3"], Chemistry: ["c1", "c2"] } }), ask);
  ok("ask: every Zyada chapter is one of that subject's chapters", Object.entries(ask.more).every(([s, ids]) => ids.every(id => ask.chapters[s].includes(id))));
  ask = planAsk(C(10, 0, 5), plan);
  ok("ask: a subject that gives no question sends neither its chapters nor its Zyada", same(ask.chapters, { Physics: ["p1", "p3"], Mathematics: ["m2"] }) && same(ask.more, { Physics: ["p3"] }), ask);
  ok("ask: no Zyada in the subjects that give a question = no `more` at all", !("more" in planAsk(C(0, 0, 5), plan)));
  ok("ask: the same choice gives the same words (one key for every retry)", JSON.stringify(planAsk(C(10, 4, 5), plan)) === JSON.stringify(planAsk(C(10, 4, 5), planOf(bank(), ticked, M(["c2", "c1", "p3"]), { more: true }))));

  // ---------- marks.ts: kept on the phone, for each account
  let p = phone();
  let a = app(p);
  a.store.useChoice("u1");
  await tick();
  ok("marks: a new account has none, and nothing is written", same(a.marks.marks(), M()) && p.writes.length === 0);
  ["p1", "p3", "c1"].forEach(a.store.toggleChapter);
  a.marks.toggleMore("p3"); a.marks.toggleMore("c1");
  ok("marks: a mark goes on", same(a.marks.marks().more, ["p3", "c1"]));
  ok("marks: kept on the phone under the account's own name", same(kept(p, "u1"), M(["p3", "c1"])) && same(JSON.parse(p.kept["choice.chapters.u1"]), ["p1", "p3", "c1"]));
  a.marks.toggleMore("p3");
  ok("marks: tapped again it goes off", same(a.marks.marks().more, ["c1"]) && same(kept(p, "u1"), M(["c1"])));
  a.marks.toggleMore("p3");
  a.store.toggleChapter("c1");
  ok("store: an unticked chapter loses its mark; the others keep theirs", same(a.marks.marks().more, ["p3"]) && same(kept(p, "u1"), M(["p3"])) && same(a.store.chosenChapters(), ["p1", "p3"]));
  a.store.toggleChapter("c1");
  ok("store: ticked again it comes back without the mark", same(a.marks.marks().more, ["p3"]) && a.store.hasChapter("c1"));
  // the app is opened again: the same phone, fresh modules
  a = app(p);
  a.store.useChoice("u1");
  await tick();
  ok("marks: still there the next day", same(a.marks.marks().more, ["p3"]) && same(a.store.chosenChapters(), ["p1", "p3", "c1"]));
  a.store.useChoice("u2");
  await tick();
  ok("marks: another account on the same phone has its own (none)", same(a.marks.marks().more, []) && same(a.store.chosenChapters(), []));
  a.store.toggleChapter("m1"); a.marks.toggleMore("m1");
  a.store.useChoice("u1");
  await tick();
  ok("marks: back on the first account, its marks; the second account's are kept apart", same(a.marks.marks().more, ["p3"]) && same(kept(p, "u2"), M(["m1"])));
  a.store.clearChoice();
  ok("store: 'clear' empties the marks with the ticks", same(a.marks.marks().more, []) && same(kept(p, "u1"), M()) && same(a.store.chosenChapters(), []));

  // a slow phone: things done while its copy is still being read
  p = phone({ "choice.chapters.u1": JSON.stringify(["p1", "p3", "c1"]), "choice.marks.u1": JSON.stringify({ more: ["p3", "c1"] }) });
  p.wait = [];
  a = app(p);
  a.store.useChoice("u1");
  a.store.toggleChapter("p2"); a.marks.toggleMore("p2"); // ticked and marked before the copy arrived
  a.store.toggleChapter("p2"); a.store.toggleChapter("p2"); // unticked (the mark goes) and ticked again
  a.marks.dropMarks("c1"); // a saved mark dropped before it was read
  ok("slow phone: nothing is written before the copy is read", p.writes.length === 0);
  p.wait.splice(0).forEach(go => go()); p.wait = null;
  await tick();
  ok("slow phone: the saved marks come back, but not one dropped meanwhile", same(a.marks.marks().more, ["p3"]), a.marks.marks());
  ok("slow phone: the phone's copy is written again with what is true now", same(kept(p, "u1"), M(["p3"])));

  // what the phone holds is never trusted
  for (const [name, kept] of [["not JSON", "{{"], ["a list", "[1,2]"], ["a number", "7"], ["more is not a list", '{"more":"p1"}'], ["null", "null"]]) {
    p = phone({ "choice.marks.u1": kept }); a = app(p); a.store.useChoice("u1"); await tick();
    ok(`marks: a broken copy on the phone (${name}) is read as none`, same(a.marks.marks().more, []));
  }
  p = phone({ "choice.marks.u1": JSON.stringify({ more: ["p1", 7, null, "p1", { id: "x" }, "p3"] }) }); a = app(p); a.store.useChoice("u1"); await tick();
  ok("marks: only chapter ids are read, each once", same(a.marks.marks().more, ["p1", "p3"]));
  p = phone({ "choice.marks.u1": JSON.stringify({ more: Array.from({ length: 900 }, (_, i) => "x" + i) }) }); a = app(p); a.store.useChoice("u1"); await tick();
  ok("marks: never more than 300 are held", a.marks.marks().more.length === 300);

  // =====================================================================================================
  // A chapter's own count ("pakki ginti")
  // ---------- plan.ts: the counts read against the bank
  const both = { more: true, exact: true };
  const all = ["p1", "p2", "p3", "c1", "c2", "c3", "m1", "m2"];
  plan = planOf(bank(), all, M([], {}), both);
  ok("exact: nothing fixed = the pool the counts always used, no floor", same(plan.pool, shuffle.poolOf(bank(), all)) && same(plan.floor, C(0, 0, 0)));
  plan = planOf(bank(), all, M(["p2", "p1", "c1"], { p1: 5, c2: 2, c3: 10, gone: 9 }), both);
  ok("exact: a fixed chapter shows its count and has no chip; its Zyada mark does nothing", same(mark(plan, "Physics"), ["p1=5", "p2+", "p3-"]), mark(plan, "Physics"));
  ok("exact: one random chapter left in a subject: no chip on it", same(mark(plan, "Chemistry"), ["c1", "c2=2", "c3=10"]), mark(plan, "Chemistry"));
  ok("exact: a subject's floor is its fixed counts added up", same(plan.floor, C(5, 12, 0)), plan.floor);
  ok("exact: a subject can give its fixed counts + what its random chapters hold", same(plan.pool.room, C(5 + 66 + 7, 12 + 16, 99)) && plan.pool.most === 75, plan.pool);
  plan = planOf(bank(), ["p1", "p3", "c1"], M([], { p1: 5 }), both);
  ok("exact: fixing the big chapter leaves only the small one for random (5 + 7 = 12)", same(plan.pool.room, C(12, 16, 0)) && plan.pool.most === 28 && same(plan.floor, C(5, 0, 0)), plan.pool);
  plan = planOf(bank(), ["p1", "p3"], M([], { p1: 5, p3: 2 }), both);
  ok("exact: every chapter of a subject fixed: the subject gives exactly their sum", same(plan.pool.room, C(7, 0, 0)) && plan.pool.most === 7 && same(plan.floor, C(7, 0, 0)));
  plan = planOf(bank(), ["p3", "c2"], M([], { p3: 40, c2: 2.9 }), both);
  ok("exact: never more than the chapter holds; 2.9 is 2", same(mark(plan, "Physics"), ["p3=7"]) && same(mark(plan, "Chemistry"), ["c2=2"]));
  ok("exact: a count that is not a count is no count", [-3, 0, NaN, "4", null, {}, true].every(n => same(mark(planOf(bank(), ["p1", "p3"], M([], { p1: n }), both), "Physics"), ["p1-", "p3-"])));
  plan = planOf(bank(), all, M([], { p1: 40, p2: 30, c3: 20, m2: 9 }), both);
  ok("exact: the paper's 75 is obeyed: the last chapters give way", same([mark(plan, "Physics"), mark(plan, "Chemistry"), mark(plan, "Mathematics")], [["p1=40", "p2=30", "p3"], ["c1-", "c2-", "c3=5"], ["m1-", "m2-"]]) && same(plan.floor, C(70, 5, 0)), [plan.rows, plan.floor]);
  plan = planOf(bank(25), all, M([], { p1: 20, p2: 20, c3: 20 }), both);
  ok("exact: the website's top for a subject (25) is obeyed", same(mark(plan, "Physics"), ["p1=20", "p2=5", "p3"]) && same(plan.floor, C(25, 20, 0)) && same(plan.pool.room, C(25, 25, 25)), [plan.rows.Physics, plan.floor, plan.pool.room]);
  plan = planOf(bank(null, 30), all, M([], { p1: 20, c3: 20 }), both);
  ok("exact: the website's lower top for a paper (30) is obeyed", same(plan.floor, C(20, 10, 0)) && plan.pool.most === 30);
  const off = planOf(bank(), all, M(["p2"], { p1: 5, c3: 10 }), { more: true });
  ok("exact: the website does not take counts (switch not said): no count is read, the pool is the old one", same(off.floor, C(0, 0, 0)) && same(off.pool, shuffle.poolOf(bank(), all)) && same(mark(off, "Physics"), ["p1-", "p2+", "p3-"]));
  const only = planOf(bank(), all, M(["p2"], { p1: 5 }), { exact: true });
  ok("exact: counts without Zyada (its switch not said): counts are read, no chip anywhere", same(mark(only, "Physics"), ["p1=5", "p2", "p3"]) && same(only.floor, C(5, 0, 0)));
  // many marks on many pools: the plan always holds together
  let sound = true, why = "";
  const fixes = [{}, { p1: 1 }, { p1: 68, p2: 66 }, { p3: 7, c2: 2, m1: 13 }, { p1: 30, c1: 16, c3: 50, m2: 40 }, { p1: 3, p2: 3, p3: 3, c1: 3, c2: 2, c3: 3, m1: 3, m2: 3 }];
  const picks = [all, ["p1", "c1", "m1"], ["p3", "c2", "m1"], ["p2", "c3"], ["m1"], ["p3", "c1", "c2", "m2"]];
  for (const per of [null, 25, 10]) for (const top of [75, 30]) for (const ids of picks) for (const fx of fixes) {
    const b = bank(per, top), pl = planOf(b, ids, M(["p1", "c1", "m2"], fx), both), base = shuffle.poolOf(b, ids);
    const bad = api.SUBJECTS.some(s => {
      const rows = pl.rows[s], sum = rows.reduce((n, r) => n + r.fixed, 0), free = rows.filter(r => !r.fixed).reduce((n, r) => n + r.count, 0);
      return sum !== pl.floor[s] || pl.floor[s] > pl.pool.room[s] || pl.pool.room[s] > base.room[s] || pl.pool.room[s] !== Math.min(base.room[s], sum + free)
        || rows.some(r => r.fixed < 0 || r.fixed > r.count || !Number.isInteger(r.fixed) || (r.fixed && (r.more || r.canMore)) || (r.more && !r.canMore));
    }) || api.totalOf(pl.floor) > pl.pool.most || pl.pool.most > base.most || pl.pool.most !== Math.min(top, api.totalOf(pl.pool.room)) || !same(pl.pool.ids, base.ids);
    if (bad) { sound = false; why = JSON.stringify([per, top, ids, fx]); }
  }
  ok("exact: 216 plans (tops, ticks, counts): floors fit their rooms, rooms fit the pool, the paper holds its floors", sound, why);

  // ---------- plan.ts: the most a chapter's count can be right now
  const { fixedTop, marksFor } = app(phone()).plan;
  plan = planOf(bank(), ["p1", "p3", "c1"], M([], {}), both);
  const row = (pl, s, id) => pl.rows[s].find(r => r.id === id);
  ok("top: an empty paper: a chapter can take what it holds (the paper grows with it)", fixedTop(row(plan, "Physics", "p1"), "Physics", C(0, 0, 0), plan, bank()) === 68 && fixedTop(row(plan, "Physics", "p3"), "Physics", C(0, 0, 0), plan, bank()) === 7);
  ok("top: a full paper elsewhere: only the subject's own random questions can become the chapter's", fixedTop(row(plan, "Physics", "p1"), "Physics", C(10, 16, 0), plan, bank(null, 26)) === 10);
  ok("top: a full paper with no random question in the subject: nothing can be added", fixedTop(row(plan, "Physics", "p1"), "Physics", C(0, 16, 0), plan, bank(null, 16)) === 0);
  plan = planOf(bank(), ["p1", "p3", "c1"], M([], { p1: 5 }), both);
  ok("top: with a count already: its own + the subject's random + the paper's room", fixedTop(row(plan, "Physics", "p1"), "Physics", C(9, 16, 0), plan, bank(null, 30)) === 5 + 4 + 5);
  plan = planOf(bank(25), ["p1", "p2", "c1"], M([], { p1: 20 }), both);
  ok("top: the website's top for a subject: the subject's fixed counts never pass it", fixedTop(row(plan, "Physics", "p2"), "Physics", C(20, 0, 0), plan, bank(25)) === 5 && fixedTop(row(plan, "Physics", "p1"), "Physics", C(20, 0, 0), plan, bank(25)) === 25);
  // every + a screen would allow keeps the paper sound: tapped at random on many pools
  sound = true; why = "";
  let seed = 7; const rnd = n => (seed = (seed * 1103515245 + 12345) % 2147483648) % n;
  for (const per of [null, 25, 10]) for (const top of [75, 30]) for (const ids of picks) {
    const b = bank(per, top); let fx = {}, counts = { ...api.NONE };
    for (let step = 0; step < 120 && sound; step++) {
      let pl = planOf(b, ids, M([], fx), both);
      counts = shuffle.fit(counts, pl.pool, pl.floor);
      const s = api.SUBJECTS[rnd(3)], rows = pl.rows[s];
      const what = rnd(4);
      if (what === 0) counts = shuffle.spread(rnd(top + 6), pl.pool, pl.floor);
      else if (what === 1) counts = shuffle.bump(counts, s, [-5, -1, 1, 5][rnd(4)], pl.pool, pl.floor);
      else if (rows.length) {
        const r = rows[rnd(rows.length)], most = fixedTop(r, s, counts, pl, b);
        const n = what === 2 ? Math.min(most, r.fixed + 1 + rnd(3)) : Math.max(0, r.fixed - 1 - rnd(2));
        if (most < r.fixed) { sound = false; why = "top below the count " + JSON.stringify([per, top, ids, fx, counts, r]); }
        fx = { ...fx, [r.id]: n };
        pl = planOf(b, ids, M([], fx), both);
        if (row(pl, s, r.id).fixed !== n) { sound = false; why = "an allowed count was cut " + JSON.stringify([per, top, ids, fx, counts, r.id, n]); }
        const next = shuffle.fit(counts, pl.pool, pl.floor);
        if (api.totalOf(next) > top || (n > r.fixed && api.SUBJECTS.some(x => x !== s && next[x] !== counts[x]))) { sound = false; why = "a + moved another subject or broke the top " + JSON.stringify([per, top, ids, fx, counts, next]); }
        counts = next;
      }
      if (api.SUBJECTS.some(x => counts[x] < pl.floor[x] || counts[x] > pl.pool.room[x]) || api.totalOf(counts) > pl.pool.most) { sound = false; why = "counts out of their limits " + JSON.stringify([per, top, ids, fx, counts, pl.floor, pl.pool]); }
    }
  }
  ok("top: 4320 random taps (totals, subjects, chapters) on 36 pools: every allowed + is kept whole, no other subject moves, the paper never passes its top", sound, why);

  // ---------- shuffle.ts: the counts obey the floors
  const { spread, bump, fit, quickTotals, poolOf } = shuffle;
  // the way a total was shared out before floors were known (29 Nov 2026), kept here to compare
  function spreadBefore(total, pool) {
    const out = { ...api.NONE };
    let left = Math.max(0, Math.min(Math.floor(total) || 0, pool.most));
    let open = api.SUBJECTS.filter(s => pool.room[s] > 0);
    while (left > 0 && open.length) {
      open.sort((x, y) => out[x] - out[y] || api.SUBJECTS.indexOf(x) - api.SUBJECTS.indexOf(y));
      const share = Math.floor(left / open.length), extra = left % open.length;
      open.forEach((s, i) => { const take = Math.min(share + (i < extra ? 1 : 0), pool.room[s] - out[s]); out[s] += take; left -= take; });
      open = open.filter(s => out[s] < pool.room[s]);
    }
    return out;
  }
  sound = true; why = ""; let n = 0;
  for (const per of [null, 25, 10, 3]) for (const top of [75, 30, 7]) for (const ids of [...picks, ["p3", "c2"], ["c2", "m1"], ["p3", "c2", "m2"], []]) {
    const pl = poolOf(bank(per, top), ids);
    for (let t = -2; t <= 82; t++) { n++; if (!same(spread(t, pl), spreadBefore(t, pl))) { sound = false; why = JSON.stringify([per, top, ids, t, spread(t, pl), spreadBefore(t, pl)]); } }
  }
  for (let i = 0; i < 4000; i++) { // made-up rooms of every shape
    const pl = { ids: {}, room: C(rnd(40), rnd(40), rnd(40)), most: 0 }; pl.most = Math.min(75, api.totalOf(pl.room), 1 + rnd(90));
    const t = rnd(90); n++;
    if (!same(spread(t, pl), spreadBefore(t, pl))) { sound = false; why = JSON.stringify([pl, t, spread(t, pl), spreadBefore(t, pl)]); }
  }
  ok(`spread: without floors it gives exactly what it gave before, on ${n} totals and pools`, sound, why);
  const big = poolOf(bank(), ["p1", "p2", "c3", "m2"]);
  ok("spread: a floor inside the equal share changes nothing (30 -> 10 each)", same(spread(30, big, C(4, 0, 0)), C(10, 10, 10)) && same(spread(30, big, C(10, 0, 0)), C(10, 10, 10)));
  ok("spread: a floor above the equal share is kept, the rest is shared equally (30, Physics 20 -> 20 + 5 + 5)", same(spread(30, big, C(20, 0, 0)), C(20, 5, 5)));
  ok("spread: the odd question goes to Physics, then Chemistry, among those with the fewest", same(spread(15, big, C(10, 0, 0)), C(10, 3, 2)) && same(spread(16, big, C(0, 0, 5)), C(6, 5, 5)) && same(spread(17, big, C(0, 0, 5)), C(6, 6, 5)));
  ok("spread: a total below the floors' sum gives the floors", same(spread(3, big, C(4, 2, 1)), C(4, 2, 1)) && same(spread(0, big, C(4, 2, 1)), C(4, 2, 1)) && same(spread(NaN, big, C(4, 2, 1)), C(4, 2, 1)));
  ok("spread: never past the paper's top, floors or not", same(spread(400, big, C(40, 0, 0)), C(40, 18, 17)));
  ok("spread: a subject whose chapters are all fixed (room = floor) gets exactly its floor", same(spread(30, { ...big, room: C(6, 75, 75), most: 75 }, C(6, 0, 0)), C(6, 12, 12)));
  sound = true; why = "";
  for (const per of [null, 25, 10]) for (const top of [75, 30]) for (const ids of picks) for (const fx of fixes) {
    const pl = planOf(bank(per, top), ids, M([], fx), both), p2 = pl.pool, fl = pl.floor;
    for (let t = 0; t <= 80; t++) {
      const c = spread(t, p2, fl), want = Math.max(api.totalOf(fl), Math.min(t, p2.most));
      const uneven = api.SUBJECTS.some(x => api.SUBJECTS.some(y => c[x] > c[y] + 1 && c[x] > fl[x] && c[y] < p2.room[y]));
      if (api.totalOf(c) !== want || api.SUBJECTS.some(x => c[x] < fl[x] || c[x] > p2.room[x] || !Number.isInteger(c[x])) || uneven) { sound = false; why = JSON.stringify([per, top, ids, fx, t, c, fl, p2.room]); }
    }
  }
  ok("spread: every total 0 to 80 on 216 plans adds up, keeps every floor, fits, and is as equal as floors and chapters allow", sound, why);
  ok("bump: a subject never goes below its floor", same(bump(C(8, 3, 3), "Physics", -5, big, C(6, 0, 0)), C(6, 3, 3)) && same(bump(C(6, 3, 3), "Physics", -1, big, C(6, 0, 0)), C(6, 3, 3)) && same(bump(C(8, 3, 3), "Chemistry", -5, big, C(6, 0, 0)), C(8, 0, 3)));
  ok("bump: up as before", same(bump(C(8, 3, 3), "Physics", 5, big, C(6, 0, 0)), C(13, 3, 3)) && same(bump(C(25, 25, 22), "Mathematics", 5, big, C(6, 0, 0)), C(25, 25, 25)));
  ok("fit: a count below its floor comes up to it", same(fit(C(0, 0, 0), big, C(4, 0, 2)), C(4, 0, 2)) && same(fit(C(3, 9, 1), big, C(4, 0, 2)), C(4, 9, 2)));
  ok("fit: a count above what the subject can give now comes down, never below the floor", same(fit(C(30, 10, 10), { ...big, room: C(12, 75, 75) }, C(5, 0, 0)), C(12, 10, 10)));
  ok("fit: the floors are kept before anything else when the paper is tight", same(fit(C(20, 20, 20), { ...big, most: 30 }, C(0, 0, 8)), C(20, 2, 8)));
  ok("fit: without floors exactly as before", same(fit(C(20, 10, 10), poolOf(bank(), ["p3", "c3", "m2"])), C(7, 10, 10)) && same(fit(C(20, 20, 20), poolOf(bank(null, 30), ["p1", "c3", "m2"])), C(20, 10, 0)));
  ok("quick: totals below the floors' sum are not offered", same(quickTotals(big, C(20, 0, 0)), [30, 45, 60, 75]) && same(quickTotals(big, C(15, 0, 0)), [15, 30, 45, 60, 75]) && same(quickTotals(big), [15, 30, 45, 60, 75]));
  ok("quick: every quick total can be shared out in full over the floors", [C(20, 0, 0), C(7, 7, 7), C(0, 40, 0)].every(fl => quickTotals(big, fl).every(t => api.totalOf(spread(t, big, fl)) === t)));

  // ---------- plan.ts: what door C is asked
  plan = planOf(bank(), all, M(["p2", "p3", "m1"], { p1: 5, c2: 2, c3: 10 }), both);
  ask = planAsk(C(12, 12, 6), plan);
  ok("ask: `exact` gives each fixed chapter's count by subject; `more` only random chapters", same(ask, { mode: "shuffle", counts: C(12, 12, 6), chapters: { Physics: ["p1", "p2", "p3"], Chemistry: ["c1", "c2", "c3"], Mathematics: ["m1", "m2"] },
    more: { Physics: ["p2", "p3"], Mathematics: ["m1"] }, exact: { Physics: { p1: 5 }, Chemistry: { c2: 2, c3: 10 } } }), ask);
  ok("ask: every fixed chapter is one of that subject's chapters, and no chapter is both fixed and Zyada", Object.entries(ask.exact).every(([s, m]) => Object.keys(m).every(id => ask.chapters[s].includes(id) && !(ask.more[s] || []).includes(id))));
  ok("ask: a subject's fixed counts never add up to more than its count", Object.entries(ask.exact).every(([s, m]) => Object.values(m).reduce((x, y) => x + y, 0) <= ask.counts[s]));
  ask = planAsk(C(5, 12, 6), plan);
  ok("ask: a subject with no random question to give sends no Zyada (Physics: 5 = its fixed 5)", same(ask.more, { Mathematics: ["m1"] }) && same(ask.exact.Physics, { p1: 5 }), ask);
  ok("ask: nothing marked, both switches on = exactly the words asked before", JSON.stringify(planAsk(C(10, 0, 5), planOf(bank(), all, M(), both))) === JSON.stringify(shuffle.shuffleAsk(C(10, 0, 5), poolOf(bank(), all))));
  ok("ask: counts marked but their switch off = exactly the words asked before", JSON.stringify(planAsk(C(10, 4, 5), planOf(bank(), all, M([], { p1: 5 }), { more: true }))) === JSON.stringify(shuffle.shuffleAsk(C(10, 4, 5), poolOf(bank(), all))));
  ok("ask: the same marks give the same words (one key for every retry)", JSON.stringify(planAsk(C(12, 12, 6), plan)) === JSON.stringify(planAsk(C(12, 12, 6), planOf(bank(), all, M(["m1", "p3", "p2"], { c3: 10, c2: 2, p1: 5 }), both))));
  const tell = marksFor(C(12, 12, 6), plan);
  ok("sheet: the marks it names are the ones door C is told", same(Object.fromEntries(Object.entries(tell.exact).map(([s, rows]) => [s, Object.fromEntries(rows.map(r => [r.id, r.fixed]))])), ask.exact === undefined ? {} : planAsk(C(12, 12, 6), plan).exact)
    && same(Object.fromEntries(Object.entries(tell.more).map(([s, rows]) => [s, rows.map(r => r.id)])), planAsk(C(12, 12, 6), plan).more));

  // ---------- marks.ts: a chapter's own count on the phone
  p = phone(); a = app(p); a.store.useChoice("u1"); await tick();
  ["p1", "p2", "c1"].forEach(a.store.toggleChapter);
  a.marks.toggleMore("p1"); a.marks.setFixed("p2", 4);
  ok("count: given to a chapter, kept on the phone beside the Zyada marks", same(a.marks.marks(), M(["p1"], { p2: 4 })) && same(kept(p, "u1"), M(["p1"], { p2: 4 })));
  a.marks.setFixed("p1", 3);
  ok("count: a chapter with a count loses its Zyada (one or the other)", same(a.marks.marks(), M([], { p2: 4, p1: 3 })) && same(kept(p, "u1"), M([], { p2: 4, p1: 3 })));
  a.marks.setFixed("p1", 0);
  ok("count: back to 0 = random again, and not Zyada", same(a.marks.marks(), M([], { p2: 4 })));
  for (const junk of [-1, 2.5, NaN, "3", null, 301]) a.marks.setFixed("p2", junk);
  ok("count: a number that is not a count takes the count away", same(a.marks.marks(), M([], {})));
  a.marks.setFixed("p2", 6); a.marks.setFixed("c1", 2);
  a.store.toggleChapter("p2");
  ok("store: an unticked chapter loses its count; the others keep theirs", same(a.marks.marks(), M([], { c1: 2 })) && same(kept(p, "u1"), M([], { c1: 2 })));
  a = app(p); a.store.useChoice("u1"); await tick();
  ok("count: still there the next day", same(a.marks.marks(), M([], { c1: 2 })));
  a.store.clearChoice();
  ok("store: 'clear' empties the counts with the ticks", same(a.marks.marks(), M()) && same(kept(p, "u1"), M()));
  p = phone({ "choice.marks.u1": JSON.stringify({ more: ["p1", "p3"], fixed: { p1: 4, p2: "7", p3: 0, c1: 2.5, c2: 9, m1: -1, m2: null } }) }); a = app(p); a.store.useChoice("u1"); await tick();
  ok("count: only whole counts are read from the phone; a chapter saved with both keeps its count, not its Zyada", same(a.marks.marks(), M(["p3"], { p1: 4, c2: 9 })), a.marks.marks());
  for (const [name, saved] of [["a list", { fixed: [3, 4] }], ["a word", { fixed: "p1" }], ["null", { fixed: null }], ["missing", { more: [] }]]) {
    p = phone({ "choice.marks.u1": JSON.stringify(saved) }); a = app(p); a.store.useChoice("u1"); await tick();
    ok(`count: a broken copy on the phone (${name}) is read as none`, same(a.marks.marks(), M()));
  }
  p = phone({ "choice.chapters.u1": JSON.stringify(["p1", "p3", "c1"]), "choice.marks.u1": JSON.stringify({ more: ["p3"], fixed: { p1: 4, c1: 2 } }) });
  p.wait = []; a = app(p); a.store.useChoice("u1");
  a.marks.setFixed("p3", 5); // a count given before the copy arrived
  a.marks.dropMarks("c1"); // a saved count dropped before it was read
  p.wait.splice(0).forEach(go => go()); p.wait = null; await tick();
  ok("slow phone: a count given meanwhile stands (and takes that chapter's saved Zyada away); one dropped meanwhile does not come back", same(a.marks.marks(), M([], { p1: 4, p3: 5 })) && same(kept(p, "u1"), M([], { p1: 4, p3: 5 })), a.marks.marks());

  console.log(`\n${done - bad} / ${done} passed`);
  process.exit(bad ? 1 : 0);
})();
function SUBJECTS_ALL(plan, fn) { return ["Physics", "Chemistry", "Mathematics"].every(s => plan.rows[s].every(fn)); }
