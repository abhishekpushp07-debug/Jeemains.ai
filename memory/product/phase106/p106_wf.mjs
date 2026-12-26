// Phase 106 part 2: cold/warm start waterfall. node p106_wf.mjs <exportDir|URL> <cpu> [warm]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test'); const zlib = require('zlib');
const [SRC, CPU = '1', WARM] = process.argv.slice(2);
let BASE = SRC, srv;
if (!/^https?:/.test(SRC)) {
  BASE = 'http://localhost:8215';
  srv = http.createServer((req, res) => {
    if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
    let f = path.join(SRC, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(SRC, 'index.html');
    const b = fs.readFileSync(f); const ty = f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : f.endsWith('.ttf') ? 'font/ttf' : f.endsWith('.json') ? 'application/json' : f.endsWith('.png') ? 'image/png' : f.endsWith('.webp') ? 'image/webp' : 'application/octet-stream';
    const cc = /_expo\/static\//.test(f) ? 'public, max-age=31536000, immutable' : 'no-cache';
    if (/\.(js|html|css|json|ttf)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) { res.writeHead(200, { 'content-encoding': 'gzip', 'content-type': ty, 'cache-control': cc }); res.end(zlib.gzipSync(b)); } else { res.writeHead(200, { 'content-type': ty, 'cache-control': cc }); res.end(b); }
  }).listen(8215);
}
const NET = { offline: false, latency: 150, downloadThroughput: 9 * 1024 * 1024 / 8, uploadThroughput: 1.5 * 1024 * 1024 / 8 };
const init = () => {
  window.__lt = []; window.__m = {};
  try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); } catch {}
  const mark = (k) => { if (!(k in window.__m)) window.__m[k] = Math.round(performance.now()); };
  const tick = () => {
    const q = (s) => document.querySelector(s);
    if (q('#root') && q('#root').children.length) mark('root-child');
    if (q('[data-testid="boot-splash"]')) mark('rn-splash-in');
    if (window.__m['root-child'] && !document.getElementById('boot-splash')) mark('html-splash-gone');
    if (q('[data-testid="home-screen"]')) mark('home-screen');
    const t = q('[data-testid="home-tile-physics"]'); if (t && t.getBoundingClientRect().width > 0) mark('physics-tile');
    if (window.__m['rn-splash-in'] && !q('[data-testid="boot-splash"]')) mark('rn-splash-gone');
    if (performance.now() < 30000) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  document.fonts?.addEventListener?.('loadingdone', (e) => { for (const f of e.fontfaces) mark('font ' + f.family); });
};
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 } }); await ctx.addInitScript(init);
const p0 = await ctx.newPage(); await p0.goto(`${BASE}/manifest.json`).catch(() => undefined);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p106wf-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }).catch(() => undefined); console.log('seed', await p0.evaluate(() => localStorage.getItem('witcards.exam')).catch((e) => String(e).slice(0, 120)), p0.url());
async function load() {
  const p = await ctx.newPage(); const c = await ctx.newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', NET); await c.send('Emulation.setCPUThrottlingRate', { rate: Number(CPU) });
  const ev = []; if (process.env.TRACE) { c.on('Tracing.dataCollected', (e) => ev.push(...e.value)); await c.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack', transferMode: 'ReportEvents' }); }
  await p.goto(`${BASE}/home`, { waitUntil: 'commit' }); await p.waitForTimeout(9000);
  if (process.env.TRACE) {
    const done = new Promise((r) => c.once('Tracing.tracingComplete', r)); await c.send('Tracing.end'); await done;
    const main = ev.find((e) => e.name === 'thread_name' && e.args?.name === 'CrRendererMain');
    const M = (e) => main && e.tid === main.tid && e.pid === main.pid;
    const nav = ev.find((e) => e.name === 'navigationStart' || e.name === 'markAsMainFrame') || ev.find((e) => M(e) && e.ph === 'X');
    const t0 = ev.filter((e) => e.name === 'navigationStart').map((e) => e.ts).pop() ?? nav.ts;
    const maps = {}; const modOf = (url, line, col) => { const f = (url || '').split('/').pop(); if (!f.endsWith('.js')) return f || '-'; const dir = /^https?:/.test(SRC) ? null : path.join(SRC, '_expo/static/js/web', f + '.map'); if (!(f in maps)) maps[f] = dir && fs.existsSync(dir) ? JSON.parse(fs.readFileSync(dir, 'utf8')).sections : null; const s = maps[f]; if (!s) return f; let lo = 0, hi = s.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; const o = s[m].offset; if (o.line < line || (o.line === line && o.column <= col)) lo = m; else hi = m - 1; } return ((s[lo].map.sources || ['?'])[0] || '?').replace(/.*\/(node_modules|frontend)\//, ''); };
    const tasks = ev.filter((e) => M(e) && e.ph === 'X' && e.name === 'RunTask' && e.dur > 50000);
    for (const t of tasks) { const inner = ev.filter((e) => M(e) && e.ph === 'X' && e.ts >= t.ts && e.ts < t.ts + t.dur && e.dur > 3000 && /FunctionCall|EvaluateScript|TimerFire|FireAnimationFrame|EventDispatch|v8.compile|ParseHTML|UpdateLayoutTree|Layout|Paint|RunMicrotasks|FireIdleCallback/.test(e.name)).slice(0, 6).map((e) => { const d = e.args?.data || {}; return `${e.name}${d.url ? ':' + modOf(d.url, d.lineNumber, d.columnNumber) + ' ' + (d.functionName || '') : d.type ? ':' + d.type : ''} ${Math.round(e.dur / 1000)}`; }); console.log('TASK', Math.round((t.ts - t0) / 1000), Math.round(t.dur / 1000), inner.join(' | ')); }
  } console.log('at', await p.evaluate(() => location.pathname + ' ' + [...document.querySelectorAll('[data-testid]')].slice(0, 12).map((e) => e.dataset.testid).join(',')));
  const r = await p.evaluate(() => ({ pm: performance.getEntriesByType('mark').map((e) => [e.name, Math.round(e.startTime)]).slice(0, 12), m: window.__m, lt: window.__lt, res: performance.getEntriesByType('resource').map((e) => [e.name.replace(location.origin, '').replace(/\?.*/, '').slice(-60), Math.round(e.startTime), Math.round(e.responseEnd), e.transferSize, e.encodedBodySize, e.decodedBodySize]), nav: (() => { const n = performance.getEntriesByType('navigation')[0]; return [Math.round(n.responseEnd), Math.round(n.domContentLoadedEventEnd), Math.round(n.loadEventEnd), n.transferSize]; })() }));
  await p.close(); return r;
}
const cold = await load(); const out = { cold };
if (WARM) out.warm = await load();
for (const [k, r] of Object.entries(out)) {
  console.log(`== ${k} cpu=${CPU} nav(respEnd,DCL,load,bytes)=${r.nav}`);
  console.log('marks', JSON.stringify(Object.entries(r.m).sort((a, b) => a[1] - b[1]))); console.log('perf marks', JSON.stringify(r.pm));
  console.log('longtasks', JSON.stringify(r.lt.filter(([, d]) => d >= 50)));
  for (const x of r.res.filter((x) => x[2] < 6000).sort((a, b) => a[1] - b[1])) console.log('  res', JSON.stringify(x));
}
await b.close(); if (srv) srv.close();
