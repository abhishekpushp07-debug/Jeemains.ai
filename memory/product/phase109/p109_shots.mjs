// Phase 109 (REQ-10905 + shots): every "Soon" item on Home (JEE and NEET), tapped: where it goes and what it says.
// Also takes the Me screen and the Colleges shots. node p109_soon.mjs <export-dir> <out-dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, OUT] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f + '.html') ? f + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8215);
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
for (const look of ['light', 'dark']) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce', colorScheme: look }); const p = await ctx.newPage();
  await p.goto('http://localhost:8215/manifest.json'); await p.evaluate(() => localStorage.setItem('witcards.exam', JSON.stringify('JEE')));
  await p.goto('http://localhost:8215/home'); await p.waitForTimeout(8000);
  const gid = await p.evaluate(() => { const k = Object.keys(localStorage).find((x) => /guest_id|guestId/i.test(x)); return k ? String(localStorage.getItem(k)).replace(/"/g, '') : null; });
  await p.evaluate(async (id) => fetch('/api/colleges/dream/me', { method: 'PUT', headers: { 'content-type': 'application/json', 'x-guest-id': id }, body: JSON.stringify({ college_id: 'iit-bhu-varanasi', at: Date.now() }) }), gid);
  await p.reload(); await p.waitForTimeout(8000);
  const label = await p.evaluate(() => (document.querySelector('[data-testid="story-label-dream"]')?.innerText || '').replace(/\n/g, ' / '));
  await p.screenshot({ path: `${OUT}/home_dream_${look}.png` });
  await p.goto('http://localhost:8215/colleges'); await p.waitForTimeout(7000); await p.screenshot({ path: `${OUT}/colleges_${look}.png` });
  await p.goto('http://localhost:8215/me'); await p.waitForTimeout(5000); await p.mouse.wheel(0, 3000); await p.waitForTimeout(800); await p.screenshot({ path: `${OUT}/me_bottom_${look}.png` });
  const ver = await p.evaluate(() => document.querySelector('[data-testid="me-version"]')?.innerText);
  await p.route('**/api/content/**', (r) => r.abort()); await p.goto('http://localhost:8215/chapter/jee-phy-11-units-and-measurements'); await p.waitForTimeout(8000); await p.screenshot({ path: `${OUT}/chapter_error_${look}.png` });
  console.log(look, 'dream label', label, '| version', ver);
  await ctx.close();
}
await b.close(); srv.close();
