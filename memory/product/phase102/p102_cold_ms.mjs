// Phase 102 part 2 (P2): where does a cold Home start spend its time? node p102_cold.mjs <export dir> [runs=1] [profile=0]
// Fresh profile, 6x CPU, Fast 4G. Prints: script download ends, long tasks, the TTI marker (Home tiles interactive),
// and with profile=1 the top self-time functions and the inclusive time of each module factory (by its first line).
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const RUNS = Number(process.argv[3] ?? 1); const PROF = process.argv[4] === '1';
const PORT = 8213; const cache = new Map();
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
  await page.addInitScript(() => { window.__ms = {}; const want = ['boot-splash', 'home-logo', 'home-stories-row', 'home-tile-physics', 'home-tile-colleges', 'home-big-cards', 'glass-tab-bar'];
    new MutationObserver(() => { for (const w of want) if (!window.__ms[w] && document.querySelector(`[data-testid="${w}"]`)) window.__ms[w] = Math.round(performance.now()); }).observe(document, { subtree: true, childList: true });
    window.__lt = []; new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([Math.round(e.startTime), Math.round(e.duration)]); }).observe({ type: 'longtask', buffered: true }); });
  await page.goto(`http://localhost:${PORT}/manifest.json`);
  await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-cold' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  if (PROF) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 500 }); await cdp.send('Profiler.start'); }
  const t0 = Date.now();
  await page.goto(`http://localhost:${PORT}/home`, { waitUntil: 'commit' });
  await page.getByTestId('home-tile-colleges').waitFor({ timeout: 90000 });
  const tti = Date.now() - t0;
  const r = await page.evaluate(() => ({
    nav: performance.getEntriesByType('navigation')[0]?.responseEnd | 0,
    res: performance.getEntriesByType('resource').filter((e) => /\.js$/.test(e.name)).map((e) => [e.name.split('/').pop().slice(0, 28), Math.round(e.startTime), Math.round(e.responseEnd), e.encodedBodySize]),
    ms: window.__ms, lt: window.__lt, now: Math.round(performance.now()),
  }));
  out.push({ tti, ...r }); console.log(JSON.stringify({ tti, ms: r.ms, nav: r.nav, js: r.res, long: r.lt.filter((x) => x[1] > 80) }));
  if (PROF) {
    const { profile } = await cdp.send('Profiler.stop');
    fs.writeFileSync(`/tmp/p102/cold_profile_${i}.json`, JSON.stringify(profile));
    const by = new Map(profile.nodes.map((n) => [n.id, n])); const par = new Map(); for (const n of profile.nodes) for (const c of n.children || []) par.set(c, n.id);
    const self = new Map(); const cat = new Map();
    profile.samples.forEach((id, k) => { const d = (profile.timeDeltas[k] || 0) / 1000; const f = by.get(id).callFrame; const key = `${f.functionName || '(anon)'} ${f.url.split('/').pop().slice(0, 20)}:${f.lineNumber}`; self.set(key, (self.get(key) || 0) + d);
      const c = f.url ? f.url.split('/').pop().split('-')[0] : f.functionName; cat.set(c, (cat.get(c) || 0) + d); });
    console.log('BY FILE', JSON.stringify([...cat].sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => [k, Math.round(v)])));
    for (const [k, v] of [...self].sort((a, b) => b[1] - a[1]).slice(0, 25)) console.log(String(Math.round(v)).padStart(6), k);
  }
  await ctx.close();
}
const v = out.map((o) => o.tti).sort((a, b) => a - b); console.log('MEDIAN tti', v[Math.floor(v.length / 2)], v);
await browser.close(); srv.close();
