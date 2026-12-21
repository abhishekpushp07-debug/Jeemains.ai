// Phase 76 Q-7603: dropped frames while tapping through 30 Chapter Stories slides (SRFP, >= 50 % faces), web
// production build (expo export, served locally) at 390x844, 3 runs after vs 3 runs before (same build, the payload's
// figure.spec stripped = the pre-76 image path). A frame counts as dropped for every 16.7 ms beyond the first.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.B || 'http://127.0.0.1:8092';
const CH = 'neet-bio-12-sexual-reproduction-in-flowering-plants';
const b = await chromium.launch();
const runs = [];
for (let run = 0; run < 3; run++) for (const mode of ['before', 'after']) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: 'dark' });
  await ctx.addInitScript(() => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify('dark')); });
  const p = await ctx.newPage();
  const faceKeys = new Set(); const kit = [];
  await p.route('**/api/witcards/chapter/**', async (r) => { const resp = await r.fetch(); const j = await resp.json();
    for (const c of j.cards ?? []) if (c.figure?.family === 'cardface') { faceKeys.add(c.figure.key.split('/').pop()); if (mode === 'before') delete c.figure.spec; }
    await r.fulfill({ response: resp, json: j }); });
  p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kit.push(r.url().split('/').pop()); });
  await p.goto(`${B}/chapter-stories/${CH}`);
  await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 });
  await p.waitForTimeout(2500);
  await p.evaluate(() => { window.__dt = []; let last = performance.now(); const f = (t) => { window.__dt.push(t - last); last = t; if (!window.__stop) requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const places = []; let faces = 0;
  const t0 = Date.now();
  for (let i = 0; i < 30; i++) {
    places.push(await p.getByTestId('chapter-story-place').first().textContent());
    faces += await p.evaluate(() => [...document.querySelectorAll('[data-testid="keyfact-face"], [data-testid="keyfact-strip"]')].some((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.left >= -1 && r.right <= innerWidth + 1; }) ? 1 : 0);
    await p.mouse.click(330, 520);
    await p.waitForTimeout(250);
  }
  const dts = await p.evaluate(() => { window.__stop = true; return window.__dt; });
  const dropped = dts.reduce((s, d) => s + Math.max(0, Math.round(d / 16.7) - 1), 0);
  const longest = Math.round(Math.max(...dts));
  const sortedPlaces = new Set(places).size;
  runs.push({ run, mode, frames: dts.length, dropped, longest, over50: dts.filter((d) => d > 50).length, facesShown: faces, distinctPlaces: sortedPlaces, faceImageRequests: kit.filter((k) => faceKeys.has(k)).length, ms: Date.now() - t0 });
  await ctx.close();
}
await b.close();
fs.writeFileSync(process.env.OUTJ || '/app/memory/product/phase76/perf_trace.json', JSON.stringify(runs, null, 1));
for (const r of runs) console.log(JSON.stringify(r));
