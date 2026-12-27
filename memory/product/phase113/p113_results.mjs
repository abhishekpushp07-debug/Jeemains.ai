// Phase 113 (REQ-11309): results open time at 4x CPU. Dev bundle (the dev seams __matchTimeout / __matchAuto and the
// performance marks exist only in __DEV__): a real server round is played to its end, then
//   over -> paint  = the round's last move to the results screen's first frame (includes the server verify call)
//   ready -> paint = the verified result in hand to the first frame (the screen's own render cost)
// node p113_results.mjs [base=http://localhost:3000] [runs=5]
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [BASE = 'http://localhost:3000', RUNS = '5'] = process.argv.slice(2);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 } }); const p = await ctx.newPage();
await p.goto(`${BASE}/manifest.json`).catch(() => {});
await p.evaluate(() => { for (const [k, v] of [['witcards.exam', 'JEE'], ['match.guide.v1', true], ['match.coach.v1', true], ['match.coach.decor.v2', true]]) localStorage.setItem(k, JSON.stringify(v)); });
const url = `${BASE}/match/play?exam=JEE&subjects=physics&chapter_ids=jee-phy-11-units-and-measurement&level=1&names=${encodeURIComponent(JSON.stringify({ 'jee-phy-11-units-and-measurement': 'Units and Measurement' }))}`;
const cdp = await ctx.newCDPSession(p);
const out = [];
for (let i = 0; i < Number(RUNS); i++) {
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await p.goto(url); await p.waitForSelector('[data-testid^="match-tile-"]', { timeout: 90000 }); await p.waitForTimeout(1500);
  await p.evaluate(() => performance.clearMarks());
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.evaluate(() => window.__matchAuto?.(12)); await p.waitForTimeout(2500); // a few real entries, so the log is a real round
  for (let k = 0; k < 16; k++) { if (await p.$('[data-testid="match-results"]')) break; await p.evaluate(() => window.__matchTimeout?.()); await p.waitForTimeout(400); await p.evaluate(() => window.__matchAuto?.(1)); await p.waitForTimeout(700); }
  if (!(await p.$("[data-testid=\"match-results\"]"))) { console.log("NO RESULTS", (await p.evaluate(() => document.body.innerText)).slice(0, 300).replace(/\n/g, " | "), await p.evaluate(() => typeof window.__matchTimeout + " " + typeof window.__matchAuto)); continue; } await p.waitForTimeout(800);
  const m = await p.evaluate(() => Object.fromEntries(['m113-over', 'm113-ready', 'm113-paint'].map((n) => [n, performance.getEntriesByName(n).at(-1)?.startTime ?? null])));
  const verified = await p.evaluate(() => document.querySelector('[data-testid="match-results"]')?.innerText.includes('Not verified') ? 'not verified (dev timer seam)' : 'verified');
  const r = { overToPaint: Math.round(m['m113-paint'] - m['m113-over']), readyToPaint: Math.round(m['m113-paint'] - m['m113-ready']), verified };
  out.push(r); console.log(JSON.stringify(r));
}
const med = (k) => out.map((r) => r[k]).sort((a, b) => a - b)[Math.floor(out.length / 2)];
console.log(JSON.stringify({ runs: out.length, median_over_to_paint_ms: med('overToPaint'), median_ready_to_paint_ms: med('readyToPaint'), max_over_to_paint_ms: Math.max(...out.map((r) => r.overToPaint)) }));
await b.close();
