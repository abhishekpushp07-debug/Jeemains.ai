// Phase 133b Q-13327 / JRN-13324 / JRN-13325: DOM size counter on an exported build.
// Usage: node swtest133b.mjs <v1 export dir> <v2 export dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [V1] = process.argv.slice(2); let DIR = V1; const PORT = 8221;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { res.writeHead(307, { location: process.env.API + req.url }); res.end(); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  if (process.env.SWLOG && /\.html$/.test(f)) console.error('HTML', req.url, path.basename(DIR), req.headers['service-worker'] || '', req.headers['sec-fetch-mode'] || '');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const entry = (d) => (fs.readFileSync(path.join(d, 'index.html'), 'utf8').match(/entry-([0-9a-f]+)\.js/) || [])[1];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133c-rr-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p0.close();
const p = await ctx.newPage();
await p.goto(`${B}/home`, { waitUntil: 'commit' }).catch(() => undefined);
await p.waitForSelector('[data-testid="home-tile-physics"]', { timeout: 60000 }); await p.waitForTimeout(8000);
console.log(JSON.stringify(await p.evaluate(() => {
  const all = document.querySelectorAll('*').length;
  const cnt = (e) => e.querySelectorAll('*').length + 1;
  // biggest testID subtrees that do not contain another big one
  const rows = [...document.querySelectorAll('[data-testid]')].map((e) => ({ id: e.getAttribute('data-testid'), n: cnt(e), shown: e.getClientRects().length > 0 }));
  const hidden = [...document.querySelectorAll('*')].filter((e) => e.children.length && getComputedStyle(e).display === 'none').map((e) => ({ id: e.getAttribute('data-testid') || e.className.toString().slice(0, 30), n: cnt(e) })).sort((a, b) => b.n - a.n).slice(0, 6);
  return { all, svg: document.querySelectorAll('svg *').length, top: rows.sort((a, b) => b.n - a.n).slice(0, 40), hidden };
})));
await browser.close(); srv.close();
