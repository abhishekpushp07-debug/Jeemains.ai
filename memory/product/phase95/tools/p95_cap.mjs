// Phase 95 fix: the 600-entry cap (backend rounds.py MAX_ENTRIES). A long round driven by __matchAuto (85 ms swipes)
// must close at exactly 600 committed entries and still come back verified (before: 681 entries -> 422 bad_moves).
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'http://localhost:3000', LEVEL = Number(process.argv[2] || 100);
const b = await chromium.launch(); const c = await b.newContext({ viewport: { width: 390, height: 844 } });
await c.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.coach.v1', 'true'); localStorage.setItem('match.decor.v1', 'true'); localStorage.setItem('match.portal.dev', 'true'); });
const p = await c.newPage(); let fin = null;
p.on('response', async (r) => { if (/\/sessions\/[^/]+\/finish$/.test(r.url())) { let body = null; try { body = JSON.parse(r.request().postData() || 'null'); } catch { /* */ } fin = { status: r.status(), entries: body?.log?.moves?.length, answer: (await r.text().catch(() => '')).slice(0, 200) }; } });
await p.goto(`${B}/match/play?chapter_ids=jee-chem-11-redox-reactions&level=${LEVEL}`); await p.getByTestId('match-board').waitFor({ timeout: 180000 });
const t0 = Date.now();
while (Date.now() - t0 < 280000 && !(await p.getByTestId('match-results').count())) { await p.evaluate(() => globalThis.__matchAuto?.(60)); await p.waitForTimeout(5200); }
await p.getByTestId('match-results').waitFor({ timeout: 30000 }); await p.waitForTimeout(2500);
const out = { level: LEVEL, seconds: Math.round((Date.now() - t0) / 1000), verified: (await p.getByTestId('match-results-verified').innerText().catch(() => '')).trim(), finish: fin, invariant: await p.evaluate(() => globalThis.__matchInvariant ?? null) };
console.log(JSON.stringify(out)); fs.writeFileSync('/app/memory/product/phase95/check_p2_cap600.json', JSON.stringify(out, null, 1));
await b.close();
