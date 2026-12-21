// v3 contrast: on the real rendered board, measure text vs the glass behind it for every anchor (white text) and fact
// (dark ink) tile. Node collects each tile's line boxes + text colour and a DPR-2 screenshot; contrast.py does the maths.
// Usage: node contrast.mjs  (writes /root/p94b/contrast_<look>_<W>.png/.json, then run contrast.py)
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.BASE || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const LOM = 'jee-phy-11-laws-of-motion', CB = 'jee-chem-11-chemical-bonding-and-molecular-structure';
const b = await chromium.launch();
for (const look of ['dark', 'light']) for (const [ch, lv] of [[LOM, 15], [LOM, 45], [CB, 15], [CB, 60]]) for (const rep of [0, 1]) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 900 }, deviceScaleFactor: 2, colorScheme: look });
  await ctx.addInitScript((l) => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('match.coach.v1', 'true'); }, look);
  const p = await ctx.newPage();
  await p.goto(`${B}/match/play?chapter_ids=${ch}&level=${lv}`);
  await p.getByTestId('match-board').waitFor({ timeout: 60000 });
  await p.waitForTimeout(800);
  await p.evaluate((n) => globalThis.__matchAuto?.(n), 25 + 20 * rep); await p.waitForTimeout(900);
  const tiles = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="match-tile-"]')].filter((e) => /^match-tile-\d-\d$/.test(e.dataset.testid)).map((t) => {
    const kind = (t.getAttribute('aria-label') ?? '').startsWith('Anchor') ? 'anchor' : (t.getAttribute('aria-label') ?? '').startsWith('Frozen') ? 'frozen' : (t.getAttribute('aria-label') ?? '').startsWith('Fact') ? 'fact' : 'ice';
    const lines = [...t.querySelectorAll('div[dir="auto"]')].filter((l) => !/^(\d+\/\d+|frost \d+|)$/.test(l.textContent) && !l.parentElement.closest('[dir="auto"]'));
    const hueEl = t.querySelector('[data-testid*="-hue-"]');
    return { id: t.dataset.testid, kind, hue: hueEl ? hueEl.dataset.testid.split('-hue-')[1] : null, color: lines[0] ? getComputedStyle(lines[0]).color : null, boxes: lines.map((l) => { const r = l.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }) };
  }).filter((t) => t.boxes.length));
  const tag = `${look}_${ch === LOM ? 'lom' : 'cb'}${lv}_${rep}`;
  await p.screenshot({ path: `/root/p94b/contrast_${tag}.png` });
  fs.writeFileSync(`/root/p94b/contrast_${tag}.json`, JSON.stringify(tiles));
  console.log(tag, tiles.length);
  await ctx.close();
}
await b.close();
