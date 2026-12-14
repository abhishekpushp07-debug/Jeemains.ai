// @ts-nocheck -- run directly by Node: node --experimental-strip-types src/account/invite/rule.test.ts
// Phase 37b fake-clock tests for the invitation caps over 12 simulated IST days (REQ-884..890, Q-369/370/373).
import assert from "node:assert/strict";

import { blocked, closed, FIRST_SESSION_MS, HOUR, istDay, newer, opened, shown, START } from "./rule.ts";

const IST = 5.5 * HOUR;
const at = (day: number, h: number, m = 0) => Date.UTC(2026, 11, 1 + day, h, m) - IST; // IST wall clock → epoch
const guest = { signedIn: false, busy: false };
let n = 0;
const ok = (name: string, fn: () => void) => { fn(); n++; console.log("ok -", name); };

ok("first 2 minutes of the very first session: never", () => {
  let s = opened(START, at(0, 9));
  assert.equal(blocked(s, at(0, 9, 1), guest), "first-session");
  assert.equal(blocked(s, at(0, 9) + FIRST_SESSION_MS, guest), null);
  s = opened(s, at(3, 9)); // a later session does not restart it
  assert.equal(blocked(s, at(3, 9, 0), guest), null);
});

ok("signed in: never; mid-game / mid-story: never", () => {
  const s = opened(START, at(0, 8));
  assert.equal(blocked(s, at(0, 10), { signedIn: true, busy: false }), "signed-in");
  assert.equal(blocked(s, at(0, 10), { signedIn: false, busy: true }), "busy");
});

ok("1 a day by default: an 'Abhi nahi' ends the day; the next IST day it may show again", () => {
  let s = shown(opened(START, at(0, 8)), at(0, 10));
  s = closed(s, "abhi", at(0, 10, 1));
  assert.equal(blocked(s, at(0, 15), guest), "abhi-nahi-today");
  assert.equal(blocked(s, at(0, 23, 59), guest), "abhi-nahi-today");
  assert.equal(blocked(s, at(1, 0, 0) + 0, guest), null); // IST midnight, > 4 h later
});

ok("a 2nd the same day only after a soft close and 4 h; never a 3rd", () => {
  let s = shown(opened(START, at(0, 8)), at(0, 9));
  s = closed(s, "soft", at(0, 9, 1));
  assert.equal(blocked(s, at(0, 12, 59), guest), "gap");
  assert.equal(blocked(s, at(0, 13, 0), guest), null);
  s = closed(shown(s, at(0, 13, 0)), "soft", at(0, 13, 1));
  assert.equal(blocked(s, at(0, 20), guest), "max-2");
  assert.equal(blocked(s, at(1, 0, 0) + 4 * HOUR, guest), null); // the next day, 4 h after the last
});

ok("a 2nd is not allowed when the 1st is still open or was 'Abhi nahi'", () => {
  const s = shown(opened(START, at(0, 8)), at(0, 9));
  assert.equal(blocked(s, at(0, 14), guest), "max-1");
});

ok("always ≥ 4 h apart, across midnight too", () => {
  let s = shown(opened(START, at(0, 8)), at(0, 22));
  s = closed(s, "soft", at(0, 22, 1));
  assert.equal(blocked(s, at(1, 1), guest), "gap");
  assert.equal(blocked(s, at(1, 2), guest), null);
});

ok("3 'Abhi nahi' in a row → 1 every 3 days; a soft close resets it (12-day run)", () => {
  let s = opened(START, at(0, 8));
  const seen: string[] = [];
  for (let d = 0; d < 12; d++) for (const h of [10, 15, 20]) {
    const t = at(d, h);
    if (blocked(s, t, guest) == null) { s = closed(shown(s, t), d < 8 ? "abhi" : "soft", t + 60_000); seen.push(`${d}@${h}`); }
  }
  // days 0,1,2 (3 taps) → slowed: next on day 5, then day 8; day 8's soft close restores 1 a day (+ soft 2nds)
  assert.deepEqual(seen.slice(0, 5), ["0@10", "1@10", "2@10", "5@10", "8@10"]);
  assert.deepEqual(seen.slice(5), ["8@15", "9@10", "9@15", "10@10", "10@15", "11@10", "11@15"]);
  for (const d of [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]) assert.ok(seen.filter((x) => x.startsWith(`${d}@`)).length <= 2);
});

ok("offline: the rule needs no network; counters survive a restart (pure state)", () => {
  let s = shown(opened(START, at(0, 8)), at(0, 9));
  const saved = JSON.parse(JSON.stringify(closed(s, "abhi", at(0, 9, 1)))); // written to the device, read back
  assert.equal(blocked(saved, at(0, 18), guest), "abhi-nahi-today");
});

ok("server mirror: the copy that has seen more wins, so a merge carries the state once", () => {
  const dev = closed(shown(opened(START, at(0, 8)), at(2, 9)), "abhi", at(2, 9, 1));
  const srv = closed(shown(opened(START, at(0, 8)), at(1, 9)), "soft", at(1, 9, 1));
  assert.equal(newer(dev, srv), dev);
  assert.equal(newer(srv, dev), dev);
  assert.equal(newer(newer(dev, srv), srv), dev); // merging twice changes nothing
});

ok("IST day boundary", () => {
  assert.equal(istDay(at(0, 23, 59)), "2026-12-01");
  assert.equal(istDay(at(1, 0, 0)), "2026-12-02");
});

console.log(`${n} passed`);
