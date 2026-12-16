// Phase 51 (Q-502): Phase 49 timings + tap -> first section. Phase 49 (Q-479..481, Q-483, Q-484): tap timings, first photo, and a 30-college soak with heap, on a web export.
// Profile: 4x CPU slowdown + Fast 3G (CDP). Guest session in localStorage.
//   node /app/memory/product/phase51/proof/timings51.mjs http://localhost:8091 label [soak]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2], LABEL = process.argv[3] || 'run', SOAK = process.argv[4] === 'soak';
const FIVE = ['aiims-delhi-new-delhi', 'iit-delhi', 'iit-bombay', 'nit-trichy', 'jipmer-puducherry'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(e.message.slice(0, 160)));
const cdp = await ctx.newCDPSession(page);
await cdp.send('Network.enable');
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 562, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8 });
await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('t49-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
const out = { cold: [], cached: [], sectionCold: [], sectionCached: [], photoCold: [], photoRepeat: [], errors };
const photoShown = () => page.waitForFunction(() => [...document.querySelectorAll('img')].some((i) => i.complete && i.naturalWidth > 0 && i.getBoundingClientRect().width > 200), null, { timeout: 30000 });
async function open(id) {
  const t = Date.now();
  await page.evaluate((u) => { window.history.pushState({}, '', u); window.dispatchEvent(new PopStateEvent('popstate')); }, '/colleges/' + id);
  await page.getByTestId('college-name').first().waitFor({ timeout: 60000 });
  const content = Date.now() - t;
  let section = null;
  try { await page.locator('[data-testid="college-rings"], [data-testid="college-facts"], [data-testid="college-inplace"]').first().waitFor({ timeout: 60000 }); section = Date.now() - t; } catch { section = null; }
  let photo = null;
  try { await photoShown(); photo = Date.now() - t; } catch { photo = null; }
  return { content, photo, section };
}
await page.goto(BASE + '/colleges', { waitUntil: 'domcontentloaded' });
await page.getByTestId('colleges-screen').waitFor({ timeout: 120000 });
for (const id of FIVE) {
  const a = await open(id); out.cold.push(a.content); out.sectionCold.push(a.section); out.photoCold.push(a.photo);
  await page.goBack(); await page.getByTestId('colleges-screen').waitFor({ timeout: 60000 });
}
for (const id of FIVE) {
  const b = await open(id); out.cached.push(b.content); out.sectionCached.push(b.section); out.photoRepeat.push(b.photo);
  await page.goBack(); await page.getByTestId('colleges-screen').waitFor({ timeout: 60000 });
}
if (SOAK) {
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 });
  const heap = async () => { await page.evaluate(() => window.gc && window.gc()); return page.evaluate(() => performance.memory.usedJSHeapSize); };
  const idx = await (await fetch('http://localhost:8001/api/colleges/index?stream=engineering')).json().catch(() => null);
  const ids = (idx?.colleges || []).filter((c) => c.has_content).slice(0, 30).map((c) => c.id);
  const h0 = await heap(); let opened = 0;
  for (const id of ids) {
    try {
      await open(id);
      const open1 = page.getByTestId('college-hero-open');
      if (await open1.count()) { await open1.first().click(); for (let k = 0; k < 6; k++) { await page.mouse.click(370, 420); await page.waitForTimeout(150); } await page.keyboard.press('Escape'); }
      await page.goBack(); await page.goBack().catch(() => {}); await page.goto(BASE + '/colleges', { waitUntil: 'domcontentloaded' }).catch(() => {});
      await page.getByTestId('colleges-screen').waitFor({ timeout: 60000 }); opened++;
    } catch (e) { errors.push('soak ' + id + ': ' + String(e).slice(0, 100)); }
  }
  out.soak = { opened, heapStartMB: +(h0 / 1048576).toFixed(1), heapEndMB: +((await heap()) / 1048576).toFixed(1) };
  out.soak.growthMB = +(out.soak.heapEndMB - out.soak.heapStartMB).toFixed(1);
}
const med = (a) => { const b = a.filter((x) => x != null).sort((x, y) => x - y); return b.length ? b[Math.floor(b.length / 2)] : null; };
out.summary = { coldMedian: med(out.cold), cachedMedian: med(out.cached), sectionColdMedian: med(out.sectionCold), sectionCachedMedian: med(out.sectionCached), photoColdMedian: med(out.photoCold), photoRepeatMedian: med(out.photoRepeat), pageErrors: errors.length };
fs.writeFileSync(`/app/memory/product/phase51/proof/timings_${LABEL}.json`, JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ...out.summary, soak: out.soak }));
await browser.close();
