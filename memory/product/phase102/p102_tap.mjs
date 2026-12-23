// Phase 102 part 2 (P1): tap-to-response after returning to Home.
// node p102_tap.mjs <export dir> [runs=5] [profile=0]
// Flow per run (fresh profile, 6x CPU, Fast 4G): Home -> settle 8 s -> Physics -> 4 s -> back -> settle 1.5 s -> tap Colleges.
// Measures: input delay + time to next paint of the tap (Event Timing), tap -> first Colleges row visible,
// long tasks after the tap. With profile=1 also a CPU profile of the 3 s after the tap (self time by function, top 30).
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const RUNS = Number(process.argv[3] ?? 5); const PROF = process.argv[4] === '1' || process.argv[4] === '2'; const EARLY = process.argv[4] === '2'; const TRACE = process.argv[4] === '3'; // 3: a timeline trace of the 450 ms after the tap // 2: profile only the first 450 ms after the tap
const PORT = 8212;
const cache = new Map();
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}) });
  res.end(cache.get(f));
}).listen(PORT);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const out = [];
for (let i = 0; i < RUNS; i++) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
  await cdp.send('Network.enable');
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 });
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  await page.addInitScript(() => {
    window.__commits = []; window.__watch = false;
    const nameOf = (f) => { const t = f.type; return (t && (t.displayName || t.name || (t.render && (t.render.displayName || t.render.name)))) || (typeof t === 'string' ? t : '?'); };
    window.__REACT_DEVTOOLS_GLOBAL_HOOK__ = { supportsFiber: true, renderers: new Map(), inject() { return 1; }, onCommitFiberRoot(_id, root) {
      if (!window.__watch) return; const changed = []; let rendered = 0;
      const walk = (f) => { while (f) { const a = f.alternate; if (a && (f.tag === 0 || f.tag === 1 || f.tag === 11 || f.tag === 15)) { if (f.memoizedState !== a.memoizedState) changed.push(nameOf(f)); } if (f.flags & 1) rendered++; walk(f.child); f = f.sibling; } };
      walk(root.current.child); window.__commits.push([Math.round(performance.now()), changed.slice(0, 12), rendered]);
    }, onCommitFiberUnmount() {}, onPostCommitFiberRoot() {}, checkDCE() {} };
    window.__tap = [];
    // tap -> response: from the pointerdown to the first frame after it has painted (rAF, then a task after the paint)
    document.addEventListener('pointerdown', (e) => { const t = performance.now(); requestAnimationFrame(() => setTimeout(() => window.__tap.push(Math.round(performance.now() - t)), 0)); }, true);
    window.__ev = []; window.__lt = []; window.__oh = [0, 0];
    const d = Object.getOwnPropertyDescriptor(HTMLElement.prototype, 'offsetHeight');
    Object.defineProperty(HTMLElement.prototype, 'offsetHeight', { configurable: true, get() { const t = performance.now(); const v = d.get.call(this); window.__oh[0]++; window.__oh[1] += performance.now() - t; if (window.__ohw) { const k = (this.closest('[data-testid]')?.getAttribute('data-testid') ?? '-').replace(/(iit|nit|iiit|aiims|[a-z]+-\d)[a-z0-9-]*/g, '*'); window.__ohw[k] = (window.__ohw[k] ?? 0) + 1; } return v; } });
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__ev.push([e.name, e.startTime, e.processingStart - e.startTime, e.duration]); }).observe({ type: 'event', durationThreshold: 16, buffered: true });
    new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true });
  });
  await page.goto(`http://localhost:${PORT}/manifest.json`);
  await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-tap' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  await page.goto(`http://localhost:${PORT}/home`, { waitUntil: 'commit' });
  await page.getByTestId('home-tile-colleges').waitFor({ timeout: 90000 }); await page.waitForTimeout(8000);
  await page.getByTestId('home-tile-physics').click(); await page.waitForTimeout(4000);
  await page.goBack(); await page.getByTestId('home-tile-colleges').waitFor(); await page.waitForTimeout(Number(process.env.SETTLE ?? 1500));
  if (PROF) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start'); }
  const dom0 = await page.evaluate(() => { window.__oh = [0, 0]; window.__ohw = {}; return document.querySelectorAll('*').length; });
  const chunks = []; if (TRACE) { cdp.on('Tracing.dataCollected', (d) => chunks.push(...d.value)); await cdp.send('Tracing.start', { categories: 'devtools.timeline,disabled-by-default-devtools.timeline', transferMode: 'ReportEvents' }); }
  await page.evaluate(() => { window.__commits = []; window.__watch = true; window.__tap = []; });
  const m0 = await page.evaluate(() => performance.now()); const t0 = Date.now();
  await page.getByTestId('home-tile-colleges').click({ noWaitAfter: true });
  if (TRACE) {
    await page.waitForTimeout(450); const done = new Promise((r) => cdp.once('Tracing.tracingComplete', r)); await cdp.send('Tracing.end'); await done;
    const main = chunks.filter((e) => e.ph === 'X' && e.dur); const t1 = Math.min(...main.map((e) => e.ts));
    const agg = new Map(); for (const e of main) { if (e.ts - t1 > 450000) continue; agg.set(e.name, (agg.get(e.name) ?? 0) + e.dur / 1000); }
    console.log('TRACE', JSON.stringify([...agg].sort((a, b) => b[1] - a[1]).slice(0, 22).map(([k, v]) => [k, Math.round(v)])));
    fs.writeFileSync('/tmp/p102/tap_trace.json', JSON.stringify(chunks));
  }
  let early = null; if (EARLY) { await page.waitForTimeout(450); early = (await cdp.send('Profiler.stop')).profile; }
  await page.locator('[data-testid^="colleges-row-"]').first().waitFor({ timeout: 90000 });
  const open = Date.now() - t0;
  await page.waitForTimeout(500);
  const r = await page.evaluate((m0) => ({
    ev: window.__ev.filter((e) => e[1] >= m0 - 5 && /pointer|click|mouse/.test(e[0])),
    lt: window.__lt.filter((e) => e[0] >= m0 - 5), oh: window.__oh.map(Math.round), res: performance.getEntriesByType('resource').filter((e) => e.responseEnd > m0).map((e) => [e.name.split('/').pop().slice(0, 34), Math.round(e.startTime - m0), Math.round(e.responseEnd - m0), e.transferSize]), paint: window.__tap[0] ?? null, commits: window.__commits.filter((c) => c[0] < m0 + 2500).map((c) => [c[0] - Math.round(m0), c[1].join(','), c[2]]), ohw: Object.entries(window.__ohw).sort((a, b) => b[1] - a[1]).slice(0, 25), dom: document.querySelectorAll('*').length,
  }), m0);
  const tap = r.ev.reduce((a, e) => Math.max(a, e[3]), 0), delay = r.ev.reduce((a, e) => Math.max(a, e[2]), 0);
  const lt = r.lt.map((e) => [Math.round(e[0] - m0), Math.round(e[1])]);
  out.push({ open, response: r.paint, tap: Math.round(tap), input_delay: Math.round(delay), events: r.ev.map((e) => [e[0], Math.round(e[1] - m0), Math.round(e[2]), Math.round(e[3])]), commits: r.commits, res: r.res, long_tasks: lt, measures: r.oh, dom_before: dom0, dom_after: r.dom });
  console.log(JSON.stringify(out.at(-1)));
  if (PROF) {
    const profile = early ?? (await cdp.send('Profiler.stop')).profile;
    const self = new Map(); const dt = profile.timeDeltas; const byId = new Map(profile.nodes.map((n) => [n.id, n]));
    profile.samples.forEach((id, k) => { const n = byId.get(id); const f = n.callFrame; const key = `${f.functionName || '(anon)'} ${f.url.split('/').pop().slice(0, 24)}:${f.lineNumber}`; self.set(key, (self.get(key) ?? 0) + (dt[k] ?? 0) / 1000); });
    const top = [...self.entries()].sort((a, b) => b[1] - a[1]).slice(0, 30);
    for (const [k, v] of top) console.log(String(Math.round(v)).padStart(6), k);
    fs.writeFileSync(`/tmp/p102/tap_profile_${i}.json`, JSON.stringify(profile));
  }
  await ctx.close();
}
const med = (k) => { const v = out.map((o) => o[k]).sort((a, b) => a - b); return v[Math.floor(v.length / 2)]; };
console.log('MEDIAN', JSON.stringify({ open: med('open'), response: med('response'), responses: out.map((o) => o.response), tap: med('tap'), input_delay: med('input_delay'), runs: out.map((o) => o.open) }));
await browser.close(); srv.close();
