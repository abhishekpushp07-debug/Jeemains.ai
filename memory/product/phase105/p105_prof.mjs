// Phase 105: where the main thread goes in one interaction, by source module (CPU profile mapped through the export's
// indexed source maps: build it with `expo export --source-maps`).
//   node p105_prof.mjs <export dir with maps> <scenario: return|quiz|rank|colleges> [cpu=6]
// return:   Home → Physics → Back → tap Colleges at once (the Phase 102 "return transition" case)
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, SC = 'return', CPU = '6'] = process.argv.slice(2);
const cache = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: { ...req.headers, host: 'localhost:8001' } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json|css)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(cache.get(f));
}).listen(8215);
const B = 'http://localhost:8215';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
await page.goto(`${B}/manifest.json`);
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p105prof' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
await cdp.send('Emulation.setCPUThrottlingRate', { rate: Number(CPU) });
if (SC === 'cold') { await page.evaluate(() => localStorage.setItem('witcards.onboarded', JSON.stringify(true))); await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start'); }
await page.goto(`${B}/home`); await page.getByTestId(SC === 'cold' ? 'home-tile-physics' : 'home-explore-grid').waitFor({ timeout: 90000 }); if (SC !== 'cold') await page.waitForTimeout(9000);
if (SC === 'survey') {
  for (const r of ['/home', '/colleges', '/subject/physics', '/match', '/quiz', '/rank', '/battles', '/mission', '/formula', '/me', '/stories/jee-physics-11', '/cards/important?subject=physics', '/rapid/daily']) {
    await page.goto(B + r); await page.waitForTimeout(6000);
    const m = await page.evaluate(async () => { const mut = {}; const o = new MutationObserver((ms) => { for (const x of ms) { const el = x.target; const k = (el.closest && el.closest('[data-testid]')?.dataset.testid || el.tagName); mut[k] = (mut[k] || 0) + 1; } }); o.observe(document.body, { attributes: true, subtree: true, attributeFilter: ['style'] }); await new Promise((z) => setTimeout(z, 3000)); o.disconnect(); return Object.entries(mut).sort((a, b) => b[1] - a[1]).slice(0, 5); });
    console.log('SURVEY', r, JSON.stringify(m));
  }
  await browser.close(); srv.close(); process.exit(0);
}
if (SC !== "cold") { await cdp.send("Profiler.enable"); await cdp.send("Profiler.setSamplingInterval", { interval: 200 }); }
const TRACE = process.env.TRACE === '1'; const events = [];
if (TRACE) { cdp.on('Tracing.dataCollected', (d) => events.push(...d.value)); }
let t0, ready;
if (SC === 'return') {
  await page.getByTestId('home-tile-physics').click(); await page.getByTestId('subject-totals').waitFor(); await page.waitForTimeout(2500);
  await page.evaluate(() => { window.__mut = {}; new MutationObserver((ms) => { for (const m of ms) { const el = m.target; const k = (el.closest && el.closest('[data-testid]')?.dataset.testid || el.tagName) + ' ' + m.attributeName; window.__mut[k] = (window.__mut[k] || 0) + 1; } }).observe(document.body, { attributes: true, subtree: true, attributeFilter: ['style'] }); });
  await cdp.send('Profiler.start'); if (TRACE) await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack', transferMode: 'ReportEvents' });
  await page.getByTestId('subject-back').click({ noWaitAfter: true }).catch(() => page.goBack());
  await page.getByTestId('home-tile-colleges').waitFor({ state: 'visible' });
  t0 = Date.now(); await page.getByTestId('home-tile-colleges').click({ noWaitAfter: true });
  await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 30000 }); ready = Date.now() - t0;
  console.log('MUTATIONS:', JSON.stringify(Object.entries(await page.evaluate(() => window.__mut)).sort((a, b) => b[1] - a[1]).slice(0, 14)));
} else if (SC === 'cscroll') { // Colleges: open, settle, then the audit's scroll (wheel steps) under trace + profile; fps from rAF
  await page.goto("http://localhost:8215/colleges"); await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 60000 }); await page.waitForTimeout(3000);
  await page.evaluate(() => { window.__f = []; let l = performance.now(); const t = (n) => { window.__f.push(n - l); l = n; if (window.__f.length < 100000) requestAnimationFrame(t); }; requestAnimationFrame(t); });
  await cdp.send('Profiler.start'); if (TRACE) await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline', transferMode: 'ReportEvents' });
  await page.mouse.move(195, 600);
  for (let k = 0; k < 60; k++) { await page.mouse.wheel(0, 120); await page.waitForTimeout(50); }
  for (let k = 0; k < 30; k++) { await page.mouse.wheel(0, -120); await page.waitForTimeout(50); }
  const f = await page.evaluate(() => window.__f.slice(5)); const tot = f.reduce((a, b) => a + b, 0);
  console.log('CSCROLL fps', Math.round(f.length / tot * 1000 * 10) / 10, 'long50', f.filter((x) => x > 50).length, 'worst', Math.round(Math.max(...f)));
  ready = null;
} else if (SC.startsWith('tap:')) { // tap:<route>:<testid> - settle on the route, then profile the tap and 3 s after it
  const [, route, id] = SC.split(':');
  await page.goto('http://localhost:8215' + route); await page.getByTestId(id).first().waitFor({ timeout: 60000 }); await page.waitForTimeout(3500);
  await page.evaluate(() => { window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push(Math.round(e.duration)); }).observe({ type: 'longtask', buffered: false }); });
  await cdp.send('Profiler.start'); if (TRACE) await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline', transferMode: 'ReportEvents' });
  t0 = Date.now(); await page.getByTestId(id).first().click({ noWaitAfter: true }); await page.waitForTimeout(3000); ready = null;
  console.log('LONGTASKS', JSON.stringify(await page.evaluate(() => window.__lt)));
} else if (SC === 'idle') {
  await cdp.send('Profiler.start'); if (TRACE) await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.stack', transferMode: 'ReportEvents' });
  await page.evaluate(() => { window.__mut = {}; new MutationObserver((ms) => { for (const m of ms) { const el = m.target; const k = (el.closest && el.closest('[data-testid]')?.dataset.testid || el.tagName) + ' ' + m.attributeName; window.__mut[k] = (window.__mut[k] || 0) + 1; } }).observe(document.body, { attributes: true, subtree: true, attributeFilter: ['style', 'class', 'd', 'transform', 'cx', 'cy', 'offset', 'stop-color'] }); });
  await page.waitForTimeout(4000); ready = null;
  console.log('MUTATIONS / 4 s:', JSON.stringify(Object.entries(await page.evaluate(() => window.__mut)).sort((a, b) => b[1] - a[1]).slice(0, 15)));
} else if (SC === 'cold') { ready = null; // profiled from navigation to the first Home tile
} else {
  const id = { quiz: 'tab-quiz', rank: 'rank-card-cutoff', colleges: 'home-tile-colleges', match: 'match-bubble' }[SC];
  await cdp.send('Profiler.start'); if (TRACE) await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline', transferMode: 'ReportEvents' });
  t0 = Date.now(); await page.getByTestId(id).click({ noWaitAfter: true });
  if (SC === 'colleges') { await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 30000 }); ready = Date.now() - t0; } else { await page.waitForTimeout(3000); ready = null; }
}
await page.waitForTimeout(800);
const { profile } = await cdp.send('Profiler.stop');
if (TRACE) {
  const done = new Promise((r) => cdp.once('Tracing.tracingComplete', r)); await cdp.send('Tracing.end'); await done;
  const main = events.find((e) => e.name === 'thread_name' && e.args?.name === 'CrRendererMain');
  const agg = {}; for (const e of events) if (e.ph === 'X' && main && e.tid === main.tid && e.pid === main.pid && e.dur) agg[e.name] = (agg[e.name] || 0) + e.dur / 1000;
  const top = Object.entries(agg).sort((a, b) => b[1] - a[1]).slice(0, 14);
  if (process.env.DUMP) fs.writeFileSync("/tmp/p105/trace.json", JSON.stringify(events));
  console.log('TRACE main thread ms (nested):', top.map(([k, v]) => `${k} ${Math.round(v)}`).join(' | '));
  const lay = events.filter((e) => e.ph === 'X' && e.name === 'Layout' && e.dur > 30000).map((e) => [Math.round(e.dur / 1000), e.args?.beginData?.dirtyObjects, e.args?.beginData?.totalObjects]);
  console.log('big layouts', JSON.stringify(lay.slice(0, 12)));
  const who = {}; for (const e of events) { if (!/ScheduleStyleRecalculation|InvalidateLayout|StyleInvalidatorInvalidationTracking|PaintInvalidation/.test(e.name)) continue; const st = e.args?.data?.stackTrace || e.args?.beginData?.stackTrace; if (!st || !st.length) continue; const fr = st.find((f) => /src\/|_expo/.test(f.url) && !/react-dom|react-native-web|reanimated/.test(modOf(f.url, f.lineNumber, f.columnNumber))) || st[0]; const k = e.name + ' ' + modOf(fr.url, fr.lineNumber, fr.columnNumber); who[k] = (who[k] || 0) + 1; }
  console.log('style invalidations by caller:', JSON.stringify(Object.entries(who).sort((a, b) => b[1] - a[1]).slice(0, 12)));
}
// self time per node, then map (file, line, col) → module through the indexed maps
const dt = {}; profile.samples.forEach((id, i) => { dt[id] = (dt[id] || 0) + (profile.timeDeltas[i] || 0) / 1000; });
const maps = {};
const modOf = (url, line, col) => {
  const f = url.split('/').pop(); if (!f.endsWith('.js')) return url ? f : '(native)';
  if (!(f in maps)) { const mp = path.join(DIR, '_expo/static/js/web', f + '.map'); maps[f] = fs.existsSync(mp) ? JSON.parse(fs.readFileSync(mp, 'utf8')).sections : null; }
  const s = maps[f]; if (!s) return f;
  let lo = 0, hi = s.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; const o = s[m].offset; if (o.line < line || (o.line === line && o.column <= col)) lo = m; else hi = m - 1; }
  return ((s[lo].map.sources || ['?'])[0] || '?').replace(/.*\/(node_modules|frontend)\//, '');
};
const by = {}; let total = 0;
for (const n of profile.nodes) { const t = dt[n.id] || 0; if (!t) continue; total += t; const k = n.callFrame.url ? modOf(n.callFrame.url, n.callFrame.lineNumber, n.callFrame.columnNumber) : `(${n.callFrame.functionName || 'program'})`; by[k] = (by[k] || 0) + t; }
const fn = {}; for (const n of profile.nodes) { const t = dt[n.id] || 0; if (!t || !n.callFrame.url) continue; const m = modOf(n.callFrame.url, n.callFrame.lineNumber, n.callFrame.columnNumber); if (!/^\/?(src|app)\//.test(m)) continue; const k = m + ' ' + (n.callFrame.functionName || '?'); fn[k] = (fn[k] || 0) + t; }
console.log('TOP src functions (self ms):', JSON.stringify(Object.entries(fn).sort((a, b) => b[1] - a[1]).slice(0, 15).map(([k, v]) => [k, Math.round(v)])));
console.log('scenario', SC, 'ready ms', ready, 'profiled ms', Math.round(total));
for (const [k, v] of Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 28)) console.log(String(Math.round(v)).padStart(6), k);
await browser.close(); srv.close();
