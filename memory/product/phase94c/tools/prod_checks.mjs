// Phase 94c (copied from 94b) Q-9421 / Q-9422 / JRN-9438 on the PRODUCTION web build (expo export, served locally on :8094, SPA fallback):
// 1) the flag off (default): /match and /match/play end on Home;
// 2) flag on (stored match.enabled): setup -> tap Play -> board interactive (warm pack cache) timing;
// 3) 30 swipes on a real board crowded to 20+ tiles by real play, rAF frame deltas -> dropped frames. 3 runs.
import { createRequire } from 'module';
import fs from 'fs';
import http from 'http';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const ROOT = process.env.ROOT || '/root/p94c/ex', PORT = 8094, B = `http://127.0.0.1:${PORT}`;
const types = { '.js': 'application/javascript', '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.json': 'application/json', '.webp': 'image/webp' };
const srv = http.createServer((q, r) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(ROOT, 'index.html'); r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(PORT);
const b = await chromium.launch();
const res = { unreachable: {}, start: [], perf: [] };
const ctxOf = async (flag) => { const c = await b.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'dark' }); await c.addInitScript((flag) => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify('dark')); localStorage.setItem('match.coach.v1', 'true'); if (flag) localStorage.setItem('match.enabled', 'true'); }, flag); return c; };
for (const u of ['/match', '/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=20']) {
  const c = await ctxOf(false), p = await c.newPage(); await p.goto(B + u); await p.waitForTimeout(7000);
  res.unreachable[u] = { finalPath: new URL(p.url()).pathname, board: await p.locator('[data-testid="match-board"]').count(), home: await p.locator('[data-testid="home-screen"]').count() };
  await c.close();
}
const swipe = async (p, dir) => { if (!(await p.getByTestId("match-board").count())) return; const box = await p.getByTestId('match-board').boundingBox(); const cx = box.x + box.width / 2, cy = box.y + box.height / 2, d = 90; const [dx, dy] = { up: [0, -d], down: [0, d], left: [-d, 0], right: [d, 0] }[dir]; await p.mouse.move(cx, cy); await p.mouse.down(); for (let i = 1; i <= 4; i++) await p.mouse.move(cx + (dx * i) / 4, cy + (dy * i) / 4); await p.mouse.up(); };
const count = (p) => p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.dataset.testid)).length);
for (let run = 0; run < 3; run++) {
  const c = await ctxOf(true), p = await c.newPage();
  // warm the pack cache once, then time setup -> Play -> board
  await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=45`); await p.getByTestId('match-board').waitFor({ timeout: 60000 });
  await p.goto(`${B}/match?subject=physics`); await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').waitFor({ timeout: 60000 }); await p.waitForTimeout(1200);
  await p.getByTestId('match-chapter-jee-phy-11-laws-of-motion').click(); await p.waitForTimeout(300);
  await p.evaluate(() => { window.__op = []; let last = performance.now(); const f = (t) => { window.__op.push(t - last); last = t; if (window.__op.length < 400) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const t0 = Date.now(); await p.getByTestId('match-play').click(); await p.locator('[data-testid="match-tile-0-0"], [data-testid^="match-tile-"]').first().waitFor({ timeout: 20000 });
  res.start.push(Date.now() - t0);
  // the perf board: a direct L45 round (4-set deck, 74 s) - its opening deal measured from the first tile
  await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=45`, { waitUntil: 'commit' });
  await p.evaluate(() => { window.__op = []; let last = performance.now(); const f = (t) => { window.__op.push(t - last); last = t; if (window.__op.length < 600) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  await p.locator('[data-testid^="match-tile-"]').first().waitFor({ timeout: 30000 });
  // the perf board: a direct L45 round (4-set deck, 74 s) - its opening deal measured from the first tile
  await p.goto(`${B}/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=45`, { waitUntil: 'commit' });
  await p.evaluate(() => { window.__op = []; let last = performance.now(); const f = (t) => { window.__op.push(t - last); last = t; if (window.__op.length < 600) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  await p.locator('[data-testid^="match-tile-"]').first().waitFor({ timeout: 30000 });
  await p.evaluate(() => { window.__op0 = window.__op.length; }); await p.waitForTimeout(1100); // the opening deal's staggered pop-in
  const op = await p.evaluate(() => window.__op.slice(window.__op0, window.__op0 + 60));
  (res.opening ??= []).push({ run, tiles: await count(p), frames: op.length, dropped: op.reduce((n, d) => n + Math.max(0, Math.round(d / 16.67) - 1), 0), longest: Math.round(Math.max(...op)) });
  const ds = ['left', 'up', 'right', 'down']; let x = 11 + run, k = 0;
  while (false) { x = (Math.imul(x, 1664525) + 1013904223) >>> 0; await swipe(p, ds[x >>> 30]); await p.waitForTimeout(40); k++; if (await p.locator('[data-testid="match-results"]').count()) break; }
  const tilesAtStart = await count(p);
  await p.evaluate(() => { window.__dt = []; let last = performance.now(); const f = (t) => { window.__dt.push(t - last); last = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  let done = 0;
  for (let i = 0; i < 30; i++) { if (await p.locator('[data-testid="match-results"]').count()) break; x = (Math.imul(x, 1664525) + 1013904223) >>> 0; await swipe(p, ds[x >>> 30]).catch(() => {}); done++; await p.waitForTimeout(160); }
  const dt = await p.evaluate(() => window.__dt.slice(2));
  res.perf.push({ run, warmupSwipes: k, tilesAtStart, swipes: done, tilesAtEnd: await count(p), moves: (await p.getByTestId('match-hud-moves').getAttribute('aria-label').catch(() => null)), frames: dt.length, dropped: dt.reduce((a, d) => a + Math.max(0, Math.round(d / 16.7) - 1), 0), longest: Math.round(Math.max(...dt)), over25: dt.filter((d) => d > 25).length });
  if (run === 0) await p.screenshot({ path: '/app/memory/product/phase94c/shots/prod_perf_board_open_v51.png' });
  await c.close();
}
await b.close(); srv.close();
fs.writeFileSync('/app/memory/product/phase94c/prod_checks_v51.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
