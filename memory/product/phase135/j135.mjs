// Phase 135 (REQ-13501/13502): the 8 journeys on an exported production web build, India-mid lab profile.
// Usage: node j135.mjs <export dir> <label> [runs=5] [only=J1,J2,...]
//   Serves the dir on PORT (default 8235) like production (gzip, immutable /_expo + /assets, no-cache HTML/sw.js), /api proxied
//   to API_PORT (default 8001, localhost only). CPU (default 4) x slowdown, LAT (default 190) ms, 9 / 1.5 Mbps.
// Per journey and run: wall ms (t0 -> target painted), API requests in the window with encoded/decoded bytes, server time
// (server-timing app) and Mongo command count (x-perf135-q, DEV-only header), React commits in the window.
// Cache states: J1 = cold (fresh browser context, no HTTP cache, no SW). J2 = repeat open in the same context after the SW
// installed. J3-J8 = warm (same context, the app already opened once), each started from its own route.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [DIR, LABEL = 'run', RUNS = '5', ONLY = ''] = process.argv.slice(2);
const PORT = Number(process.env.PORT || 8235), API_PORT = Number(process.env.API_PORT || 8001), CPU = Number(process.env.CPU || 4), LAT = Number(process.env.LAT || 190);
const OUT = process.env.OUT || '/app/memory/product/phase135/runs';
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain', '.xml': 'application/xml' };
const gz = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const h = { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' };
  if (/\.(js|html|json|css|svg)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) {
    if (!gz.has(f)) gz.set(f, zlib.gzipSync(fs.readFileSync(f), { level: 6 }));
    h['content-encoding'] = 'gzip'; res.writeHead(200, h); res.end(gz.get(f));
  } else { res.writeHead(200, h); res.end(fs.readFileSync(f)); }
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const HOME = '[data-testid="home-tile-physics"]';
const CH = process.env.CH || 'jee-phy-11-laws-of-motion', MCH = process.env.MCH || 'jee-phy-11-units-and-measurement';

const onTop = (sel) => { const shown = (e) => { for (let n = e; n && n !== document.body; n = n.parentElement) { const c = getComputedStyle(n); if (c.display === 'none' || c.visibility === 'hidden' || Number(c.opacity) < 0.05) return false; } return true; };
  for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0) || !shown(e)) continue; const x = Math.min(Math.max(r.left + r.width / 2, 1), innerWidth - 1), y = Math.min(Math.max(r.top + Math.min(r.height / 2, 20), 1), innerHeight - 1); const h = document.elementFromPoint(x, y); if (h && (e === h || e.contains(h))) return true; } return false; };
const onScreen = (sel) => { for (const e of document.querySelectorAll(sel)) { const r = e.getBoundingClientRect(); if (r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && getComputedStyle(e).visibility !== 'hidden') return true; } return false; };
const waitTop = (p, sel, timeout = 45000) => p.waitForFunction(onTop, sel, { timeout, polling: 16 });
const waitVis = (p, sel, timeout = 45000) => p.waitForFunction(onScreen, sel, { timeout, polling: 16 });
const paintNow = (p) => p.evaluate(() => new Promise((r) => requestAnimationFrame(() => r(performance.now()))));

const TOK = {};
async function signin(phone, pin) { const r = await fetch(`http://127.0.0.1:${API_PORT}/api/account/signin`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ phone, pin }) }); return (await r.json()).token; }
if (process.env.AS !== 'guest') { TOK.JEE = await signin('6000000391', '3519'); TOK.NEET = await signin('6000000352', '4628'); } // perf135 heavy users A (JEE) and B (NEET)
async function newCtx(browser, exam) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'no-preference' });
  await ctx.addInitScript(() => { // React commit counter (devtools-hook stub, as phase133b rr133c.mjs)
    const w = window; w.__rr = { commits: 0 };
    w.__REACT_DEVTOOLS_GLOBAL_HOOK__ = { supportsFiber: true, isDisabled: false, renderers: new Map(), inject() { return 1; }, checkDCE() {}, onScheduleFiberRoot() {}, onCommitFiberUnmount() {}, onPostCommitFiberRoot() {}, onCommitFiberRoot() { w.__rr.commits++; } };
  });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(([e, t]) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); if (t) localStorage.setItem('wc_session_token', JSON.stringify(t)); }, [exam, TOK[exam] || null]);
  await p0.close();
  return ctx;
}
async function page(ctx) {
  const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
  await c.send('Emulation.setCPUThrottlingRate', { rate: CPU }); await c.send('Network.enable');
  await c.send('Network.emulateNetworkConditions', { offline: false, latency: LAT, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  const req = new Map(); p.__api = [];
  c.on('Network.responseReceived', (e) => { if (e.response.url.includes('/api/') && !e.response.url.includes('/perf/v1') && !e.response.url.includes('/telemetry')) req.set(e.requestId, { url: e.response.url.replace(B, ''), status: e.response.status, st: e.response.headers['server-timing'] || e.response.headers['Server-Timing'] || '', q: e.response.headers['x-perf135-q'], sw: e.response.fromServiceWorker, disk: e.response.fromDiskCache, raw: 0, t: Date.now() }); });
  c.on('Network.dataReceived', (e) => { const r = req.get(e.requestId); if (r) r.raw += e.dataLength; });
  c.on('Network.loadingFinished', (e) => { const r = req.get(e.requestId); if (r) { r.enc = e.encodedDataLength; p.__api.push(r); req.delete(e.requestId); } });
  return p;
}
const mark = async (p) => { p.__api.length = 0; return p.evaluate(() => window.__rr.commits).catch(() => 0); };
const take = async (p, c0, ms, extra = {}) => { await p.waitForTimeout(300); const commits = (await p.evaluate(() => window.__rr.commits)) - c0;
  return { ms: Math.round(ms), commits, api: p.__api.map((r) => ({ u: r.url.slice(0, 110), s: r.status, enc: r.enc, raw: r.raw, app: Number((/app;dur=([\d.]+)/.exec(r.st) || [])[1] ?? NaN), db: Number((/db;dur=([\d.]+)/.exec(r.st) || [])[1] ?? NaN), q: r.q == null ? null : Number(r.q), sw: r.sw || r.disk || undefined })), ...extra }; };
async function tapTo(p, tap, target, opts = {}) {
  await p.locator(tap).first().waitFor({ state: 'attached', timeout: 45000 }); await p.locator(tap).first().scrollIntoViewIfNeeded().catch(() => undefined);
  await p.waitForTimeout(opts.settle ?? 1500); const c0 = await mark(p);
  const t0 = await p.evaluate(() => performance.now()); await p.locator(tap).first().click({ noWaitAfter: true, timeout: 10000 });
  await (opts.vis ? waitVis : waitTop)(p, target); const t1 = await paintNow(p);
  const res = await p.evaluate(([a, b]) => performance.getEntriesByType('resource').filter((e) => e.startTime >= a - 5 && e.startTime <= b).map((e) => [e.name.replace(location.origin, '').slice(0, 70), Math.round(e.startTime - a), Math.round(e.responseEnd - a), e.transferSize]), [t0, t1]);
  return take(p, c0, t1 - t0, { res });
}

const J = {
  async J1(ctx) { const p = await page(ctx); const c0 = 0; await p.goto(B + '/home', { waitUntil: 'commit' }); await waitTop(p, HOME, 90000); const t = await paintNow(p); const r = await take(p, c0, t); await p.waitForTimeout(9000); await p.close(); return r; }, // SW installs meanwhile
  async J2(ctx) { const p = await page(ctx); await p.goto(B + '/home', { waitUntil: 'commit' }); await waitTop(p, HOME, 60000); const t = await paintNow(p); const r = await take(p, 0, t); await p.waitForTimeout(3000); await p.close(); return r; },
  async J3(ctx, st) { const p = st.p = await page(ctx); await p.goto(`${B}/chapter/${CH}`); return tapTo(p, '[data-testid="chapter-rapid-fire"]', '[data-testid="rf-option-0"]', { settle: 2500 }); },
  async J4(ctx, st) { const p = st.p; await p.waitForTimeout(1200);
    const prompt0 = await p.locator('[data-testid="rf-card-prompt"]').first().innerText().catch(() => '');
    const a = await tapTo(p, '[data-testid="rf-option-0"]', '[data-testid="rf-feedback"]', { settle: 300 });
    await p.waitForFunction(() => { const b = document.querySelector('[data-testid="rf-next-button"]'); return b && b.getAttribute('aria-disabled') !== 'true'; }, null, { timeout: 15000 }).catch(() => undefined);
    await p.waitForTimeout(300); const c0 = await mark(p); const t0 = await p.evaluate(() => performance.now());
    await p.locator('[data-testid="rf-next-button"]').first().click({ noWaitAfter: true });
    await p.waitForFunction((pr) => { const e = document.querySelector('[data-testid="rf-card-prompt"]'); return e && e.innerText !== pr && document.querySelector('[data-testid="rf-option-0"]'); }, prompt0, { timeout: 30000, polling: 16 });
    const b = await take(p, c0, (await paintNow(p)) - t0); await p.close();
    return { ms: a.ms + b.ms, answer_ms: a.ms, next_ms: b.ms, commits: a.commits + b.commits, api: [...a.api, ...b.api] }; },
  async J5(ctx) { const p = await page(ctx); await p.goto(`${B}/rank-neet-chances`); await waitTop(p, '[data-testid="chances-state-pick-empty"]');
    await p.locator('[data-testid="chances-state-pick-empty"]').first().click(); await waitTop(p, '[data-testid="chances-pick-MH"]');
    const a = await tapTo(p, '[data-testid="chances-pick-MH"]', '[data-testid="chances-rank-air"]', { settle: 500 }); // state picked -> its data -> the rank ask
    await p.locator('[data-testid="chances-rank-air"]').first().fill(process.env.AIR || '40000');
    const b = await tapTo(p, '[data-testid="chances-rank-save"]', '[data-testid^="chances-row-"]', { settle: 600 }); await p.close();
    return { ms: a.ms + b.ms, pick_ms: a.ms, save_ms: b.ms, commits: a.commits + b.commits, api: [...a.api, ...b.api] }; },
  async J6(ctx) { const p = await page(ctx); await p.goto(`${B}/colleges`); await waitTop(p, '[data-testid^="colleges-row-"]');
    const r = await tapTo(p, '[data-testid^="colleges-row-"]:not([data-testid$="-cover"])', '[data-testid="college-name"]'); await p.close(); return r; },
  async J7(ctx) { const p = await page(ctx); await p.goto(`${B}/match`); await waitTop(p, `[data-testid="match-chapter-${MCH}"]`);
    await p.locator(`[data-testid="match-chapter-${MCH}"]`).first().click(); await p.waitForTimeout(800);
    const r = await tapTo(p, '[data-testid="match-play"]', '[data-testid="match-board"]', { vis: true }); await p.close(); return r; }, // the first-round coach card overlays the board: on screen, not on top
  async J8(ctx) { const p = await page(ctx); await p.goto(`${B}/home`); await waitTop(p, '[data-testid="story-ring-formula"]'); await p.waitForTimeout(2500);
    await p.locator('[data-testid="story-ring-formula"]').first().click(); await waitTop(p, '[data-testid^="formula-ring-"]');
    const r = await tapTo(p, '[data-testid^="formula-ring-"]', '[data-testid="story-slide"]'); await p.close(); return r; },
};
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const only = ONLY ? ONLY.split(',') : ['J1', 'J2', 'J3', 'J4', 'J5', 'J6', 'J8', 'J7']; const runs = []; // J7 last: an unfinished Match round prompts on the next Home
fs.mkdirSync(OUT, { recursive: true });
for (let i = 0; i < Number(RUNS); i++) {
  const run = { i, at: new Date().toISOString(), load: fs.readFileSync('/proc/loadavg', 'utf8').split(' ').slice(0, 3).join(' ') };
  const ctxJ = await newCtx(browser, 'JEE'), ctxN = await newCtx(browser, 'NEET'); const st = {};
  for (const k of only) {
    const guard = setTimeout(() => { console.error(k, 'hard timeout'); process.exit(3); }, 180000);
    try { run[k] = await J[k](k === 'J5' ? ctxN : ctxJ, st); }
    catch (e) { run[k] = { err: String(e).slice(0, 200) }; const pg = st.p && !st.p.isClosed() ? st.p : (k === 'J5' ? ctxN : ctxJ).pages().slice(-1)[0]; if (pg) await pg.screenshot({ path: `/tmp/p135/fail_${LABEL}_${k}.png` }).catch(() => undefined); }
    clearTimeout(guard);
    if (k === 'J3' && run.J3.err && only.includes('J4')) run.J4 = { err: 'J3 failed' };
    if (k === 'J4' && st.p && !st.p.isClosed()) await st.p.close();
    console.error(LABEL, i, k, run[k].err || run[k].ms, run[k].err ? '' : `api=${run[k].api.length} commits=${run[k].commits}`);
  }
  if (only.includes('J5')) { const p = await ctxN.newPage(); await p.goto(`${B}/manifest.json`); await p.close(); }
  await ctxJ.close(); await ctxN.close(); runs.push(run);
  if (only.includes('J3') && !only.includes('J4')) { /* nothing */ }
}
const med = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.floor((s.length - 1) / 2)] : null; };
const sum = Object.fromEntries(only.map((k) => [k, { median: med(runs.map((r) => r[k]?.ms)), runs: runs.map((r) => r[k]?.ms ?? r[k]?.err?.slice(0, 40)) }]));
fs.writeFileSync(`${OUT}/${LABEL}.json`, JSON.stringify({ label: LABEL, dir: DIR, api_port: API_PORT, cpu: CPU, lat: LAT, summary: sum, runs }, null, 1));
console.log(JSON.stringify(sum));
await browser.close(); srv.close();
