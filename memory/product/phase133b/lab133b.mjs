// Phase 133b India-mid lab (REQ-13321): the P106 Speed Score meter on 6× CPU, 4G 150 ms + the measured RTT to our server
// (LAT env, default 150+40), 9 Mbps; plus Q-13321/13322 (repeat / first visit Home usable, median) and Q-13324 (blocking API
// calls started before Home is usable on the repeat visit). Copied from phase106/p106_score.mjs (unchanged there).
// Usage: node p106_score.mjs <base url | export dir> <label> [runs=1]
//   A directory is served on :8215 with /api proxied to the backend on :8001 (the export's baked backend URL).
// S1 cold / S2 warm: Home ready = splash gone + Physics tile on screen + 100 ms with no long task.
// S3: Event Timing duration (input → next paint) of every tap, p95.  S4: warm open (2nd visit) tap → target on screen, p95.
// S5: worst FPS over a steady wheel scroll (120 px / 50 ms) on each scrollable.  S6: longest task in any navigation.
// S7: share of rAF frames > 20 ms in the 700 ms after each navigation tap.  S8: first-screen API p95 from the 100-student
// load run (phase105/load/load_final_5min.json), passed in by S8 env or that file.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [TARGET, LABEL = 'run', RUNS = '1'] = process.argv.slice(2);
let BASE = TARGET, srv = null;
if (!/^https?:/.test(TARGET)) {
  const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain', '.xml': 'application/xml' };
srv = http.createServer((req, res) => {
    if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
    let f = path.join(TARGET, decodeURIComponent(req.url.split('?')[0]));
    if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html'; // web.output "static"
    if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(TARGET, 'index.html');
    if (!fs.existsSync(f)) f = path.join(TARGET, 'index.html');
    const b = fs.readFileSync(f); const h = { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' };
    if (/\.(js|html|json|css)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) { h['content-encoding'] = 'gzip'; h['content-type'] = f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : 'application/json'; res.writeHead(200, h); res.end(zlib.gzipSync(b)); } else { res.writeHead(200, h); res.end(b); }
  }).listen(Number(process.env.PORT || 8216));
  BASE = 'http://localhost:' + (process.env.PORT || 8216);
}
const CPU = Number(process.env.CPU || 6), NET = { offline: false, latency: Number(process.env.LAT || 190), downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 };
const PLAN = { S1: 2000, S2: 1000, S3: 50, S4: 400, S5: 59, S6: 100, S7: 2, S8: 100 };
const MUST = { S1: 4000, S2: 2000, S3: 150, S4: 1000, S5: 50, S6: 250, S7: 10, S8: 300 };
function score(k, v) {
  if (v == null) return 0;
  if (k === 'S5') { // higher is better: 100 at Plan, 60 at Must, 0 at Must − 2×(Plan − Must)·1.5 … i.e. 0 at 25 fps (half of Must)
    if (v >= PLAN.S5) return 100; if (v >= MUST.S5) return 60 + 40 * (v - MUST.S5) / (PLAN.S5 - MUST.S5);
    return Math.max(0, 60 * (v - 25) / (MUST.S5 - 25));
  }
  if (v <= PLAN[k]) return 100; if (v <= MUST[k]) return 100 - 40 * (v - PLAN[k]) / (MUST[k] - PLAN[k]);
  return Math.max(0, 60 * (2 * MUST[k] - v) / MUST[k]);
}
const init = () => {
  window.__lt = []; window.__ev = []; window.__fr = [];
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true }); } catch {}
  window.__api = []; try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (/\/api\//.test(e.name) && !/perf\/v1/.test(e.name)) window.__api.push([e.startTime, e.responseEnd, e.transferSize, e.name.replace(/^https?:\/\/[^/]+/, '').slice(0, 80)]); }).observe({ type: 'resource', buffered: true }); } catch {}
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (/pointer|click|key/.test(e.name)) window.__ev.push([e.interactionId || 0, e.duration, e.name]); }).observe({ type: 'event', durationThreshold: 16, buffered: true }); } catch {}
  let last = performance.now(); const f = (t) => { window.__fr.push([t, t - last]); last = t; if (window.__fr.length > 200000) window.__fr = []; requestAnimationFrame(f); }; requestAnimationFrame(f);
};
const seed = (e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p106score-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); };
const homeReady = (page) => page.evaluate(() => new Promise((res) => { const tick = () => { const t = performance.now(); const splash = document.querySelector('[data-testid="boot-splash"]') || document.getElementById('boot-splash'); const tile = document.querySelector('[data-testid="home-tile-physics"]'); const r = tile && tile.getBoundingClientRect(); if (!splash && r && r.width > 0 && r.top < innerHeight && r.bottom > 0) { if (!window.__lt.some(([s, d]) => s + d > t - 100)) return res(Math.round(t - 100)); } if (t > 45000) return res(null); setTimeout(tick, 20); }; tick(); }));
const vis = (sel) => `(() => { const e = document.querySelector('${sel}'); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && getComputedStyle(e).visibility !== 'hidden'; })()`;
// [tap testid on Home, target selector, how back]
const SCREENS = [['home-tile-physics', '[data-testid="subject-totals"]', 'back'], ['home-tile-colleges', '[data-testid^="colleges-row-"]', 'back'], ['match-bubble', '[data-testid="match-setup"]', 'back'], ['story-ring-formula', '[data-testid="formula-list"]', 'back'], ['tab-rank', '[data-testid="rank-screen"]', 'back'], ['tab-quiz', '[data-testid="rf-start-button"]', 'back']];
const SCROLLS = [['/home', '[data-testid="home-tile-physics"]'], ['/colleges', '[data-testid^="colleges-row-"]'], ['/quiz', '[data-testid="rapid-fire-home"]'], ['/match', '[data-testid="match-setup"]'], ['/subject/physics', '[data-testid="subject-totals"]'], ['/rank', '[data-testid="rank-screen"]']];

const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
async function page(ctx) { const p = await ctx.newPage(); const c = await ctx.newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', NET); await c.send('Emulation.setCPUThrottlingRate', { rate: CPU }); return p; }
const runs = [];
for (let run = 0; run < Number(RUNS); run++) {
  const R = { S1: [], S2: [], taps: [], opens: [], longest: 0, jank: [0, 0], fps: {} };
  for (const exam of ['JEE', 'NEET']) {
    const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } }); await ctx.addInitScript(init);
    const p0 = await ctx.newPage(); await p0.goto(`${BASE}/manifest.json`).catch(() => undefined); await p0.evaluate(seed, exam).catch(() => undefined);
    const p = await page(ctx); await p0.close();
    await p.goto(`${BASE}/home`, { waitUntil: 'commit' }); R.S1.push(await homeReady(p)); await p.waitForTimeout(6000); await p.close();
    const p2 = await page(ctx); await p2.goto(`${BASE}/home`, { waitUntil: 'commit' }); const hr = await homeReady(p2); R.S2.push(hr);
    await p2.waitForTimeout(400); const api = await p2.evaluate((t) => window.__api.filter(([s]) => s < t), hr ?? 45000);
    (R.blocking ??= []).push(api.filter(([, end, size]) => end <= (hr ?? 45000) && size > 0).length); (R.apiBefore ??= []).push(api.map((a) => a[3] + (a[2] ? '' : ' (cache)')));
    await p2.waitForTimeout(4600);
    if (exam === 'JEE') { // S3, S4, S6, S7 on the warm JEE tab
      for (const pass of [0, 1]) for (const [id, target, back] of SCREENS) {
        try {
          await p2.getByTestId(id).first().waitFor({ timeout: 20000 }); await p2.waitForTimeout(1200);
          const t0 = await p2.evaluate(() => performance.now());
          await p2.getByTestId(id).first().click({ noWaitAfter: true, timeout: 10000 });
          await p2.waitForFunction(vis(target), null, { timeout: 20000, polling: 16 });
          const t1 = await p2.evaluate(() => performance.now()); await p2.waitForTimeout(900);
          const m = await p2.evaluate(([a]) => ({ lt: window.__lt.filter(([s, d]) => s + d > a && s < a + 3000).map(([, d]) => d), fr: window.__fr.filter(([t]) => t > a && t < a + 700).map(([, d]) => d) }), [t0]);
          R.longest = Math.max(R.longest, ...m.lt, 0); R.jank[0] += m.fr.filter((d) => d > 20).length; R.jank[1] += m.fr.length; (R.per ??= []).push([id, pass, m.fr.filter((d) => d > 20).map(Math.round).join('/'), m.fr.length, Math.round(Math.max(0, ...m.lt))]);
          if (pass === 1) R.opens.push(Math.round(t1 - t0));
          if (back === 'back') await p2.goBack(); else await p2.getByTestId(back).first().click({ timeout: 10000 });
          await p2.getByTestId('home-tile-physics').first().waitFor({ timeout: 20000 });
        } catch (e) { R.opens.push(pass === 1 ? 20000 : undefined); console.log('nav fail', id, String(e).split('\n').filter((l) => /intercept|visible|stable|Timeout|waiting/.test(l)).slice(0, 4).join(' | ').slice(0, 300)); await p2.goto(`${BASE}/home`).catch(() => undefined); await p2.waitForTimeout(3000); }
      }
      const ev = await p2.evaluate(() => window.__ev); const by = {}; for (const [i, d] of ev) if (i) by[i] = Math.max(by[i] || 0, d);
      R.taps = Object.values(by); R.clicks = SCREENS.length * 4; // every tap without an entry was under the 16 ms reporting floor
      while (R.taps.length < R.clicks) R.taps.push(16);
      for (const [route, sel] of SCROLLS) {
        try {
          await p2.goto(`${BASE}${route}`); await p2.waitForFunction(vis(sel), null, { timeout: 30000 }); await p2.waitForTimeout(2500);
          await p2.mouse.move(206, 600); const a = await p2.evaluate(() => performance.now());
          for (let k = 0; k < 40; k++) { await p2.mouse.wheel(0, k < 25 ? 120 : -120); await p2.waitForTimeout(50); }
          const fr = await p2.evaluate(([x]) => window.__fr.filter(([t]) => t > x).map(([, d]) => d), [a]); const tot = fr.reduce((s, d) => s + d, 0);
          R.fps[route] = Math.round(fr.length / tot * 10000) / 10;
        } catch { R.fps[route] = null; }
      }
    }
    await ctx.close();
  }
  runs.push(R);
}
const p95 = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.floor(0.95 * (s.length - 1) + 0.5))] : null; };
const med = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : null; };
let S8 = Number(process.env.S8 || 0);
if (!S8) { try { const d = JSON.parse(fs.readFileSync('/app/memory/product/phase105/load/load_final_5min.json')); S8 = Math.max(...['app/home', 'colleges/index', 'content/syllabus', 'stories/rings', 'match/v1/catalog', 'rf/catalog', 'rank/meta', 'colleges/updates'].map((k) => d.routes[k]?.p95 || 0)); } catch { S8 = null; } }
const M = {
  S1: med(runs.flatMap((r) => r.S1.map((x) => (x == null ? 45000 : x)))), S2: med(runs.flatMap((r) => r.S2.map((x) => (x == null ? 45000 : x)))),
  S3: p95(runs.flatMap((r) => r.taps)), S4: p95(runs.flatMap((r) => r.opens)),
  S5: Math.min(...runs.flatMap((r) => Object.values(r.fps).map((x) => (x == null ? 0 : x)))), S6: Math.round(med(runs.map((r) => r.longest))),
  S7: Math.round(1000 * runs.reduce((s, r) => s + r.jank[0], 0) / Math.max(1, runs.reduce((s, r) => s + r.jank[1], 0))) / 10, S8,
};
M.blocking = med(runs.flatMap((r) => r.blocking || []));
const scores = Object.fromEntries(Object.entries(M).map(([k, v]) => [k, Math.round(score(k, v))]));
delete scores.blocking; const total = Math.round(Object.values(scores).reduce((a, b) => a + b, 0) / 8);
const out = { label: LABEL, target: TARGET, at: new Date().toISOString(), metrics: M, scores, speedScore: total, runs };
fs.writeFileSync(`/app/memory/product/phase133b/score_${LABEL}.json`, JSON.stringify(out, null, 1));
console.log('SCORE', LABEL, total, JSON.stringify(M), JSON.stringify(scores));
await browser.close(); if (srv) srv.close();
