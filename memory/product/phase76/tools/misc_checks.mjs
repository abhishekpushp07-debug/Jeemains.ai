// Phase 76 proof: Power sheet credit on a face card; a Stories ring slide with a face (MOCKED ring payload: the live
// /api/stories/ring/{id} sends no `figure`, so the test adds the card's own figure to each slide) + Open card;
// Reduce Motion (no sheen) vs normal (one sheen); the accessibility label of a face.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const CH = 'neet-bio-12-sexual-reproduction-in-flowering-plants';
const api = async (p) => (await fetch(`http://127.0.0.1:8001/api${p}`)).json();
const cards = (await api(`/witcards/chapter/${CH}`)).cards;
const byId = Object.fromEntries(cards.map((c) => [c.id, c]));
const faceIds = cards.filter((c) => c.figure?.family === 'cardface').map((c) => c.id);
const out = '/tmp/p76/shots';
const b = await chromium.launch();
const res = {};
const ctxFor = (look, extra = {}) => b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: look, ...extra });
const init = (ctx, look, fav = []) => ctx.addInitScript(([l, fav]) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('witcards.marks', JSON.stringify(JSON.stringify({ fav_cards: fav, fav_chapters: [], seen: [] }))); }, [look, fav]);

// 1. Power sheet credit
{ const ctx = await ctxFor('dark'); await init(ctx, 'dark', [faceIds[0]]); const p = await ctx.newPage();
  await p.goto(`${B}/cards/important?subject=biology`); await p.getByTestId('keyfact-face').waitFor({ timeout: 60000 }); await p.waitForTimeout(800);
  res.a11yLabel = await p.getByTestId('keyfact-face').getAttribute('aria-label');
  res.a11yText = await p.getByTestId('keyfact-face').evaluate((e) => [...e.querySelectorAll('[data-testid^="keyfact-"]')].map((x) => x.dataset.testid + ': ' + x.textContent).join(' | '));
  await p.getByTestId('witcard-power').click(); await p.getByTestId('power-figure-credits').waitFor({ timeout: 15000 }); await p.waitForTimeout(600);
  res.powerCredit = await p.getByTestId('power-figure-credits').textContent();
  await p.screenshot({ path: `${out}/power_sheet_face_credit.png` }); await ctx.close(); }

// 2. Stories ring slide with a face (mocked figure on the slides) and Open card
{ const ctx = await ctxFor('dark'); await init(ctx, 'dark'); const p = await ctx.newPage();
  await p.route('**/api/stories/ring/neet-botany-12', async (r) => { const resp = await r.fetch(); const j = await resp.json();
    for (const s of j.slides) { const c = byId[s.card_id]; if (c?.figure) s.figure = c.figure; }
    j.slides.sort((a, x) => (faceIds.includes(x.card_id) ? 1 : 0) - (faceIds.includes(a.card_id) ? 1 : 0)); // a face slide first
    j.version = 9999; await r.fulfill({ response: resp, json: j }); });
  await p.goto(`${B}/stories/neet-botany-12`); await p.waitForTimeout(6000);
  res.ringFace = await p.locator('[data-testid="keyfact-face"]').count();
  await p.screenshot({ path: `${out}/ring_slide_face_MOCKED.png` });
  const open = p.getByTestId('story-open-card');
  if (await open.count()) { await open.click(); await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 }); await p.waitForTimeout(1500);
    res.openCardFace = await p.locator('[data-testid="keyfact-face"]').count(); await p.screenshot({ path: `${out}/ring_open_card_face.png` }); }
  await ctx.close(); }

// 3. Reduce Motion: no sheen; normal: one sheen right after the face shows
for (const rm of ['no-preference', 'reduce']) { const ctx = await ctxFor('dark', { reducedMotion: rm }); await init(ctx, 'dark'); const p = await ctx.newPage();
  await p.goto(`${B}/chapter-stories/${CH}`); await p.getByTestId('chapter-story-tap').first().waitFor({ timeout: 60000 }); await p.waitForTimeout(2000);
  await p.mouse.click(330, 520);
  const seen = await p.evaluate(() => new Promise((ok) => { let n = 0; const t0 = performance.now(); const f = () => { if (document.querySelector('[data-testid="keyfact-sheen"]')) n++; if (performance.now() - t0 < 900) requestAnimationFrame(f); else ok(n); }; f(); }));
  res[`sheenFrames_${rm}`] = seen; await ctx.close(); }
await b.close();
fs.writeFileSync('/tmp/p76/misc_checks.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
