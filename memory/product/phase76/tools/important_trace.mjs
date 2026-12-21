// Phase 76 proof: the Important deck with starred face cards (NEET Biology), live face (after) vs old image (before,
// spec stripped), swipe right = next / left = previous with the counter, the star state, and face-image requests.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const CH = 'neet-bio-12-sexual-reproduction-in-flowering-plants';
const cards = (await (await fetch(`http://127.0.0.1:8001/api/witcards/chapter/${CH}`)).json()).cards;
const faces = cards.filter((c) => c.figure?.family === 'cardface').slice(0, 3).map((c) => c.id);
const other = cards.filter((c) => c.figure && c.figure.family !== 'cardface').slice(0, 1).map((c) => c.id);
const fav = [faces[0], other[0], faces[1], faces[2]];
const out = '/tmp/p76/shots';
const b = await chromium.launch();
const res = {};
for (const [look, mode] of [['dark', 'after'], ['light', 'after'], ['dark', 'before']]) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript(([l, fav]) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('witcards.marks', JSON.stringify(JSON.stringify({ fav_cards: fav, fav_chapters: [], seen: [] }))); }, [look, fav]);
  const p = await ctx.newPage();
  const faceKeys = new Set(); const kit = [];
  await p.route('**/api/witcards/chapter/**', async (r) => {
    const resp = await r.fetch(); const j = await resp.json();
    for (const c of j.cards ?? []) if (c.figure?.family === 'cardface') { faceKeys.add(c.figure.key.split('/').pop()); if (mode === 'before') delete c.figure.spec; }
    await r.fulfill({ response: resp, json: j });
  });
  p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kit.push(r.url().split('/').pop()); });
  await p.goto(`${B}/cards/important?subject=biology`);
  await p.getByTestId('witcard-face').waitFor({ timeout: 60000 });
  await p.waitForTimeout(1500);
  const sub = async () => (await p.getByTestId('cards-page').textContent()).match(/(\d+) \/ (\d+)/)?.[0];
  const state = async () => ({ counter: await sub(), face: await p.getByTestId('keyfact-face').count(), title: await p.getByTestId('witcard-title').textContent() });
  const steps = [await state()];
  await p.screenshot({ path: `${out}/important_${look}_${mode}.png` });
  const swipe = async (dx) => { await p.mouse.move(195, 650); await p.mouse.down(); for (let i = 1; i <= 10; i++) await p.mouse.move(195 + (dx * i) / 10, 650 + i); await p.mouse.up(); await p.waitForTimeout(900); };
  await swipe(240); steps.push({ after: 'swipe right', ...(await state()) });
  await swipe(240); steps.push({ after: 'swipe right', ...(await state()) });
  await swipe(-240); steps.push({ after: 'swipe left', ...(await state()) });
  res[`${look}-${mode}`] = { fav, steps, faceImageRequests: kit.filter((k) => faceKeys.has(k)).length };
  await ctx.close();
}
await b.close();
fs.writeFileSync('/tmp/p76/important_trace.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
