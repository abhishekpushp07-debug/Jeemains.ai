// Phase 44 Jamia checks: page/type/stories/official chip/tab advance + search + type filter sheet
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium, expect } = require('@playwright/test');
const BASE = 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com';
const ID = 'jamia-millia-islamia-new-delhi';
const browser = await chromium.launch();
const ctx = await browser.newContext({ baseURL: BASE, viewport: { width: 390, height: 844 } });
const page = await ctx.newPage();
const errs = [];
page.on('console', (m) => { if (m.type() === 'error') errs.push(m.text().slice(0, 250)); });
page.on('pageerror', (e) => errs.push('PAGEERROR ' + e.message.slice(0, 250)));
const R = {};
const step = async (n, f) => { try { await f(); R[n] = 'PASS'; } catch (e) { R[n] = 'FAIL: ' + String(e.message).split('\n').slice(0, 4).join(' | '); } console.log(n, R[n]); };
await page.goto('/', { waitUntil: 'domcontentloaded' });
await page.evaluate((g) => { localStorage.setItem('witcards.guest_id', JSON.stringify(g)); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); }, 'tscheck-p44-' + Date.now());

await step('2a page opens + type Central University', async () => {
  await page.goto('/colleges/' + ID);
  await expect(page.getByTestId('college-type')).toBeVisible({ timeout: 60000 });
  const t = await page.getByTestId('college-type').innerText();
  console.log('college-type:', t);
  expect(t).toContain('CENTRAL UNIVERSITY');
  const rings = await page.evaluate(() => [...document.querySelectorAll('[data-testid^="college-ring-"]')].map((e) => e.dataset.testid).filter((x) => /^college-ring-[^-]+(-[^-]+)*$/.test(x) && !/-(seen|new|name)$/.test(x)));
  console.log('rings:', JSON.stringify(rings));
  expect(rings.length).toBeGreaterThan(0);
});
await step('2b stories open, tabs advance, official chip', async () => {
  const first = page.locator('[data-testid^="college-ring-"]').first();
  await first.click();
  await expect(page.getByTestId('college-story-viewer')).toBeVisible({ timeout: 30000 });
  await expect(page.getByTestId('college-story-place')).toBeVisible({ timeout: 30000 });
  let chip = false; const places = [];
  for (let i = 0; i < 12; i++) {
    const p = await page.getByTestId('college-story-place').innerText().catch(() => 'n/a');
    places.push(p);
    if (await page.getByTestId('college-story-official-site').isVisible().catch(() => false)) chip = true;
    if (await page.getByTestId('college-story-end').isVisible().catch(() => false)) break;
    await page.getByTestId('college-story-pause').click().catch(() => {});
    await page.getByTestId('college-story-pause').click().catch(() => {});
    await page.mouse.click(340, 500);
    await page.waitForTimeout(700);
  }
  console.log('places:', JSON.stringify(places), 'officialChip:', chip);
  expect(new Set(places).size).toBeGreaterThan(1);
  expect(chip).toBe(true);
  await page.getByTestId('college-story-close').click().catch(() => {});
});
await step('3a search Jamia first', async () => {
  await page.waitForTimeout(1500);
  await page.goto('/colleges', { waitUntil: 'domcontentloaded' }).catch(async () => { await page.waitForTimeout(1500); await page.goto('/colleges', { waitUntil: 'domcontentloaded' }); });
  await expect(page.getByTestId('colleges-search')).toBeVisible({ timeout: 60000 });
  for (const q of ['Jamia', 'jmi', 'Jamia Millia']) {
    await page.getByTestId('colleges-search').fill(q);
    await page.waitForTimeout(800);
    const ids = await page.evaluate(() => [...document.querySelectorAll('[data-testid^="colleges-row-"]')].map((e) => e.dataset.testid).filter((x) => !x.endsWith('-cover')).slice(0, 3));
    console.log('search', q, '->', JSON.stringify(ids));
    if (q === 'Jamia') expect(ids[0]).toBe('colleges-row-' + ID);
  }
  await page.getByTestId('colleges-search').fill('');
});
await step('3b type filter Central University lists Jamia', async () => {
  await page.getByTestId('colleges-filter-type').click();
  await expect(page.getByTestId('colleges-type-central-university')).toBeVisible({ timeout: 10000 });
  const opts = await page.evaluate(() => [...document.querySelectorAll('[data-testid^="colleges-type-"]')].map((e) => e.dataset.testid));
  console.log('type options:', JSON.stringify(opts));
  await page.getByTestId('colleges-type-central-university').click();
  await page.waitForTimeout(1000);
  console.log('filter chip:', await page.getByTestId('colleges-filter-type').innerText(), '| count:', await page.getByTestId('colleges-count').innerText());
  const ids = await page.evaluate(() => [...document.querySelectorAll('[data-testid^="colleges-row-"]')].map((e) => e.dataset.testid).filter((x) => !x.endsWith('-cover')));
  console.log('rows:', JSON.stringify(ids));
  expect(ids).toContain('colleges-row-' + ID);
});
console.log('console errors:', errs.length, JSON.stringify(errs.slice(0, 5)));
console.log(JSON.stringify(R, null, 1));
await browser.close();
