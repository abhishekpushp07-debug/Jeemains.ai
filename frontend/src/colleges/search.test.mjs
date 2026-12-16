// Phase 32 search cases, on the real index. node --test src/colleges/search.test.mjs (COLLEGES_INDEX=<index.json>)
// Run by backend/tests/test_phase32_search.py, which fetches the live index first.
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { rank, score } from "./search.ts";

const rows = JSON.parse(fs.readFileSync(process.env.COLLEGES_INDEX, "utf8")).colleges;
const top = (q, n = 1) => rank(rows, q).slice(0, n).map((c) => c.id);
const first = (q, id) => assert.equal(top(q)[0], id, `"${q}" → ${top(q, 3)}`);

test("space / punctuation insensitive", () => {
  for (const q of ["rv", "RV", "r v", "r.v.", "R V College", "rv college"]) first(q, "r-v-college-of-engineering");
  first("iitb", "iit-bombay"); first("IIT B", "iit-bombay"); first("iit-bombay", "iit-bombay");
  first("nitt", "nit-trichy"); first("nit trichy", "nit-trichy"); first("trichy", "nit-trichy");
});
test("acronyms and well-known short forms", () => {
  first("rvce", "r-v-college-of-engineering"); first("RVCE", "r-v-college-of-engineering");
  first("bmsce", "bms-college-of-engineering"); first("iitd", "iit-delhi"); first("iitm", "iit-madras");
  first("nitk", "nit-surathkal"); first("iitbhu", "iit-bhu-varanasi"); first("bhu", "iit-bhu-varanasi");
  first("dtu", "dtu-delhi"); first("bits pilani", "bits-pilani"); first("bits", "bits-pilani");
  assert.deepEqual(new Set(top("bits", 3)), new Set(["bits-pilani", "bits-goa", "bits-hyderabad"]));
});
test("ranking: exact / acronym > word prefix > substring", () => {
  const r = rows.find((c) => c.id === "iit-bombay");
  assert.equal(score(r, "iitb"), 3); assert.equal(score(r, "bomb"), 2); assert.equal(score(r, "ombay"), 1); assert.equal(score(r, "zzz"), 0);
  const res = rank(rows, "iitb"); const s = res.map((c) => score(c, "iitb"));
  assert.deepEqual(s, [...s].sort((a, b) => b - a)); assert.ok(res.length > 3, "the other IIT B… still listed");
});
test("single letters only count joined", () => {
  for (const c of rank(rows, "a")) assert.ok(score(c, "a") >= 2, `${c.id} matched "a" as a mere substring`);
  assert.ok(rank(rows, "x y z").length < 5);
});
test("empty query keeps every row in index order, and old cached rows without aliases still match", () => {
  assert.equal(rank(rows, "").length, rows.length); assert.equal(rank(rows, "  ")[0].id, rows[0].id);
  const old = rows.map(({ aliases, ...c }) => c); assert.equal(rank(old, "rv")[0].id, "r-v-college-of-engineering");
});
test("fast: a keystroke over all rows stays far under 50 ms", () => {
  const qs = ["r", "rv", "rvc", "iitb", "nit t", "bangalore", "college of engineering", "bits"]; rank(rows, "warm");
  const t0 = performance.now(); for (let k = 0; k < 10; k++) for (const q of qs) rank(rows, q + k);
  const per = (performance.now() - t0) / (10 * qs.length); assert.ok(per < 10, `${per.toFixed(2)} ms per keystroke`); console.log(`per keystroke: ${per.toFixed(2)} ms`);
});
test("Phase 43b pilot names (REQ-1072)", () => {
  first("VIT", "vellore-institute-of-technology-vellore"); first("vit vellore", "vellore-institute-of-technology-vellore");
  assert.ok(top("vit", 5).includes("vemana-institute-of-technology"), "Vemana keeps its own initials");
  first("Vellore Institute of Technology", "vellore-institute-of-technology-vellore");
});
test("Phase 43b medical pilot names (REQ-1072)", () => {
  const med = process.env.COLLEGES_INDEX_MED ? JSON.parse(fs.readFileSync(process.env.COLLEGES_INDEX_MED, "utf8")).colleges : null;
  if (!med) return;
  const m1 = (q, id) => assert.equal(rank(med, q)[0]?.id, id, `"${q}"`);
  for (const q of ["AIIMS Delhi", "aiims new delhi", "AIIMS"]) m1(q, "aiims-delhi-new-delhi");
  for (const q of ["Madras Medical College", "MMC", "mmc chennai"]) m1(q, "madras-medical-college-and-government-general-hospital-chenn");
});
