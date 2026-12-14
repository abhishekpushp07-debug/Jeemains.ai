// Phase 42c (REQ-1030): search stays under 50 ms with 400+ colleges a stream. node --test src/colleges/search.perf.test.mjs
// (COLLEGES_INDEX=<engineering index.json>): the real index is copied up to 900 rows (TEST copies), and every query,
// including the first (cold) one, is timed. Run by backend/tests/test_phase42c_search.py.
import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { rank } from "./search.ts";

const real = JSON.parse(fs.readFileSync(process.env.COLLEGES_INDEX, "utf8")).colleges;
const rows = [...real];
for (let i = 0; rows.length < 900; i++) { const c = real[i % real.length]; rows.push({ ...c, id: `${c.id}-copy-${i}`, aliases: [] }); }

test("900 colleges: every query under 50 ms, the first one too", () => {
  const qs = ["iitb", "IIT Bombay", "nit trichy", "r v", "aiims delhi", "cmc", "mumbai", "engineering college", "zzzz", "k"];
  for (const q of qs) {
    const t = performance.now();
    rank(rows, q);
    const ms = performance.now() - t;
    assert.ok(ms < 50, `"${q}" took ${ms.toFixed(1)} ms`);
  }
});
test("medical aliases come from the index", () => {
  const med = [{ id: "m1", name: "All India Institute of Medical Sciences, Delhi", short: "AIIMS Delhi", city: "New Delhi", aliases: ["aiimsdelhi", "aiimsnewdelhi", "aiims"] },
    { id: "m2", name: "Christian Medical College", short: "CMC Vellore", city: "Vellore", aliases: ["cmcvellore", "cmc"] },
    { id: "m3", name: "King George's Medical University", short: "KGMU", city: "Lucknow", aliases: ["kgmu"] }];
  assert.equal(rank(med, "AIIMS Delhi")[0].id, "m1"); assert.equal(rank(med, "cmc vellore")[0].id, "m2"); assert.equal(rank(med, "KGMU")[0].id, "m3");
});
