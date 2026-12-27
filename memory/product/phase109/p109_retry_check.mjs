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
const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce' }); const p = await ctx.newPage();
await p.goto('http://localhost:8215/manifest.json'); await p.evaluate(() => localStorage.setItem('witcards.exam', JSON.stringify('JEE')));
await p.route('**/api/**', (r) => r.abort());
await p.goto('http://localhost:8215/stories/jee-physics-11'); await p.waitForTimeout(9000);
const hasRetry = await p.getByTestId('story-retry').count();
await p.unroute('**/api/**');
await p.getByTestId('story-retry').click(); await p.waitForTimeout(6000);
const after = await p.evaluate(() => ({ path: location.pathname, slide: !!document.querySelector('[data-testid="story-slide"]') }));
console.log('story retry', hasRetry, '->', JSON.stringify(after));
await p.goto('http://localhost:8215/colleges'); await p.waitForTimeout(7000); await p.screenshot({ path: `${OUT}/colleges_top_light.png` });
await b.close(); srv.close();
