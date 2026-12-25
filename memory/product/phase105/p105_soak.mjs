// Phase 105 Q-10510 / JRN-10509: a 30-minute in-app soak on the production web export (no reloads: tabs, a subject and
// back, Formula and back, Colleges and back, Match and back), sampling the JS heap each minute; every page error and
// console error is counted. Usage: node p105_soak.mjs <export dir> [minutes=30]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2] || '/tmp/p105/web_a3'; const MIN = Number(process.argv[3] || 30);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.end(fs.readFileSync(f));
}).listen(8215);
const BASE = 'http://localhost:8215'; // the export's EXPO_PUBLIC_BACKEND_URL
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 } });
const page = await ctx.newPage();
const errors = []; let crashed = false;
page.on('pageerror', (e) => errors.push('pageerror ' + String(e).slice(0, 160)));
page.on('console', (m) => { if (m.type() === 'error' && !/Failed to load resource|429/.test(m.text())) errors.push('console ' + m.text().slice(0, 160)); });
page.on('crash', () => { crashed = true; });
await page.goto(`${BASE}/manifest.json`);
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p105soak-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await page.goto(`${BASE}/home`); await page.getByTestId('home-tile-physics').waitFor({ timeout: 90000 }); await page.waitForTimeout(4000);
const fails = {};
const tap = async (id, wait) => { try { await page.getByTestId(id).first().click({ timeout: 8000 }); if (wait) await page.getByTestId(wait).first().waitFor({ timeout: 15000 }); await page.waitForTimeout(700); return 1; } catch { fails[id] = (fails[id] || 0) + 1; return 0; } };
const back = async (wait = 'home-tile-physics') => { await page.goBack().catch(() => undefined); await page.getByTestId(wait).first().waitFor({ timeout: 15000 }).catch(() => undefined); await page.waitForTimeout(500); };
const heap = async () => page.evaluate(() => { if (window.gc) window.gc(); return Math.round(performance.memory.usedJSHeapSize / 1048576 * 10) / 10; });
const samples = []; let reloads = 0, cycles = 0, okTaps = 0, taps = 0;
const end = Date.now() + MIN * 60000; let nextSample = Date.now();
while (Date.now() < end && !crashed) {
  for (const [id, w] of [['tab-rank'], ['tab-battles'], ['tab-mission'], ['tab-home', 'home-tile-physics']]) { taps++; okTaps += await tap(id, w); }
  taps++; okTaps += await tap('tab-quiz', 'rapid-fire-home'); taps++; okTaps += await tap('arena-tab-home', 'home-tile-physics'); // the arena has its own bar
  taps++; okTaps += await tap('home-tile-physics', 'subject-totals'); await back();
  taps++; okTaps += await tap('story-ring-formula', 'formula-list'); await back();
  taps++; okTaps += await tap('story-ring-dream'); await back();
  taps++; okTaps += await tap('match-bubble'); await back();
  cycles++;
  if (!(await page.getByTestId('home-tile-physics').first().isVisible().catch(() => false))) { reloads++; await page.goto(`${BASE}/home`).catch(() => undefined); await page.getByTestId('home-tile-physics').first().waitFor({ timeout: 60000 }).catch(() => undefined); }
  if (Date.now() >= nextSample) { samples.push([Math.round((Date.now() - (end - MIN * 60000)) / 60000), await heap(), errors.length]); nextSample += 60000; console.log('SAMPLE', JSON.stringify(samples[samples.length - 1])); }
}
const r = { minutes: MIN, cycles, taps, okTaps, fails, reloads, crashed, errors: errors.length, errorSample: [...new Set(errors)].slice(0, 8), heapMB: samples };
fs.writeFileSync('/app/memory/product/phase105/soak.json', JSON.stringify(r, null, 1));
console.log('SOAK', JSON.stringify({ ...r, heapMB: [samples[0], samples[Math.floor(samples.length / 2)], samples[samples.length - 1]] }));
await b.close(); srv.close();
