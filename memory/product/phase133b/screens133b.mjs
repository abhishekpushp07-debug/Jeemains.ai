// Q-13323 meter (P133b India-mid: 6x CPU + 4G 190 ms / 9 Mbps): tap -> painted (ms), 10 key screens, repeat visit, median of N.
// Copied from phase133a/screens133.mjs (CPU, network, port and the screen list changed).
// Usage: node screens133.mjs <export dir> <label> [reps=5]   (serves the dir on :8215, /api -> :8001)
// t0 = the pointerdown of the real tap (capture listener); t1 = the first animation frame after the target is visible.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL = 'run', REPS = '5', ONLY = ''] = process.argv.slice(2);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain', '.xml': 'application/xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(Number(process.env.PORT || 8216));
const B = 'http://localhost:' + (process.env.PORT || 8216);
const HOME = '[data-testid="home-tile-physics"]';
// [name, exam, setup taps before the measured one, measured tap selector, target selector]
const SCREENS = [
  ['Home', 'JEE', [], 'DEEPLINK:/home', HOME], // tabs replace history, so Home is timed as a warm open
  ['Subject', 'JEE', [], '[data-testid="home-tile-physics"]', '[data-testid="subject-totals"]'],
  ['Colleges', 'JEE', [], '[data-testid="home-tile-colleges"]', '[data-testid^="colleges-row-"]'],
  ['Match setup', 'JEE', [], 'DEEPLINK:/match', '[data-testid="match-setup"]'], // the Home bubble shares its slot with the story rings
  ['Quiz arena', 'JEE', [], '[data-testid="tab-quiz"]', '[data-testid="rf-start-button"]'],
  ['Rank', 'JEE', [], '[data-testid="tab-rank"]', '[data-testid="rank-screen"]'],
  ['Meri chances', 'NEET', [], 'DEEPLINK:/rank-neet-chances', 'TEXT:Pehle apna state chuno.'], // reached by a state pick; timed as a warm deep-link open
  ['Me', 'JEE', [], '[data-testid="home-profile-button"]', '[data-testid="me-screen"]'],
  ['Stories', 'JEE', ['[data-testid="story-ring-formula"]'], '[data-testid^="formula-ring-"]', '[data-testid="story-viewer"]'], // Home -> Formula -> a ring
  ['Formula', 'JEE', [], '[data-testid="story-ring-formula"]', '[data-testid="formula-list"]'],
  ['Battles', 'JEE', [], '[data-testid="tab-battles"]', '[data-testid="battles-screen"]'],
  ['Settings', 'JEE', [], 'DEEPLINK:/settings', '[data-testid="settings-screen"]'],
];
// on top: the element's centre hit-tests to it (a pre-built, covered screen is in the DOM but not on top)
const top = (sel) => { const shown = (e) => { for (let n = e; n && n !== document.body; n = n.parentElement) { const c = getComputedStyle(n); if (c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05) return false; } return true; };
  for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0) || !shown(e)) continue; const x = Math.min(Math.max(r.left + r.width / 2, 1), innerWidth - 1), y = Math.min(Math.max(r.top + Math.min(r.height / 2, 20), 1), innerHeight - 1); const h = document.elementFromPoint(x, y); if (h && (e === h || e.contains(h))) return true; } return false; };
const visible = (sel) => { const e = document.querySelector(sel); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0; };
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const out = {};
for (const [name, exam, setup, tap, target] of SCREENS.filter(([n]) => !ONLY || ONLY.split(',').includes(n))) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'no-preference' });
  await ctx.addInitScript(() => { addEventListener('pointerdown', () => { window.__t0 = performance.now(); }, { capture: true }); });
  const p = await ctx.newPage();
  await p.goto(`${B}/manifest.json`);
  await p.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133s-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); }, exam);
  const c = await ctx.newCDPSession(p); await c.send('Emulation.setCPUThrottlingRate', { rate: Number(process.env.CPU || 6) }); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: Number(process.env.LAT || 190), downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  const times = []; let err = null;
  const guard = setTimeout(() => { console.error(name, 'hard timeout'); process.exit(3); }, 240000);
  try {
    for (let i = 0; i < Number(REPS) + 1; i++) { // the first round warms the route (chunk + premount), then REPS measured
      await p.goto(`${B}/home`); await p.waitForFunction(visible, HOME, { timeout: 60000 }); await p.waitForTimeout(6000);
      let ms;
      const vis = target.startsWith('TEXT:') ? `(() => { const e = document.evaluate("//*[text()='${target.slice(5)}']", document, null, 9, null).singleNodeValue; if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight && r.bottom > 0; })()` : `(() => { const e = document.querySelector('${target.replace(/'/g, "\\'")}'); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && getComputedStyle(e).visibility !== 'hidden'; })()`;
      if (tap.startsWith('DEEPLINK:')) { // warm open by URL: navigation start -> target painted
        await p.goto(B + tap.slice(9), { waitUntil: 'commit' });
        await p.waitForFunction(vis, null, { timeout: 30000, polling: 16 });
        ms = await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => r(performance.now()))));
      } else { // the p106 S4 method: t0 just before the tap, t1 when the target is on screen (16 ms polling)
        for (const st of setup) { await p.locator(st).first().click(); await p.waitForTimeout(2500); }
        await p.locator(tap).first().waitFor({ state: 'attached', timeout: 30000 }); await p.locator(tap).first().scrollIntoViewIfNeeded().catch(() => undefined); await p.waitForTimeout(1200);
        const t0 = await p.evaluate(() => performance.now());
        await p.locator(tap).first().click({ noWaitAfter: true, timeout: 10000 });
        await p.waitForFunction(vis, null, { timeout: 30000, polling: 16 });
        ms = (await p.evaluate(() => performance.now())) - t0;
      }
      if (i > 0) times.push(Array.isArray(ms) ? ms.map(Math.round) : Math.round(ms));
    }
  } catch (e) { err = String(e).slice(0, 160); await p.screenshot({ path: '/tmp/p133b/fail_' + name.replace(/ /g, '_') + '.png' }).catch(() => undefined); err += ' url=' + p.url() + ' rings=' + (await p.evaluate(() => [...document.querySelectorAll('[data-testid^="story-ring-"]')].map((e) => e.dataset.testid).filter((t) => !/-(bubble|image|new|seen)/.test(t)).join(',')).catch(() => '')); }
  clearTimeout(guard);
  const s = [...times].sort((a, b) => a - b);
  out[name] = { median: s.length ? s[Math.floor(s.length / 2)] : null, runs: times, err };
  console.error(name, JSON.stringify(out[name]));
  await ctx.close();
}
fs.writeFileSync(`/app/memory/product/phase133b/screens_${LABEL}.json`, JSON.stringify(out, null, 1));
console.log(JSON.stringify(Object.fromEntries(Object.entries(out).map(([k, v]) => [k, v.median]))));
await browser.close(); srv.close();
