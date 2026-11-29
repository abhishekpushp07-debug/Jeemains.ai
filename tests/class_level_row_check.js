// Chapter-wise list: the website's own class_level comes first, the app's list is the fallback (frontend/src/classLevel.ts
// `rowClass`). Also: every chapter-wise row the live website gives TEST account A today (none carries class_level) gets
// exactly the class it got before this change, so nothing moves for students.
// Run: node /app/tests/class_level_row_check.js   (reads /tmp/class_rows.json when present: written by
// `python3 /app/tests/class_level_peek.py --save`). Nothing is written anywhere else. Exit code 1 when a check fails.
const ts = require("/app/frontend/node_modules/typescript");
const fs = require("fs");
const src = fs.readFileSync("/app/frontend/src/classLevel.ts", "utf8");
const js = ts.transpileModule(src, { compilerOptions: { module: "commonjs", target: "es2019", esModuleInterop: true } }).outputText;
const book = JSON.parse(fs.readFileSync("/app/frontend/src/classLevels.json", "utf8"));
const stand = {
  react: { useSyncExternalStore: (_sub, get) => get() },
  "@/src/api/client": { BACKEND: "", appSwitches: () => null, onAppSwitches: () => () => {} },
  "./classLevels.json": book,
};
const m = { exports: {} };
new Function("module", "exports", "require", js)(m, m.exports, (name) => stand[name] || require(name));
const S = m.exports;

let bad = 0;
function check(name, ok, detail = "") { if (!ok) bad++; console.log((ok ? "PASS " : "FAIL ") + name + (detail !== "" ? " | " + detail : "")); }

const P = "Physics", J = "jee-main";
const kin = "02 Kinematics", ray = "Ray Optics and Optical Instruments"; // the app's list: Kinematics 11, Ray Optics 12
check("the app's list still knows the two chapters used here", S.classOf(J, P, kin) === 11 && S.classOf(J, P, ray) === 12);
// 1. the website says nothing (as today): the app's list decides
for (const none of [undefined, null, "", " ", 0, "abc", 13, "XI", "11th", {}, [], true, NaN])
  check(`class_level ${JSON.stringify(none)} -> the app's list`, S.rowClass(J, P, { title: kin, class_level: none }) === 11 && S.rowClass(J, P, { title: ray, class_level: none }) === 12);
check("no class_level key at all -> the app's list", S.rowClass(J, P, { title: kin }) === 11);
// 2. the website says 11 or 12: that wins, as a number or as text
for (const [given, want] of [[12, 12], ["12", 12], [" 12 ", 12], ["Class 12", 12], ["class 12", 12], [11, 11], ["11", 11], ["CLASS 11", 11], [11.0, 11]])
  check(`class_level ${JSON.stringify(given)} wins over the app's list`, S.rowClass(J, P, { title: kin, class_level: given }) === want && S.rowClass(J, P, { title: ray, class_level: given }) === want);
check("website 12 moves an app-Class-11 chapter to Class 12", S.rowClass(J, P, { title: kin, class_level: 12 }) === 12);
check("website 11 moves an app-Class-12 chapter to Class 11", S.rowClass(J, P, { title: ray, class_level: "11" }) === 11);
// 3. a chapter neither knows stays without a class (shown under Other, never hidden)
check("unknown to both -> no class (Other)", S.rowClass(J, P, { title: "A chapter nobody knows", class_level: null }) === null);
check("unknown name, website says 12 -> 12", S.rowClass(J, P, { title: "A chapter nobody knows", class_level: 12 }) === 12);
check("no title and no class_level -> no class", S.rowClass(J, P, {}) === null);
// 4. other exams: tabs only when the list names the exam; a row's class_level still reads
check("BITSAT is not split into tabs until the server's list names it", !S.hasClasses("bitsat", "Physics") && !S.hasClasses("comedk", "Physics"));
check("a BITSAT row with class_level 11 reads 11 (used only once BITSAT is named)", S.rowClass("bitsat", P, { title: "Units", class_level: 11 }) === 11);
// 5. the live rows of today: same class as before for every one
if (fs.existsSync("/tmp/class_rows.json")) {
  const rows = JSON.parse(fs.readFileSync("/tmp/class_rows.json", "utf8"));
  const moved = rows.filter((r) => S.rowClass(r.exam, r.subject, r) !== S.classOf(r.exam, r.subject, String(r.title || "")));
  const withLevel = rows.filter((r) => r.class_level !== undefined && r.class_level !== null);
  check(`live rows: ${rows.length} read, ${withLevel.length} carry class_level, none moves unless the website says so`, rows.length > 0 && moved.length === withLevel.filter((r) => S.rowClass(r.exam, r.subject, r) !== S.classOf(r.exam, r.subject, String(r.title || ""))).length,
    moved.slice(0, 3).map((r) => r.title).join("; "));
} else console.log("SKIP live rows (run python3 /app/tests/class_level_peek.py --save first)");
console.log(bad ? `${bad} FAILED` : "ALL PASS");
process.exit(bad ? 1 : 0);
