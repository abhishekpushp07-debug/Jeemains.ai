// Phase 133b Q-13327 / JRN-13324 / JRN-13325: service worker v1 -> v2 update and offline open, on exported builds.
// Usage: node swtest133b.mjs <v1 export dir> <v2 export dir>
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
const out = { v1: entry(V1), v2: entry(V2) };
async function launch(label, wait = 9000) {
  const p = await ctx.newPage(); let navs = 0;
  p.on('load', () => { navs++; }); // full document loads (1 = no reload)
  await p.goto(`${B}/home`, { waitUntil: 'commit' }).catch(() => undefined);
  const ok = await p.waitForSelector(HOME, { timeout: 45000 }).then(() => true).catch(() => false);
  await p.waitForTimeout(wait);
  const r = await p.evaluate(() => ({ entry: ([...document.scripts].map((s) => s.src).find((s) => /entry-/.test(s)) || '').match(/entry-([0-9a-f]+)/)?.[1], controlled: !!navigator.serviceWorker?.controller,
    banner: !!document.querySelector('[data-testid="update-banner"]'), caches: null })).catch(() => ({}));
  r.caches = await p.evaluate(async () => (await caches.keys()).sort()).catch(() => null);
  r.shell = await p.evaluate(async () => { const out = {}; for (const k of await caches.keys()) if (k.startsWith('wc-shell')) { const c = await caches.open(k); for (const q of await c.keys()) out[k.slice(9, 15) + new URL(q.url).pathname] = ((await (await c.match(q)).text()).match(/entry-([0-9a-f]+)/) || [])[1]?.slice(-6); } return out; }).catch((e) => String(e));
  out[label] = { home: ok, navigations: navs, ...r };
  await p.close();
}
await launch('first visit v1');
await launch('repeat v1');
DIR = V2; // deploy v2
await launch('launch 1 after deploy', 12000);
await launch('launch 2 after deploy');
await ctx.setOffline(true);
await launch('offline reopen', 3000);
console.log(JSON.stringify(out, null, 1));
fs.writeFileSync('/app/memory/product/phase133b/swtest.json', JSON.stringify(out, null, 1));
await browser.close(); srv.close();
