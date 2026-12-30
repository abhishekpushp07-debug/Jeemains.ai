// T1 P133c: exported web build + public/sw.js — idle precache trickle, no reload loop, personal /api never cached.
// Usage: node /app/tests/t1_sw_precache_p133c.mjs /tmp/p133b/web_c6
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const PORT = 8237;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.webp': 'image/webp', '.ico': 'image/x-icon', '.svg': 'image/svg+xml' };
const hits = [];
const srv = http.createServer((req, res) => {
  const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  hits.push({ t: Date.now(), p });
  let f = path.join(DIR, p);
  if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f) && fs.existsSync(f + '.html')) f = f + '.html';
  if (!fs.existsSync(f)) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(PORT);
const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 844 } }); const pg = await ctx.newPage();
let navs = 0, errs = [];
pg.on('framenavigated', (f) => { if (f === pg.mainFrame()) navs++; });
let loads = 0; pg.on('load', () => loads++);
pg.on('pageerror', (e) => errs.push(String(e)));
const t0 = Date.now();
await pg.goto(`http://localhost:${PORT}/home`, { waitUntil: 'load' });
const count = async () => pg.evaluate(async () => { const o = {}; for (const k of await caches.keys()) o[k] = (await (await caches.open(k)).keys()).map((r) => new URL(r.url).pathname); return o; });
await pg.waitForTimeout(12000);
const reg = await pg.evaluate(async () => (await navigator.serviceWorker.getRegistrations()).map((r) => r.active?.scriptURL));
const before = await count();
const n1 = (before['wc-static-v1'] || []).length;
await pg.waitForTimeout(40000);
const mid = await count();
const n2 = (mid['wc-static-v1'] || []).length;
const chunkHits = hits.filter((h) => h.t - t0 > 30000 && /_expo\/static\/js/.test(h.p)).map((h) => h.t);
const gaps = chunkHits.slice(1).map((t, i) => t - chunkHits[i]);
await pg.waitForTimeout(30000);
const after = await count();
const apis = Object.entries(after).filter(([k]) => k !== 'wc-static-v1').map(([k, v]) => [k, v.filter((p) => p.startsWith('/api/'))]);
const tid = await pg.evaluate(() => document.querySelectorAll('[data-testid]').length);
console.log(JSON.stringify({ reg, static_at_12s: n1, static_at_52s: n2, static_at_82s: (after['wc-static-v1'] || []).length,
  chunk_fetches_after_30s: chunkHits.length, min_gap_ms: gaps.length ? Math.min(...gaps) : null, median_gap_ms: gaps.length ? gaps.sort((a, b) => a - b)[gaps.length >> 1] : null,
  main_frame_navs: navs, full_loads: loads, page_errors: errs.slice(0, 3), testids_on_page: tid, url: pg.url(), api_cached: apis, shell: after[Object.keys(after).find((k) => k.startsWith('wc-shell'))] }, null, 1));
await b.close(); srv.close();
