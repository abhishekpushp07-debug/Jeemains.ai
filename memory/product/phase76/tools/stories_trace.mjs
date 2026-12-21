// Phase 76 proof: Chapter Stories in SRFP (NEET Biology) with live faces (after) vs the old images (before = the same
// payload with figure.spec stripped, which is exactly the pre-76 path), dark + light; a 30-tap trace with the place
// counter, faces shown, kit/*.webp requests and long animation frames.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const CH = 'neet-bio-12-sexual-reproduction-in-flowering-plants';
const out = '/tmp/p76/shots'; fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const report = {};
async function run(look, mode, taps) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: look, hasTouch: false });
  await ctx.addInitScript((l) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.removeItem('witcards.marks'); });
  const p = await ctx.newPage();
  const faceKeys = new Set();
  await p.route('**/api/witcards/chapter/**', async (r) => {
    const res = await r.fetch(); const j = await res.json();
    for (const c of j.cards ?? []) if (c.figure?.family === 'cardface') { faceKeys.add(c.figure.key.split('/').pop()); if (mode === 'before') delete c.figure.spec; }
    await r.fulfill({ response: res, json: j });
  });
  const kitAll = []; p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kitAll.push(r.url().split('/').pop()); });
  const kit = { get length() { return kitAll.filter((k) => faceKeys.has(k)).length; } };
  await p.goto(`${B}/chapter-stories/${CH}`);
  await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 });
  await p.waitForTimeout(2500);
  await p.evaluate(() => { window.__long = []; let last = performance.now(); const f = (t) => { if (t - last > 50) window.__long.push(Math.round(t - last)); last = t; requestAnimationFrame(f); }; requestAnimationFrame(f); });
  const trace = []; let shot = 0;
  const kitAtStart = kit.length;
  for (let i = 0; i < taps; i++) {
    const place = await p.getByTestId('chapter-story-place').first().textContent().catch(() => '?');
    const onScreen = (sel) => p.evaluate((sel) => [...document.querySelectorAll(sel)].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.left >= -1 && r.right <= innerWidth + 1; }).length, sel);
    const face = await onScreen('[data-testid="keyfact-face"]');
    const img = await onScreen('[data-testid="witcard-figure"] img');
    trace.push({ i, place, face, img });
    if (face && shot < 2 && mode === 'after') { await p.waitForTimeout(700); await p.screenshot({ path: `${out}/stories_srfp_${look}_${shot}.png` }); shot++; }
    if (!face && img && mode === 'before' && shot < 1) { await p.waitForTimeout(700); await p.screenshot({ path: `${out}/stories_srfp_${look}_before.png` }); shot++; }
    await p.mouse.click(330, 520);
    await p.waitForTimeout(300);
  }
  const longFrames = await p.evaluate(() => window.__long);
  const r = { look, mode, slides: trace.length, faces: trace.filter((t) => t.face).length, places: trace.map((t) => t.place).join(' | '), advanced: new Set(trace.map((t) => t.place)).size, kitRequests: kit.length, kitDuringTaps: kit.length - kitAtStart, otherKitFigures: kitAll.length - kit.length, longFrames };
  await ctx.close();
  return r;
}
for (const look of ['dark', 'light']) for (const mode of ['after', 'before']) report[`${look}-${mode}`] = await run(look, mode, look === 'dark' ? 30 : 12);
await b.close();
fs.writeFileSync('/tmp/p76/stories_trace.json', JSON.stringify(report, null, 1));
for (const [k, v] of Object.entries(report)) console.log(k, 'slides', v.slides, 'faces', v.faces, 'distinct places', v.advanced, 'face-kit', v.kitRequests, 'other-kit', v.otherKitFigures, 'longFrames', JSON.stringify(v.longFrames));
