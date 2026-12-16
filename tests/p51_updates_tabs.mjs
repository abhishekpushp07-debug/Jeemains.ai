// Phase 51 retest: open Updates in place on Madras / IPGMER / AIIMS Delhi, count tabs, look for State quota (usage: node p51_updates_tabs.mjs <origin>)
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('/usr/lib/node_modules/@playwright/test');
const origin = process.argv[2];
const IDS = ['madras-medical-college-and-government-general-hospital-chenn', 'institute-of-post-graduate-medical-education-and-research-ko', 'aiims-delhi-new-delhi'];
const browser = await chromium.launch({ args: ['--no-sandbox'] });
const ctx = await browser.newContext({ viewport: { width: 340, height: 720 } });
const page = await ctx.newPage();
for (const id of IDS) {
  try {
    await page.goto(`${origin}/colleges/${id}`, { waitUntil: 'domcontentloaded' });
    await page.waitForSelector('[data-testid=college-section-updates]', { timeout: 30000 });
    await page.click('[data-testid=college-section-updates]', { force: true });
    await page.waitForSelector('[data-testid=college-inplace-card]', { timeout: 10000 });
    await page.waitForTimeout(800);
    const dots = await page.locator('[data-testid^=college-inplace-dot-]').count();
    const title = await page.textContent('[data-testid=college-inplace-title]');
    const first = (await page.textContent('[data-testid=college-inplace-page]')) || '';
    const links = await page.evaluate(() => [...document.querySelectorAll('[data-testid=college-inplace-card] a')].map((a) => a.href).join(' '));
    let second = '';
    if (dots > 1) { await page.click('[data-testid=college-inplace-dot-1]', { force: true }); await page.waitForTimeout(700); second = (await page.textContent('[data-testid=college-inplace-page]')) || ''; }
    const card = await page.locator('[data-testid=college-inplace-card]').boundingBox();
    const sw = await page.evaluate(() => document.documentElement.scrollWidth);
    console.log(`${id.slice(0, 40)} title=${title} dots=${dots} card=${Math.round(card.x)}+${Math.round(card.width)} scrollW=${sw}\n  p1=${first.slice(0, 220)}\n  p2=${second.slice(0, 220)}\n  nta=${/nta/i.test(first + links)} mcc=${/mcc/i.test(first + links)} stateQuota=${/state quota/i.test(second + first)}`);
    await page.screenshot({ path: `/tmp/p51u-${id.slice(0, 12)}.jpeg`, quality: 40 });
  } catch (e) { console.log(id, 'ERROR', String(e).slice(0, 200)); }
}
await browser.close();
