// Phase 76 contrast (Q-7605): for every text on the 24 gallery faces (dark + light), its colour against the panel's
// rendered pixels behind it (text hidden, page captured), worst pixel in the text's box. Writes rects + colours + PNGs
// for contrast.py.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const ids = fs.readFileSync(process.env.IDS || '/tmp/p76/gallery_ids.txt', 'utf8').trim();
const EXTRA = process.env.EXTRA || ''; // '&strip=1': the slim strips
const b = await chromium.launch();
const all = {};
for (const look of ['dark', 'light']) {
  const ctx = await b.newContext({ viewport: { width: 1238, height: 1300 }, deviceScaleFactor: 1, colorScheme: look });
  await ctx.addInitScript((l) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); }, look);
  const p = await ctx.newPage();
  await p.goto(`${B}/face-lab?w=276&cards=${encodeURIComponent(ids)}${EXTRA}`);
  await p.getByTestId('face-lab-ready').waitFor({ state: 'attached', timeout: 60000 });
  await p.waitForTimeout(1500);
  all[look] = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="keyfact-face-"]')].flatMap((face) =>
    [...face.querySelectorAll('div[dir="auto"], div, span')].filter((e) => (e.childElementCount === 0 || /^keyfact-(chip|gist)$/.test(e.dataset.testid || '')) && e.textContent.trim()).map((e) => {
      const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
      const role = e.dataset.testid === 'keyfact-sup' ? 'superscript' : e.dataset.testid || (e.closest('[data-testid="keyfact-chip"]') ? 'chip' : 'label');
      return { face: face.dataset.testid, role, color: cs.color, size: parseFloat(cs.fontSize), weight: cs.fontWeight, x: r.left, y: r.top, w: r.width, h: r.height };
    })));
  await p.addStyleTag({ content: '[data-testid^="keyfact-face-"] * { color: transparent !important; }' });
  await p.waitForTimeout(300);
  await p.screenshot({ path: `/tmp/p76/contrast${process.env.TAG || ''}_${look}.png` });
  await ctx.close();
}
await b.close();
fs.writeFileSync(process.env.RECTS || '/tmp/p76/contrast_rects.json', JSON.stringify(all));
console.log(Object.fromEntries(Object.entries(all).map(([k, v]) => [k, v.length])));
