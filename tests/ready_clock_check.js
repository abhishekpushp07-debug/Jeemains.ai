// Get Ready (owner, 5 Dec 2026): 30 seconds on the screen that last 45 real seconds; the website's own window (60 s)
// is never passed. frontend/src/components/player/readyClock.ts checked on its own. Run: node /app/tests/ready_clock_check.js
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
const js = ts.transpileModule(fs.readFileSync("/app/frontend/src/components/player/readyClock.ts", "utf8"), { compilerOptions: { module: "commonjs", target: "es2019" } }).outputText;
const m = { exports: {} };
new Function("module", "exports", "require", js)(m, m.exports, () => ({}));
const { readyView } = m.exports;
let ok = 0, bad = 0;
const check = (name, cond, info) => { if (cond) ok++; else bad++; console.log((cond ? "PASS " : "FAIL ") + name + (cond ? "" : "  " + JSON.stringify(info))); };

const S = 1000, U = S + 60; // started at 1000, the website's window to 1060
let v = readyView(U, S, S);
check("start: 30 on the screen", v.shown === 30 && v.total === 30 && !v.due, v);
v = readyView(U, S, S + 1.5); check("1.5 s later: 29", v.shown === 29, v);
v = readyView(U, S, S + 15); check("15 s later: 20", v.shown === 20, v);
v = readyView(U, S, S + 30); check("30 s later: 10", v.shown === 10, v);
v = readyView(U, S, S + 44.9); check("44.9 s: 1, not yet due", v.shown === 1 && !v.due, v);
v = readyView(U, S, S + 45); check("45 s: 0 and due", v.shown === 0 && v.due, v);
v = readyView(U, S, S + 50); check("50 s (begin not through yet): still 0 and due", v.shown === 0 && v.due, v);
let last = 31, down = true;
for (let t = S; t <= S + 45; t += 0.25) { const s = readyView(U, S, t).shown; if (s > last) down = false; last = s; }
check("never counts up", down);
// The app reopened in the middle of the wait: the same moment, the same number.
check("reopened at 20 s: 17", readyView(U, S, S + 20).shown === 17, readyView(U, S, S + 20));
// A competition's shorter window (40 s): 30 shown over 40 real, the app begins at the website's own end.
v = readyView(S + 40, S, S); check("40 s window: starts at 30", v.shown === 30 && v.total === 30, v);
v = readyView(S + 40, S, S + 40); check("40 s window: due at its end, not later", v.due && v.shown === 0, v);
// A 20 s window: 20 real seconds counted as they are.
v = readyView(S + 20, S, S); check("20 s window: 20 on the screen", v.shown === 20 && v.total === 20, v);
v = readyView(S + 20, S, S + 10); check("20 s window: real seconds", v.shown === 10, v);
// No started_at: the website's usual 60 s is taken.
v = readyView(U, 0, S); check("no start time: 30 at 60 s left", v.shown === 30, v);
v = readyView(U, 0, S + 45); check("no start time: due 15 s before the website's end", v.due, v);
check("begin is never after the website's own start", [10, 20, 30, 40, 45, 60, 90].every(w => { const end = S + w; let t = S; while (!readyView(end, S, t).due) t += 0.25; return t <= end; }));
console.log(`\n${ok} passed, ${bad} failed`);
process.exit(bad ? 1 : 0);
