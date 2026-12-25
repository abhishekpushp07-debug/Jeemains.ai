// Phase 105 pocket 1: the touch-and-screen audit harness.
//   node /app/memory/product/phase105/p105_audit.mjs <export dir> <label> [cpu=6] [net=fast4g|slow4g|none]
// The production web export is served on http://localhost:8215 with /api proxied to the local backend (same origin,
// like the ingress; no 429s). Mobile 412×915, fresh profile per pass. Records:
//   start.cold / start.warm  app open → Home usable (fresh profile; then a reload with the persisted cache)
//   taps                      every pressable on Home (tiles, rings, tab bar, profile) and on each visited screen's
//                             first screenful: INP (Event Timing, press → next paint), longest long task in the
//                             interaction, and screen usable (cold = first open, warm = second open)
//   scroll                    8 flings on every main scrollable at 4× CPU: fps, frames > 50 ms, blank cells > 100 ms
// "Usable" = the visible testIDs in the viewport stop changing for 400 ms with no skeleton / spinner on screen.
// Output: /tmp/p105/<label>.json (raw) and a ranked worst-offender list (value / Must target).
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
import zlib from 'zlib';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, LABEL, CPU = '6', NET = 'fast4g', OUT = '', ONLY = ''] = process.argv.slice(2);
const PORT = 8215;
const cache = new Map();
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { // same-origin proxy to the backend
    const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: { ...req.headers, host: 'localhost:8001' } }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    p.on('error', () => { res.writeHead(502); res.end(); });
    req.pipe(p); return;
  }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const gz = /\.(js|html|json|css)$/.test(f);
  if (!cache.has(f)) { const b = fs.readFileSync(f); cache.set(f, gz ? zlib.gzipSync(b) : b); }
  const ext = path.extname(f);
  const hashed = /[0-9a-f]{16,}/.test(path.basename(f));
  res.writeHead(200, { 'content-type': { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.ttf': 'font/ttf' }[ext] || 'application/octet-stream', ...(gz ? { 'content-encoding': 'gzip' } : {}), 'cache-control': hashed ? 'public, max-age=31536000, immutable' : 'no-cache' });
  res.end(cache.get(f));
}).listen(PORT);
const BASE = `http://localhost:${PORT}`;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const NETS = { fast4g: { latency: 150, down: 9e6 / 8, up: 1.5e6 / 8 }, slow4g: { latency: 400, down: 1.6e6 / 8, up: 0.75e6 / 8 } };
const errors = [];
const SKIP = /delete|logout|sign-?out|reset|change-pin|forgot|recovery|new-code|share|whatsapp|copy|report|leave|quit|exit|block|submit|answer|play-again|tile-\d|option|choice|swipe|retry|duel-send|invite/i;

async function context(exam = 'JEE', cpu = Number(CPU), persist = null) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, isMobile: true, hasTouch: false, deviceScaleFactor: 1, storageState: persist ?? undefined });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => errors.push({ url: page.url(), error: String(e).slice(0, 300) }));
  if (!persist) {
    await page.goto(`${BASE}/manifest.json`);
    await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p105audit-' + Date.now() + Math.random().toString(36).slice(2, 6))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify('light')); }, exam);
  }
  const cdp = await ctx.newCDPSession(page);
  if (NETS[NET]) { await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: NETS[NET].latency, downloadThroughput: NETS[NET].down, uploadThroughput: NETS[NET].up }); }
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: cpu });
  await ctx.addInitScript(() => {
    window.__lt = []; window.__ev = [];
    try { new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push([e.startTime, e.duration]); }).observe({ type: 'longtask', buffered: true }); } catch {}
    try { new PerformanceObserver((l) => { for (const e of l.getEntries()) if (e.interactionId || /pointer|click|key/.test(e.name)) window.__ev.push([e.startTime, e.duration, e.name]); }).observe({ type: 'event', durationThreshold: 16, buffered: true }); } catch {}
    // usable: visible testIDs in the viewport stable for 400 ms, no skeleton/spinner showing
    window.__usable = (t0, max = 20000) => new Promise((res) => {
      let sig = '', since = performance.now(), last = performance.now();
      const tick = () => {
        const now = performance.now();
        const els = [...document.querySelectorAll('[data-testid]')].filter((e) => { const r = e.getBoundingClientRect(); return r.bottom > 0 && r.top < innerHeight && r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; });
        const busy = els.some((e) => /loading|skeleton|spinner/i.test(e.dataset.testid)) || document.querySelector('[role="progressbar"]');
        const s = els.length + ':' + els.slice(0, 60).map((e) => e.dataset.testid).join(',');
        if (s !== sig || busy) { sig = s; since = now; if (!busy) last = now; }
        if (!busy && now - since >= 400 && els.length) return res(Math.round(since - t0));
        if (now - t0 > max) return res(null);
        setTimeout(tick, 50);
      };
      tick();
    });
  });
  return { ctx, page };
}
const usable = (page, t0) => page.evaluate((t0) => window.__usable(t0), t0);
const now = (page) => page.evaluate(() => performance.now());
const longest = (page, a, b) => page.evaluate(([a, b]) => Math.round(Math.max(0, ...window.__lt.filter(([s, d]) => s + d >= a && s <= b).map(([, d]) => d))), [a, b]);
const inp = (page, a) => page.evaluate((a) => { const ev = window.__ev.filter(([s]) => s >= a - 5 && s <= a + 3000); return ev.length ? Math.round(Math.max(...ev.map(([, d]) => d))) : 16; }, a);

async function visiblePressables(page, max = 60) {
  return page.evaluate((max) => {
    const out = [];
    for (const e of document.querySelectorAll('[data-testid][role="button"], [data-testid][role="tab"], [data-testid][role="link"], [data-testid][role="checkbox"]')) {
      const r = e.getBoundingClientRect(); if (r.width < 8 || r.height < 8) continue;
      let hidden = false; for (let p = e; p; p = p.parentElement) { const cs = getComputedStyle(p); if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') { hidden = true; break; } }
      if (hidden) continue;
      out.push(e.dataset.testid); if (out.length >= max) break;
    }
    return [...new Set(out)];
  }, max);
}

async function tapAndMeasure(page, id) {
  const loc = page.getByTestId(id).first();
  await loc.scrollIntoViewIfNeeded({ timeout: 3000 }).catch(() => null);
  await page.waitForTimeout(300);
  const before = page.url();
  const t0 = await now(page);
  await loc.click({ timeout: 5000, noWaitAfter: true }).catch((e) => { throw new Error('click ' + id + ': ' + String(e).slice(0, 80)); });
  const u = await usable(page, t0);
  const t1 = await now(page);
  return { id, from: before.replace(BASE, ''), to: page.url().replace(BASE, ''), inp: await inp(page, t0), long: await longest(page, t0, t1), usable: u };
}
async function home(page) { if (!/\/home$/.test(page.url())) { await page.goto(`${BASE}/home`); } await page.getByTestId('home-explore-grid').waitFor({ timeout: 60000 }); await usable(page, await now(page)); }
async function back(page, r) {
  if (r.to === r.from) { // an in-place action (sheet, toggle): close it
    await page.keyboard.press('Escape').catch(() => null); await page.waitForTimeout(300); return;
  }
  await page.goBack().catch(() => null); await page.waitForTimeout(600);
}

const R = { label: LABEL, cpu: Number(CPU), net: NET, at: new Date().toISOString(), start: {}, taps: [], screens: {}, scroll: [], errors };

// ---- start cold / warm, JEE and NEET
for (const exam of ['JEE', 'NEET']) {
  const { ctx, page } = await context(exam);
  await page.goto(`${BASE}/home`, { waitUntil: 'commit' });
  const cold = await page.evaluate(() => window.__usable(0, 30000));
  await page.waitForTimeout(4000);
  const state = await ctx.storageState();
  // warm (the owner's case): close the app's tab and open it again in the same browser (HTTP + code cache + storage)
  await page.close();
  const p2 = await ctx.newPage();
  const cdp2 = await ctx.newCDPSession(p2);
  if (NETS[NET]) { await cdp2.send('Network.enable'); await cdp2.send('Network.emulateNetworkConditions', { offline: false, latency: NETS[NET].latency, downloadThroughput: NETS[NET].down, uploadThroughput: NETS[NET].up }); }
  await cdp2.send('Emulation.setCPUThrottlingRate', { rate: Number(CPU) });
  await p2.goto(`${BASE}/home`, { waitUntil: 'commit' });
  const warmSame = await p2.evaluate(() => window.__usable(0, 30000));
  await ctx.close();
  const w = await context(exam, Number(CPU), state);
  await w.page.goto(`${BASE}/home`, { waitUntil: 'commit' });
  const warm = await w.page.evaluate(() => window.__usable(0, 30000));
  await w.ctx.close();
  R.start[exam] = { cold, warm: warmSame, warm_fresh_profile: warm };
  console.log('start', exam, cold, warmSame, warm);
}

if (ONLY === 'start') { console.log('START', JSON.stringify(R.start)); await browser.close(); srv.close(); process.exit(0); }
// ---- Home taps: each target cold (first open) then warm (second open); then each reached screen's own pressables
{
  const { ctx, page } = await context('JEE');
  await home(page);
  await page.waitForTimeout(3000);
  const targets = (await visiblePressables(page, 80)).filter((t) => !SKIP.test(t));
  await page.evaluate(() => window.scrollTo(0, 0));
  console.log('home targets', targets.length);
  const reached = new Map();
  for (const pass of ['cold', 'warm']) {
    for (const id of targets) {
      try {
        await home(page);
        const r = await tapAndMeasure(page, id);
        R.taps.push({ ...r, pass, screen: 'home' });
        if (pass === 'cold' && r.to !== r.from && !reached.has(r.to.split('?')[0])) reached.set(r.to.split('?')[0], r.to);
        await back(page, r);
      } catch (e) { R.taps.push({ id, pass, screen: 'home', error: String(e).slice(0, 160) }); await page.goto(`${BASE}/home`).catch(() => null); }
    }
  }
  // the first screenful of pressables on every screen reached from Home (cold once, in the same session)
  for (const [route, url] of reached) {
    try {
      await page.goto(`${BASE}${url}`); await usable(page, await now(page)); await page.waitForTimeout(1500);
      const ids = (await visiblePressables(page, 14)).filter((t) => !SKIP.test(t) && !/^tab-|back$/.test(t)).slice(0, 8);
      for (const id of ids) {
        try {
          if (page.url().replace(BASE, '') !== url) { await page.goto(`${BASE}${url}`); await usable(page, await now(page)); }
          const r = await tapAndMeasure(page, id);
          R.taps.push({ ...r, pass: 'cold', screen: route });
          await back(page, r);
        } catch (e) { R.taps.push({ id, pass: 'cold', screen: route, error: String(e).slice(0, 160) }); }
      }
    } catch (e) { R.screens[route] = { error: String(e).slice(0, 160) }; }
  }
  await ctx.close();
}

// ---- scroll at 4× CPU: 8 flings on each main scrollable; blank cells for virtualised lists
const SCROLLERS = [['/home', null], ['/colleges', 'colleges-row-'], ['/subject/physics', 'chapter-row-'], ['/match', 'match-chapter-'], ['/quiz', null], ['/rank', null], ['/battles', null], ['/mission', null], ['/formula', null], ['/me', null]];
for (const [route, rowPrefix] of SCROLLERS) {
  const { ctx, page } = await context('JEE', 4);
  try {
    await page.goto(`${BASE}${route}`); await usable(page, await now(page)); await page.waitForTimeout(2500);
    await page.mouse.move(206, 600);
    await page.evaluate((prefix) => {
      window.__f = []; window.__blank = []; window.__open = null;
      const tick = (t) => {
        window.__f.push(t);
        if (prefix) {
          const rows = [...document.querySelectorAll(`[data-testid^="${prefix}"]`)].filter((e) => !/-(cover|badge|image|photo|check|lock)$/.test(e.dataset.testid)).map((e) => e.getBoundingClientRect()).filter((r) => r.height > 40);
          // a blank = more than 120 px of the list's part of the viewport with no rendered row while rows exist below/above
          let blank = false;
          if (rows.length) {
            rows.sort((a, b) => a.top - b.top);
            const lo = Math.max(rows[0].top, 160), hi = innerHeight - 60;
            let y = lo; for (const r of rows) { if (r.bottom < lo) continue; if (r.top > hi) break; if (r.top - y > 120) blank = true; y = Math.max(y, r.bottom); }
            let sc = document.querySelector(`[data-testid^="${prefix}"]`); while (sc && !(sc.scrollHeight > sc.clientHeight + 4 && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
            const more = sc ? sc.scrollTop + sc.clientHeight < sc.scrollHeight - 200 : false;
            if (more && rows[rows.length - 1].bottom < hi - 160) blank = true;
          }
          if (blank && !window.__open) window.__open = t; if (!blank && window.__open) { window.__blank.push(t - window.__open); window.__open = null; }
        }
        window.__raf = requestAnimationFrame(tick);
      };
      window.__more = true; window.__expect = 1e9; window.__raf = requestAnimationFrame(tick);
    }, rowPrefix);
    for (let k = 0; k < 8; k++) { for (let i = 0; i < 6; i++) { await page.mouse.wheel(0, k % 4 === 3 ? -900 : 900); await page.waitForTimeout(16); } await page.waitForTimeout(350); }
    await page.evaluate(() => { window.__more = false; });
    await page.waitForTimeout(300);
    const s = await page.evaluate(() => { cancelAnimationFrame(window.__raf); const f = window.__f; const d = f.slice(1).map((t, i) => t - f[i]); if (window.__open) window.__blank.push(f[f.length - 1] - window.__open); return { fps: +(1000 * d.length / (f[f.length - 1] - f[0])).toFixed(1), long50: d.filter((x) => x > 50).length, worst: Math.round(Math.max(...d)), blanks100: window.__blank.filter((b) => b > 100).length, blankWorst: Math.round(Math.max(0, ...window.__blank)) }; });
    R.scroll.push({ route, ...s });
    console.log('scroll', route, JSON.stringify(s));
  } catch (e) { R.scroll.push({ route, error: String(e).slice(0, 160) }); }
  await ctx.close();
}

// ---- rank the offenders against the Must targets
const off = [];
const ok = R.taps.filter((t) => !t.error);
for (const t of ok) {
  off.push({ kind: 'tap.inp', where: `${t.screen} → ${t.id}`, value: t.inp, must: 200, plan: 100 });
  if (t.long) off.push({ kind: 'tap.longtask', where: `${t.screen} → ${t.id}`, value: t.long, must: 200, plan: 100 });
  if (t.to !== t.from && t.usable != null) off.push({ kind: `screen.${t.pass}`, where: `${t.screen} → ${t.id} (${t.to})`, value: t.usable, must: t.pass === 'cold' ? 2000 : 1000, plan: t.pass === 'cold' ? 1200 : 500 });
}
for (const [e, s] of Object.entries(R.start)) { off.push({ kind: 'start.cold', where: e, value: s.cold, must: 4000, plan: 3000 }); off.push({ kind: 'start.warm', where: e, value: s.warm, must: 2000, plan: 1200 }); }
for (const s of R.scroll.filter((x) => !x.error)) { off.push({ kind: 'scroll.fps', where: s.route, value: s.fps, must: 55, plan: 60, higherIsBetter: true }); if (s.blanks100) off.push({ kind: 'scroll.blanks', where: s.route, value: s.blanks100, must: 0, plan: 0 }); }
for (const o of off) o.score = o.higherIsBetter ? +(o.must / Math.max(o.value, 1)).toFixed(2) : o.must ? +(o.value / o.must).toFixed(2) : o.value ? 99 : 0;
off.sort((a, b) => b.score - a.score);
const p95 = (a) => { const s = a.filter((x) => x != null).sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * 0.95))] : null; };
R.summary = {
  taps: ok.length, tap_errors: R.taps.length - ok.length,
  inp_p95: p95(ok.map((t) => t.inp)), inp_max: Math.max(...ok.map((t) => t.inp)),
  longtask_max: Math.max(0, ...ok.map((t) => t.long)),
  screen_cold_p95: p95(ok.filter((t) => t.pass === 'cold' && t.to !== t.from).map((t) => t.usable)),
  screen_warm_p95: p95(ok.filter((t) => t.pass === 'warm' && t.to !== t.from).map((t) => t.usable)),
  start: R.start, scroll_min_fps: Math.min(...R.scroll.filter((s) => !s.error).map((s) => s.fps)), blanks: R.scroll.reduce((n, s) => n + (s.blanks100 || 0), 0),
  page_errors: errors.length,
};
R.offenders = off.filter((o) => o.score >= 0.5).slice(0, 40);
fs.mkdirSync('/tmp/p105', { recursive: true });
fs.writeFileSync(`/tmp/p105/${LABEL}.json`, JSON.stringify(R, null, 1));
if (OUT) fs.writeFileSync(OUT, JSON.stringify({ label: LABEL, summary: R.summary, offenders: R.offenders, scroll: R.scroll, errors: errors.slice(0, 20) }, null, 1));
console.log('SUMMARY', JSON.stringify(R.summary));
console.log('TOP', JSON.stringify(R.offenders.slice(0, 12).map((o) => [o.kind, o.where, o.value, o.score])));
await browser.close(); srv.close();
