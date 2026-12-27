// Phase 113 (REQ-11309): results open time at 4x CPU on the PRODUCTION web export (no dev seams). A real server round:
// open level 1 and let the clock run out (30 s + 5 time-outs x 15 s) - the round ends by itself and the server verifies it.
//   over -> paint  = the round's end to the results screen's first frame (includes the real server verify call)
//   ready -> paint = the verified result in hand to the first frame (the screen's own render cost)
// node p113_results_prod.mjs <export-dir> [runs=3]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, RUNS = '3'] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f.replace(/\/$/, '') + '.html') ? f.replace(/\/$/, '') + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8217);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const out = [];
for (let i = 0; i < Number(RUNS); i++) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 } }); const p = await ctx.newPage();
  await p.goto('http://localhost:8217/manifest.json');
  await p.evaluate(() => { for (const [k, v] of [['witcards.exam', 'JEE'], ['match.guide.v1', true], ['match.coach.v1', true], ['match.coach.decor.v2', true]]) localStorage.setItem(k, JSON.stringify(v)); });
  const cdp = await ctx.newCDPSession(p);
  await p.goto(`http://localhost:8217/match/play?exam=JEE&subjects=physics&chapter_ids=jee-phy-11-units-and-measurement&level=1&names=${encodeURIComponent(JSON.stringify({ 'jee-phy-11-units-and-measurement': 'Units and Measurement' }))}`);
  await p.waitForSelector('[data-testid^="match-tile-"]', { timeout: 90000 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.waitForSelector('[data-testid="match-results"]', { timeout: 200000 }); await p.waitForTimeout(1000);
  const m = await p.evaluate(() => Object.fromEntries(['m113-over', 'm113-ready', 'm113-paint'].map((n) => [n, performance.getEntriesByName(n).at(-1)?.startTime ?? null])));
  const txt = await p.evaluate(() => document.querySelector('[data-testid="match-results"]')?.innerText ?? '');
  const r = { overToPaint: Math.round(m['m113-paint'] - m['m113-over']), readyToPaint: Math.round(m['m113-paint'] - m['m113-ready']), verified: !/Not verified|Couldn't reach/.test(txt) };
  out.push(r); console.log(JSON.stringify(r));
  await ctx.close();
}
const med = (k) => out.map((r) => r[k]).sort((a, b) => a - b)[Math.floor(out.length / 2)];
console.log(JSON.stringify({ runs: out.length, median_over_to_paint_ms: med('overToPaint'), median_ready_to_paint_ms: med('readyToPaint'), max_over_to_paint_ms: Math.max(...out.map((r) => r.overToPaint)) }));
await b.close(); srv.close();
