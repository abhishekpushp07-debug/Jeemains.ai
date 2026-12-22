// Pocket L1: Home first paint, web export, 4x CPU, before vs after the subject logos.
//   node /app/memory/product/phase99/l1_firstpaint.mjs /tmp/l1/before /tmp/l1/after [runs] [exam]
// Serves each export (SPA fallback), opens /home with a fresh guest at 390x844, 4x CPU throttle, and records
// first-contentful-paint and the moment the Explore grid is visible. Runs alternate before/after.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [A, B] = [process.argv[2], process.argv[3]];
const RUNS = Number(process.argv[4] || 5), EXAM = process.argv[5] || 'JEE';
const TYPES = { '.js': 'application/javascript', '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.json': 'application/json', '.ttf': 'font/ttf', '.webp': 'image/webp', '.ico': 'image/x-icon' };
function serve(dir, port) {
  return new Promise((ok) => {
    const s = http.createServer((req, res) => {
      let f = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
      if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(dir, 'index.html');
      res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' });
      fs.createReadStream(f).pipe(res);
    }).listen(port, () => ok(s));
  });
}
const servers = [await serve(A, 8191), await serve(B, 8192)];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
async function once(port) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await ctx.newPage();
  const base = `http://localhost:${port}`;
  await page.goto(base + '/manifest.json');
  await page.evaluate((exam) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99l1-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(exam)); }, EXAM);
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await page.goto(base + '/home', { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ state: 'visible', timeout: 120000 });
  const grid = await page.evaluate(() => performance.now());
  const fcp = await page.evaluate(() => performance.getEntriesByName('first-contentful-paint')[0]?.startTime ?? -1);
  await ctx.close();
  return { fcp: Math.round(fcp), grid: Math.round(grid) };
}
const out = { before: [], after: [] };
await once(8191); await once(8192); // warm the OS file cache for both
for (let i = 0; i < RUNS; i++) { out.before.push(await once(8191)); out.after.push(await once(8192)); }
const med = (xs) => { const s = [...xs].sort((a, b) => a - b); return s[Math.floor(s.length / 2)]; };
const sum = (k) => ({ fcp_median: med(out[k].map((r) => r.fcp)), grid_median: med(out[k].map((r) => r.grid)) });
console.log(JSON.stringify({ exam: EXAM, runs: RUNS, before: sum('before'), after: sum('after'), raw: out }, null, 1));
await browser.close(); servers.forEach((s) => s.close());
