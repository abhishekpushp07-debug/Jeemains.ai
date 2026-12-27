// Phase 120b (Q-12002): Battles open time on the production web export. 412×915, 4× CPU, Fast 4G (as p106_score).
// Guest qa120b-battles-100 (50 RF + 50 Match rows, seed_battles.py). Tap the Battles tab on a ready Home -> first row on
// screen. First open in the session and warm (2nd) open, 5 runs each.  Usage: node battles_speed.mjs <export dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, RUNS = '5'] = process.argv.slice(2);
http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(8216);
const BASE = 'http://localhost:8216';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const vis = (sel) => `(() => { const e = document.querySelector('${sel}'); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0; })()`;
const out = { first: [], warm: [] };
for (let i = 0; i < Number(RUNS); i++) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
  const p0 = await ctx.newPage(); await p0.goto(`${BASE}/manifest.json`).catch(() => undefined);
  await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('qa120b-battles-100')); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
  const p = await ctx.newPage(); await p0.close();
  const c = await ctx.newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); await c.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.goto(`${BASE}/home`); await p.waitForFunction(vis('[data-testid="home-tile-physics"]'), null, { timeout: 60000 }); await p.waitForTimeout(Number(process.env.HOME_MS || 5000));
  for (const k of ['first', 'warm']) {
    if (k === 'first' && process.env.PROF) { await c.send('Profiler.enable'); await c.send('Profiler.setSamplingInterval', { interval: 500 }); await c.send('Profiler.start'); }
    const t0 = await p.evaluate(() => performance.now());
    await p.locator('[data-testid="tab-battles"]').first().click();
    await p.waitForFunction(vis('[data-testid="battles-title"], [data-testid="battles-skeleton"]'), null, { timeout: 30000, polling: 16 });
    const th = Math.round((await p.evaluate(() => performance.now())) - t0); (out[k + "_head"] ??= []).push(th);
    await p.waitForFunction(vis('[data-testid="battle-row-0"]'), null, { timeout: 30000, polling: 16 });
    out[k].push(Math.round((await p.evaluate(() => performance.now())) - t0));
    if (k === 'first' && process.env.PROF) { const { profile } = await c.send('Profiler.stop'); const self = new Map(); const dt = profile.timeDeltas; const byId = new Map(profile.nodes.map((n) => [n.id, n])); profile.samples.forEach((id, j) => { const n = byId.get(id); const key = `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop().slice(0, 30)}:${n.callFrame.lineNumber}`; self.set(key, (self.get(key) || 0) + (dt[j] || 0) / 1000); }); console.log([...self].sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, v]) => `${v.toFixed(0)}ms ${k}`).join('\n')); }
    await p.locator('[data-testid="tab-home"]').first().click(); await p.waitForTimeout(2500);
  }
  await ctx.close();
}
const med = (a) => [...a].sort((x, y) => x - y)[Math.floor(a.length / 2)];
console.log(JSON.stringify({ ...out, median_first: med(out.first), median_warm: med(out.warm) }));
await browser.close(); process.exit(0);
