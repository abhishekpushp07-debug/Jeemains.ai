// Phase 76 proof: the 24-face gallery (dark + light) at the 340-phone face width (276) through /face-lab.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const B = process.env.B || 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const ids = fs.readFileSync(process.env.IDS || '/tmp/p76/gallery_ids.txt', 'utf8').trim();
const w = process.env.FW || '276';
const out = process.env.OUT || '/tmp/p76/shots'; fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
for (const look of ['dark', 'light']) {
  const ctx = await b.newContext({ viewport: { width: 4 * (Number(w) + 18) + 22, height: 1300 }, deviceScaleFactor: 1, colorScheme: look });
  await ctx.addInitScript((l) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); }, look);
  const p = await ctx.newPage();
  const kit = []; p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kit.push(r.url()); });
  await p.goto(`${B}/face-lab?w=${w}&cards=${encodeURIComponent(ids)}`);
  await p.getByTestId('face-lab-ready').waitFor({ state: 'attached', timeout: 60000 });
  await p.waitForTimeout(1500);
  const n = await p.locator('[data-testid^="keyfact-face-"]').count();
  const fb = await p.getByText(/^fallback:/).count();
  await p.screenshot({ path: `${out}/${process.env.PREFIX || 'gallery_24'}_${look}.png` });
  console.log(look, 'faces', n, 'fallbacks', fb, 'kit requests', kit.length);
  await ctx.close();
}
await b.close();
