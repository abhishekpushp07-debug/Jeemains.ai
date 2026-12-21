// Phase 94a JRN-9407 + Q-9402 on the production web build (expo export, served locally on :8093):
// 1) /match, /match/play and /match?subject=physics are unreachable (sent Home) with the flag off (the default);
//    Home still renders. Screenshots of what a student sees.
// 2) With the `match.enabled` flag on (stored true), setup opens; scroll trace: 50 chapters (Physics + Chemistry, all
//    selected) at 390x844, 3 runs of a scripted wheel scroll down and back up; dropped frames from rAF deltas.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'http://127.0.0.1:8093';
const OUT = '/app/memory/product/phase94/shots';
const b = await chromium.launch();
const res = { unreachable: {}, scroll: [] };
for (const path of ['/match', '/match?subject=physics', '/match/play?exam=JEE&chapter_ids=jee-phy-11-laws-of-motion&level=5', '/design-lab']) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'dark' });
  await ctx.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify('dark')); });
  const p = await ctx.newPage();
  await p.goto(B + path); await p.waitForTimeout(7000);
  const ids = await p.evaluate(() => [...document.querySelectorAll('[data-testid]')].map((e) => e.dataset.testid));
  res.unreachable[path] = { finalPath: new URL(p.url()).pathname, matchSetup: ids.includes('match-setup'), matchPlay: ids.includes('match-play-screen'), homeShown: ids.some((t) => t.startsWith('home-')), sample: ids.filter((t) => t.startsWith('home-')).slice(0, 3) };
  if (path === '/match') await p.screenshot({ path: `${OUT}/prod_match_unreachable.png` });
  await ctx.close();
}
for (let run = 0; run < 3; run++) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'dark' });
  await ctx.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify('dark')); localStorage.setItem('match.enabled', JSON.stringify(true)); });
  const p = await ctx.newPage();
  await p.goto(`${B}/match?subject=physics,chemistry`);
  await p.getByTestId('match-select-all').waitFor({ timeout: 60000 }); await p.waitForTimeout(2500);
  await p.getByTestId('match-select-all').click(); await p.waitForTimeout(1500);
  const rows = await p.evaluate(() => document.querySelectorAll('[data-testid^="match-chapter-"]:not([data-testid$="-badge"])').length);
  await p.evaluate(() => { window.__dt = []; let last = performance.now(); const f = (t) => { window.__dt.push(t - last); last = t; if (window.__dt.length < 100000) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  await p.mouse.move(195, 400);
  const t0 = Date.now();
  for (let i = 0; i < 60; i++) { await p.mouse.wheel(0, 90); await p.waitForTimeout(16); }
  const top = await p.evaluate(() => document.querySelector('[data-testid="match-scroll"]')?.scrollTop ?? null);
  for (let i = 0; i < 60; i++) { await p.mouse.wheel(0, -90); await p.waitForTimeout(16); }
  const back = await p.evaluate(() => document.querySelector('[data-testid="match-scroll"]')?.scrollTop ?? null);
  await p.waitForTimeout(500);
  const dt = await p.evaluate(() => window.__dt.slice(1));
  const scrolled = await p.evaluate(() => { const s = document.querySelector('[data-testid="match-scroll"]'); return s ? s.scrollHeight - s.clientHeight : null; });
  const dropped = dt.reduce((a, d) => a + Math.max(0, Math.round(d / 16.7) - 1), 0);
  res.scroll.push({ run, rows, scrollRange: scrolled, scrollTopAtBottom: top, scrollTopAfterUp: back, frames: dt.length, dropped, longest: Math.round(Math.max(...dt)), over25: dt.filter((d) => d > 25).length, ms: Date.now() - t0, count: await p.getByTestId('match-count').textContent() });
  if (run === 0) await p.screenshot({ path: `${OUT}/prod_flag_on_50_chapters.png` });
  await ctx.close();
}
await b.close();
fs.writeFileSync('/app/memory/product/phase94/prod_checks.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
