// Phase 76 v2: the Important deck on the production web build: swipes (right = next, left = previous), the counter,
// un-star / star, the Power sheet credit on a strip card, and face-image requests.
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const fav = ['wc-bio11-tlw-v3-006', 'wc-bio12-srifp-v3-084', 'wc-bio12-srifp-v3-001'];
const b = await chromium.launch();
const res = {};
for (const look of ['dark', 'light']) {
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, colorScheme: look });
  await ctx.addInitScript(([l, fav]) => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('witcards.marks', JSON.stringify(JSON.stringify({ fav_cards: fav, fav_chapters: [], seen: [] }))); }, [look, fav]);
  const p = await ctx.newPage();
  const kit = []; p.on('request', (r) => { if (r.url().includes('/fig/kit/')) kit.push(r.url()); });
  await p.goto('http://127.0.0.1:8092/cards/important?subject=biology');
  await p.getByTestId('witcard-face').waitFor({ timeout: 60000 }); await p.waitForTimeout(1500);
  const st = async (after) => ({ after, counter: (await p.getByTestId('cards-page').textContent()).match(/(\d+) \/ (\d+)/)?.[0], title: (await p.getByTestId('witcard-title').first().textContent()).slice(0, 40), panel: await p.locator('[data-testid="witcard-face"] [data-testid="keyfact-face"]').count(), strip: await p.locator('[data-testid="witcard-face"] [data-testid="keyfact-strip"]').count() });
  const swipe = async (dx) => { await p.mouse.move(195, 650); await p.mouse.down(); for (let i = 1; i <= 10; i++) await p.mouse.move(195 + (dx * i) / 10, 650 + i); await p.mouse.up(); await p.waitForTimeout(900); };
  const steps = [await st('open')];
  await swipe(240); steps.push(await st('swipe right'));
  await swipe(240); steps.push(await st('swipe right'));
  await swipe(-240); steps.push(await st('swipe left'));
  await p.getByTestId('witcard-power').click(); await p.waitForTimeout(1200);
  const credit = await p.evaluate(() => [...document.querySelectorAll('div')].map((e) => e.textContent).find((t) => /Drawn by Wit Cards from the card/.test(t ?? '') && t.length < 120) ?? null);
  await p.keyboard.press('Escape'); await p.waitForTimeout(600);
  res[look] = { steps, powerCredit: credit, faceKitRequests: kit.length };
  await ctx.close();
}
await b.close();
fs.writeFileSync('/app/memory/product/phase76/deck_v2.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1));
