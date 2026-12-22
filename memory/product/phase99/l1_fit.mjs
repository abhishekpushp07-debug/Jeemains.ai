// Pocket L1 fix: prove every glass tile is fully visible inside its Home tile, with an even margin top and bottom.
//   node /app/memory/product/phase99/l1_fit.mjs /tmp/l1/after
// For each width × exam it reads the tile box and the logo <img> box, places the measured glass tile in the image
// (y 17.5 %→85 %, x 21 %→78.5 %), and checks: inside the box, top/bottom margin 4–6.5 % of the tile height, centred,
// and the box fully covered by art (main image, plus the mirrored glow copies where the image alone is narrower).
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const DIR = process.argv[2];
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8195);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const GLASS = { t: 0.175, b: 0.85, l: 0.21, r: 0.785 };
const IDS = { JEE: ['physics', 'chemistry', 'mathematics', 'english', 'lr', 'colleges'], NEET: ['botany', 'zoology', 'physics', 'chemistry', 'colleges', 'profile'] }; // L2 grid
const rows = []; let fails = 0;
for (const width of [320, 360, 412, 430]) for (const exam of ['JEE', 'NEET']) {
  const ctx = await browser.newContext({ viewport: { width, height: 1100 } });
  const page = await ctx.newPage();
  await page.goto('http://localhost:8195/manifest.json');
  await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99fit-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(e)); }, exam);
  await page.goto('http://localhost:8195/home', { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  for (const id of IDS[exam]) await page.getByTestId(`home-tile-${id}-title`).waitFor({ state: 'detached', timeout: 60000 });
  await page.waitForTimeout(400);
  for (const id of IDS[exam]) {
    const m = await page.evaluate((id) => {
      const box = document.querySelector(`[data-testid="home-tile-${id}-art"]`).getBoundingClientRect();
      const imgs = [...document.querySelectorAll(`[data-testid="home-tile-${id}-art"] img`)].map((i) => i.getBoundingClientRect());
      const main = document.querySelector(`[data-testid="home-tile-${id}-art-image"]`).getBoundingClientRect();
      return { box: { l: box.left, t: box.top, r: box.right, b: box.bottom, w: box.width, h: box.height }, main: { l: main.left, t: main.top, w: main.width, h: main.height }, imgs: imgs.map((r) => ({ l: r.left, r: r.right })) };
    }, id);
    const { box, main } = m;
    const g = { t: main.t + GLASS.t * main.h, b: main.t + GLASS.b * main.h, l: main.l + GLASS.l * main.w, r: main.l + GLASS.r * main.w };
    const top = (g.t - box.t) / box.h * 100, bottom = (box.b - g.b) / box.h * 100;
    const left = g.l - box.l, right = box.r - g.r;
    const coverL = Math.min(...m.imgs.map((i) => i.l)) <= box.l + 0.5, coverR = Math.max(...m.imgs.map((i) => i.r)) >= box.r - 0.5;
    const ok = top >= 4 && top <= 6.5 && bottom >= 4 && bottom <= 6.5 && left > 0 && right > 0 && Math.abs(left - right) < 6 && coverL && coverR;
    if (!ok) fails++;
    rows.push({ width, exam, id, tile: `${Math.round(box.w)}×${Math.round(box.h)}`, top_pct: +top.toFixed(1), bottom_pct: +bottom.toFixed(1), side_px: [Math.round(left), Math.round(right)], images: m.imgs.length, covered: coverL && coverR, ok });
  }
  await ctx.close();
}
console.table(rows);
console.log(JSON.stringify({ fails, rows }));
await browser.close(); srv.close();
