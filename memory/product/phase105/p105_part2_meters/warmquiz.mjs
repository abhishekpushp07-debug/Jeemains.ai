import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIRS = process.argv.slice(2); let DIR;
const srv = http.createServer((req, res) => { if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; } let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html'); res.end(fs.readFileSync(f)); }).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
for (const d of DIRS) for (let run = 0; run < 2; run++) {
  DIR = d;
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 } }); const p = await ctx.newPage(); const cdp = await ctx.newCDPSession(p);
  await p.goto('http://localhost:8215/manifest.json'); await p.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('wq-' + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
  await p.goto('http://localhost:8215/home'); await p.getByTestId('home-tile-physics').waitFor(); await p.waitForTimeout(4000);
  await p.getByTestId('tab-quiz').click(); await p.getByTestId('rapid-fire-home').waitFor(); await p.waitForTimeout(4000);
  await p.getByTestId('arena-tab-home').first().click(); await p.getByTestId('home-tile-physics').waitFor(); await p.waitForTimeout(4000);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  await p.evaluate(() => { window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push(Math.round(e.duration)); }).observe({ type: 'longtask' }); });
  const t0 = Date.now(); await p.getByTestId('tab-quiz').click({ noWaitAfter: true });
  await p.waitForFunction(() => { const e = document.querySelector('[data-testid="rf-start-button"]'); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.top < innerHeight; }, null, { timeout: 30000, polling: 16 });
  const vis = Date.now() - t0; await p.waitForTimeout(2500);
  console.log(path.basename(d), 'warm quiz start-button visible ms', vis, 'longtasks', JSON.stringify(await p.evaluate(() => window.__lt)));
  await ctx.close();
}
await b.close(); srv.close();
