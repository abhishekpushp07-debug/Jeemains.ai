// Pocket L2: Home scroll smoothness, before vs after, web export at 4× CPU.
//   node /app/memory/product/phase99/l2_scrollfps.mjs /tmp/l2/before /tmp/l2/after [runs] [exam] [look]
// Opens Home (fresh guest), waits for the grid and 4 s of settle (art, background and prefetch in), then wheels the Home
// scroll down and back up for ~3 s while counting requestAnimationFrame frames: fps, and frames slower than 50 ms.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [A, B] = [process.argv[2], process.argv[3]];
const RUNS = Number(process.argv[4] || 4), EXAM = process.argv[5] || 'JEE', LOOK = process.argv[6] || 'light';
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json' };
const serve = (dir, port) => new Promise((ok) => { const s = http.createServer((req, res) => {
  let f = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(dir, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(port, () => ok(s)); });
const servers = [await serve(A, 8201), await serve(B, 8202)];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
async function once(port) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await ctx.newPage();
  await page.goto(`http://localhost:${port}/manifest.json`);
  await page.evaluate(([e, l]) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99fps-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify(l)); }, [EXAM, LOOK]);
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await page.goto(`http://localhost:${port}/home`, { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  await page.waitForTimeout(Number(process.env.SETTLE || 4000));
  await page.mouse.move(195, 500);
  await page.evaluate(() => { window.__f = []; const tick = (t) => { window.__f.push(t); if (window.__f.length < 100000) window.__raf = requestAnimationFrame(tick); }; window.__raf = requestAnimationFrame(tick); });
  for (let i = 0; i < 24; i++) { await page.mouse.wheel(0, 120); await page.waitForTimeout(60); }
  for (let i = 0; i < 24; i++) { await page.mouse.wheel(0, -120); await page.waitForTimeout(60); }
  const f = await page.evaluate(() => { cancelAnimationFrame(window.__raf); return window.__f; });
  await ctx.close();
  const d = f.slice(1).map((t, i) => t - f[i]);
  const span = f[f.length - 1] - f[0];
  return { fps: +(1000 * d.length / span).toFixed(1), long50: d.filter((x) => x > 50).length, worst: Math.round(Math.max(...d)) };
}
const out = { before: [], after: [] };
for (let i = 0; i < RUNS; i++) { out.before.push(await once(8201)); out.after.push(await once(8202)); }
const med = (xs) => { const s = [...xs].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
const sum = (k) => ({ fps_median: med(out[k].map((r) => r.fps)), long50_median: med(out[k].map((r) => r.long50)), worst_median: med(out[k].map((r) => r.worst)) });
console.log(JSON.stringify({ exam: EXAM, look: LOOK, runs: RUNS, before: sum('before'), after: sum('after'), raw: out }, null, 1));
await browser.close(); servers.forEach((s) => s.close());
