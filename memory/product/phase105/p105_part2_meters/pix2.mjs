// Phase 105 pixel compare: before vs after export, Reduce Motion (every loop still), same guest state, 412×915.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [A, B2] = process.argv.slice(2);
let DIR = A;
const srv = http.createServer((req, res) => { if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; } let f = path.join(DIR, req.url.split('?')[0]); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html'); const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'application/javascript', '.json': 'application/json', '.html': 'text/html', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); res.end(fs.readFileSync(f)); }).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const routes = [['home', '/home', 'home-explore-grid'], ['colleges', '/colleges', 'colleges-count'], ['physics', '/subject/physics', 'subject-totals'], ['match', '/match', 'match-subjects'], ['rank', '/rank', 'rank-title'], ['quiz', '/quiz', 'arena-world']];
for (const look of ['light', 'dark']) for (const [tag, dir] of [['before', A], ['after', B2]]) {
  DIR = dir;
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce' }); const page = await ctx.newPage();
  await page.goto('http://localhost:8215/manifest.json'); await page.evaluate((l) => { window.__look = l; }, look); await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p105-pixel')); localStorage.setItem('witcards.look', JSON.stringify(window.__look)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify('light')); });
  for (const [name, r, id] of routes) { await page.goto('http://localhost:8215' + r); await page.getByTestId(id).first().waitFor({ timeout: 60000 }); await page.waitForTimeout(7000); await page.screenshot({ path: `/tmp/p105/pix2_${look}_${name}_${tag}.png` }); if (name === 'colleges') { await page.mouse.move(206, 600); for (let k = 0; k < 12; k++) { await page.mouse.wheel(0, 300); await page.waitForTimeout(60); } await page.waitForTimeout(2500); await page.screenshot({ path: `/tmp/p105/pix2_${look}_colleges-mid_${tag}.png` }); for (let k = 0; k < 20; k++) { await page.mouse.wheel(0, -600); await page.waitForTimeout(40); } await page.waitForTimeout(800); try { await page.getByTestId('colleges-search').first().click(); await page.keyboard.type('nit'); await page.waitForTimeout(2500); await page.mouse.click(5, 5); await page.waitForTimeout(800); await page.screenshot({ path: `/tmp/p105/pix2_${look}_colleges-search_${tag}.png` }); } catch (e) { console.log('search fail', String(e).slice(0, 100)); } }
  if (false) await page.screenshot({ path: `/tmp/p105/pix_${name}_${tag}.png` }); }
  await ctx.close();
}
await b.close(); srv.close();
