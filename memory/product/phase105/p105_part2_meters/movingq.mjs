// Phase 105: which elements actually move (computed transform/opacity differ across 1.2 s), per screen, for two exports.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [A, B2] = process.argv.slice(2);
let DIR = A;
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.end(fs.readFileSync(f));
}).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const R = {};
for (const [label, dir] of [['before', A], ['after', B2]]) {
  DIR = dir;
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 } });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8215/manifest.json');
  await p.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p105mv-' + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
  for (const [url, id] of [['/quiz', 'rapid-fire-home'], ['/home', 'home-tile-physics']]) {
    try {
      await p.goto('http://localhost:8215' + url); await p.getByTestId(id).first().waitFor({ timeout: 60000 }).catch(() => undefined); await p.waitForTimeout(3000);
      if (url === '/home') await p.evaluate(() => window.scrollTo(0, 0));
      const snap = () => p.evaluate(() => { const o = {}; let i = 0; for (const e of document.querySelectorAll('body *')) { i++; const s = getComputedStyle(e); o[i] = s.transform + '|' + s.opacity; } return o; });
      const tid = () => p.evaluate(() => { const o = {}; let i = 0; for (const e of document.querySelectorAll('body *')) { i++; let a = e; while (a && !a.getAttribute?.('data-testid')) a = a.parentElement; o[i] = a ? a.getAttribute('data-testid') : '-'; } return o; });
      const s1 = await snap(); await p.waitForTimeout(1200); const s2 = await snap(); const t = await tid();
      const moved = {}; for (const k in s1) if (s2[k] !== undefined && s1[k] !== s2[k]) moved[t[k]] = (moved[t[k]] || 0) + 1;
      R[label + ' ' + url] = moved;
    } catch (e) { R[label + ' ' + url] = 'ERR ' + String(e).slice(0, 80); }
  }
  await ctx.close();
}
for (const k in R) console.log(k, JSON.stringify(R[k]).slice(0, 400));
await b.close(); srv.close();
