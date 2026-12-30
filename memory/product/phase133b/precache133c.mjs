// Phase 133c REQ-13342: SW precache of route chunks after first idle, on exported builds.
// Usage: node swtest133b.mjs <export dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [V1, V2] = process.argv.slice(2); let DIR = V1; const PORT = 8219;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { res.writeHead(503); res.end(); return; } // the shell must not need the API to open
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  if (process.env.SWLOG && /\.html$/.test(f)) console.error('HTML', req.url, path.basename(DIR), req.headers['service-worker'] || '', req.headers['sec-fetch-mode'] || '');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const entry = (d) => (fs.readFileSync(path.join(d, 'index.html'), 'utf8').match(/entry-([0-9a-f]+)\.js/) || [])[1];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133b-sw-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p0.close();
const HOME = '[data-testid="home-tile-physics"]';
// Phase 133c REQ-13342: after the first idle (30 s, then a 1.2 s trickle), the SW precaches every route chunk the entry lists; then a route the
// student never opened still opens with the network gone.
const ent = fs.readdirSync(path.join(V1, '_expo/static/js/web')).find((f) => /^entry-/.test(f));
const listed = [...new Set(fs.readFileSync(path.join(V1, '_expo/static/js/web', ent), 'utf8').match(new RegExp('_expo/static/js/web/[\\w().+-]+\\.js', 'g')) || [])];
const p = await ctx.newPage();
await p.goto(`${B}/home`, { waitUntil: 'commit' }).catch(() => undefined);
await p.waitForSelector(HOME, { timeout: 60000 });
const count = () => p.evaluate(async () => { let n = 0; for (const k of await caches.keys()) { if (!/static/.test(k)) continue; const c = await caches.open(k); n += (await c.keys()).filter((r) => /_expo\/static\/js\/web\//.test(r.url)).length; } return n; });
await p.evaluate(async () => { const c = await caches.open((await caches.keys()).find((k) => /static/.test(k)) || 'wc-static-v1'); await c.put('/_expo/static/js/web/old-0123456789abcdef0123456789abcdef.js', new Response('old')); });
const before = await count();
await p.waitForTimeout(115000);
const after = await count();
await ctx.setOffline(true);
const q = await ctx.newPage(); const t0 = Date.now();
await q.goto(`${B}/rapid/vault`, { waitUntil: 'commit' }).catch(() => undefined);
const offlineOpen = await q.waitForFunction(() => (document.getElementById('root')?.innerText || '').trim().length > 20, null, { timeout: 30000 }).then(() => Date.now() - t0).catch(() => -1);
const oldGone = await p.evaluate(async () => { for (const k of await caches.keys()) { const c = await caches.open(k); if (await c.match('/_expo/static/js/web/old-0123456789abcdef0123456789abcdef.js')) return false; } return true; });
console.log(JSON.stringify({ old_build_chunk_pruned: oldGone, listed: listed.length, cached_before_idle: before, cached_after_idle: after, offline_unvisited_route_ms: offlineOpen }));
await browser.close(); srv.close();
