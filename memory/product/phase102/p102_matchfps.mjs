// Phase 102 part 2 (P5, REQ-10209): Match frames at 4x CPU. node p102_matchfps.mjs <export dir built with EXPO_PUBLIC_MATCH_PERF_EXPORT=1> [runs=3]
// /match-lab -> Start -> 30 swipes across the board (tile drags, as a student plays), frame intervals from rAF.
// Reports fps (median of 1000/interval), frames over 34 ms (a dropped frame or more) and the worst frame, per run.
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path'; import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2]; const RUNS = Number(process.argv[3] ?? 3); const PROF = process.argv[4] === '1'; const PLAY = process.env.PLAY; /* PLAY=<chapter id>: the real game screen (/match/play), the portal switch forced on in this browser only */ const PORT = 8216; const cache = new Map();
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
for (let r = 0; r < RUNS; r++) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } }); const page = await ctx.newPage(); const cdp = await ctx.newCDPSession(page);
  await page.goto(`http://localhost:${PORT}/manifest.json`);
  await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('pytest-p102-mfps' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  if (PLAY) {
    await page.route('**/api/match/v1/catalog*', async (route) => { const r = await route.fetch(); const j = await r.json(); j.features.portal.JEE = true; await route.fulfill({ response: r, json: j }); });
    await page.goto(`http://localhost:${PORT}/match/play?chapter_ids=${PLAY}&level=60`, { waitUntil: 'commit' });
    await page.getByTestId('match-board').waitFor({ timeout: 90000 }); await page.waitForTimeout(4000);
  } else {
    await page.goto(`http://localhost:${PORT}/match-lab`, { waitUntil: 'commit' });
    await page.getByTestId('match-start-button').waitFor({ timeout: 90000 }); await page.waitForTimeout(2500);
    await page.getByTestId('match-start-button').click(); await page.getByTestId('match-board').waitFor({ timeout: 30000 }); await page.waitForTimeout(2500);
  }
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  const b = await page.getByTestId('match-board').boundingBox();
  await page.evaluate(() => { window.__f = []; let last = performance.now(); const tick = (t) => { window.__f.push(t - last); last = t; if (window.__f.length < 100000) requestAnimationFrame(tick); }; requestAnimationFrame(tick); });
  if (PROF) { await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 250 }); await cdp.send('Profiler.start'); }
  for (let i = 0; i < (process.env.IDLE ? 0 : 30); i++) {
    const x = b.x + b.width * (0.2 + 0.6 * ((i * 37) % 10) / 10), y = b.y + b.height * (0.2 + 0.6 * ((i * 53) % 10) / 10);
    const dx = (i % 2 ? 1 : -1) * b.width * 0.25, dy = (i % 3 ? 1 : -1) * b.height * 0.2;
    await page.mouse.move(x, y); await page.mouse.down();
    for (let s = 1; s <= 8; s++) await page.mouse.move(x + dx * s / 8, y + dy * s / 8);
    await page.mouse.up(); await page.waitForTimeout(450);
  }
  if (PROF) {
    const { profile } = await cdp.send('Profiler.stop'); fs.writeFileSync('/tmp/p102/mfps_profile.json', JSON.stringify(profile));
    const by = new Map(profile.nodes.map((n) => [n.id, n])); const par = new Map(); for (const n of profile.nodes) for (const c of n.children || []) par.set(c, n.id);
    const inc = new Map(); profile.samples.forEach((id, k) => { const d = (profile.timeDeltas[k] || 0) / 1000; const f0 = by.get(id).callFrame.functionName; if (f0 === '(idle)' || f0 === '(program)') return; const seen = new Set(); let x = id;
      while (x) { const f = by.get(x).callFrame; if (/__common|\]-|play|lab/.test(f.url) && f.functionName) { const key = f.functionName + ':' + f.lineNumber; if (!seen.has(key)) { seen.add(key); inc.set(key, (inc.get(key) || 0) + d); } } x = par.get(x); } });
    for (const [k, v] of [...inc].sort((a, b) => b[1] - a[1]).slice(0, 30)) console.log(String(Math.round(v)).padStart(6), k);
  }
  const chunks = [];
  if (process.env.TRACE) { cdp.on('Tracing.dataCollected', (d) => chunks.push(...d.value)); await cdp.send('Tracing.start', { categories: 'devtools.timeline', transferMode: 'ReportEvents' }); }
  if (process.env.IDLE) await page.waitForTimeout(15000);
  if (process.env.TRACE) {
    const done = new Promise((r) => cdp.once('Tracing.tracingComplete', r)); await cdp.send('Tracing.end'); await done;
    const tasks = chunks.filter((e) => e.name === 'RunTask' && e.dur > 30000);
    for (const t of tasks.slice(0, 14)) { const inner = chunks.filter((e) => e.tid === t.tid && e.ts >= t.ts && e.ts < t.ts + t.dur && e.dur > 3000 && e.name !== 'RunTask').map((e) => `${e.name}:${(e.args?.data?.functionName || e.args?.data?.type || e.args?.data?.url || '').toString().split('/').pop().slice(0, 30)}:${Math.round(e.dur / 1000)}`); console.log('TASK', Math.round(t.dur / 1000), inner.slice(0, 6).join(' | ')); }
  }
  const f = (await page.evaluate(() => window.__f)).slice(2);
  const sorted = [...f].sort((a, b) => a - b);
  out.push({ frames: f.length, fps: Math.round(1000 / sorted[Math.floor(sorted.length / 2)] * 10) / 10, over34: f.filter((x) => x > 34).length, worst: Math.round(sorted.at(-1)), avg_ms: Math.round(f.reduce((a, b) => a + b, 0) / f.length * 10) / 10 });
  console.log(JSON.stringify(out.at(-1)));
  await ctx.close();
}
console.log('MATCHFPS', JSON.stringify(out)); fs.writeFileSync('/app/memory/product/phase102/match_fps.json', JSON.stringify(out, null, 1));
await browser.close(); srv.close();
