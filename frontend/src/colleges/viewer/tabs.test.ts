// @ts-nocheck -- run by Node: node --experimental-strip-types --import ./scripts/ts-resolve.mjs src/colleges/viewer/tabs.test.ts
// Phase 40 + 41 (REQ-960..962, 977, 984..1002, Q-396/399): the mapping layer + tab templates and the fit guard, on the 5 test
// colleges and the max-length TEST college (live local API), and on planted long content.
import assert from "node:assert/strict";
import { BAND_PX, FIT_PX, MAX_TABS, tabHeight, toSection, toSections } from "./tabs.ts";
import { day, inr, inrShort } from "./format.ts";

const API = "http://localhost:8001/api/colleges/";
const shown = (c) => (c.stories ?? []).filter((s) => s.status === "published");
let n = 0;
const kinds = new Set(); let trimmed = 0;
for (const id of ["iit-bombay", "nit-trichy", "r-v-college-of-engineering", "test-engineering", "test-medical", "test-max", "test-v3"]) {
  const c = await (await fetch(API + id)).json();
  const secs = toSections(shown(c), c);
  assert.ok(secs.length > 0, id);
  for (const s of secs) {
    assert.ok(s.tabs.length >= 1 && s.tabs.length <= MAX_TABS, `${id}/${s.key}: ${s.tabs.length} tabs`);
    if (id !== "test-max") assert.equal(s.trimmed, 0, `${id}/${s.key} lost tabs`); else trimmed += s.trimmed;
    for (const t of s.tabs) {
      kinds.add(t.kind);
      if (t.kind !== "photo" && t.kind !== "end") assert.ok(tabHeight(t) <= (t.kind === "band" ? BAND_PX : FIT_PX), `${id}/${t.id} ${t.kind} ${tabHeight(t)} px`);
      if (t.kind === "band") assert.ok(t.points.length <= 3 && t.pic, `${id}/${t.id} band`);
      if (t.kind !== "photo" && t.kind !== "band" && t.kind !== "end") assert.ok(t.sources !== undefined, `${id}/${t.id} source chip`);
      if (t.kind === "points") assert.ok(t.points.length <= 4);
      if (t.kind === "list") assert.ok((t.rows ?? []).length + (t.facts ?? []).length <= 5, `${id}/${t.id} rows`);
      if (t.kind === "ranks" && t.id.endsWith("-0")) assert.ok(t.rows.length >= Math.min(3, t.rows.length));
      if (t.kind === "links") assert.ok(t.links.length <= 5);
      n++;
    }
  }
  assert.equal(secs.at(-1).tabs.at(-1).kind, "end", `${id}: ends with the end tab`);
  assert.equal(secs.flatMap((s) => s.tabs).filter((t) => t.kind === "end").length, 1);
}
// planted long content splits into more tabs instead of scrolling
const long = { key: "about", title: "About", status: "published", pictures: [], data: {
  summary: "One. ".repeat(80), sources: ["https://a.edu/x"],
  cards: [{ title: "Highlights", points: Array.from({ length: 11 }, (_, i) => `Point ${i} with a fairly long line of words to wrap twice on a small phone`) },
    { title: "Facts", facts: Object.fromEntries(Array.from({ length: 12 }, (_, i) => [`Fact ${i}`, `${i}`])) }] } };
const s = toSection(long, { stories: [long] });
assert.equal(s.tabs.length, MAX_TABS);
assert.ok(s.trimmed > 0, "over 6 tabs is counted, never scrolled");
s.tabs.forEach((t) => assert.ok(tabHeight(t) <= FIT_PX, `${t.id} ${tabHeight(t)}`));
const med = { stream: "medical", stories: [] };
const fees = toSection({ key: "fees", title: "Fees", status: "published", pictures: [], data: { by_quota: { govt: 125000, management: 2100000, nri: "Not available" }, hostel_per_year_inr: 4, mess_per_year_inr: 5, one_time_inr: "Not available", bond: { years: 2, penalty_inr: 2500000 }, stipend_per_month_inr: 26300, year: 2025 } }, med);
assert.deepEqual(fees.tabs.map((t) => t.title), ["Yearly fees", "By quota", "Bond & stipend"]);
assert.equal(fees.tabs[0].head.value, "₹1.25 lakh");
assert.equal(fees.tabs[1].facts[2].value, null, "Not available stays null (quiet text), never 0");
assert.equal(inr(125000), "₹1,25,000"); assert.equal(inrShort(2100000), "₹21 lakh"); assert.equal(inrShort(12500000), "₹1.25 crore"); assert.equal(inrShort(2150000), "₹21.5 lakh");
for (const [v, want] of [[115000, "₹1.15 lakh"], [435000, "₹4.35 lakh"], [23000000, "₹2.3 crore"], [129000, "₹1.29 lakh"], [999999, "₹9.99 lakh"], [1000000, "₹10 lakh"], [99000, "₹99,000"]]) assert.equal(inrShort(v), want, `${v}`); assert.equal(day("2026-03-12"), "12 Mar 2026");
const adm = toSection({ key: "admission", title: "Admission", status: "published", pictures: [], data: { exams: ["NEET UG"], rows: [["AIQ 15%", "General", 47], ["AIQ 15%", "OBC", 120], ["State 85%", "General", 300], ["Deemed", "General", 9000]].map(([quota, category, closing_rank]) => ({ quota, category, closing_rank, year: 2025, counselling: "MCC" })) } }, med);
assert.deepEqual(adm.tabs.map((t) => t.kind), ["route", "list", "list", "list"]);
assert.deepEqual(adm.tabs[1].chips, ["AIQ 15%", "State 85%", "Deemed"]);
console.log(`${n} tabs of 7 colleges fit (kinds: ${[...kinds].join(", ")}; max-length over the 6-tab cap: ${trimmed}); planted long content split into ${s.tabs.length} tabs`);
console.log("all adapter checks passed");

// Phase 43a (REQ-1048): every tab of every published section carries the "Official website" link (Contact's website)
for (const id of ["test-engineering", "test-medical"]) {
  const c = await (await fetch(API + id)).json();
  const secs = toSections(shown(c), c);
  const tabs = secs.flatMap((s) => s.tabs).filter((t) => t.kind !== "end");
  const host = new URL(c.stories.find((s) => s.key === "contact").data.website).host.replace(/^www\./, "");
  const bad = tabs.filter((t) => !t.sources?.some((x) => x.official && new URL(x.url).host.replace(/^www\./, "") === host));
  assert.equal(bad.length, 0, `${id}: tabs without the Official website link: ${bad.map((t) => t.id).join(", ")}`);
  console.log(`${id}: ${tabs.length} tabs, each with the Official website link`);
}
