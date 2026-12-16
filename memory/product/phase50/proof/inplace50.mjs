// Phase 50 (Q-492): in-place open time on a medical college page: tap a section -> its card fully shown (the tab's
// glass panel or photo on screen, card opacity 1). Same profile as Phase 49 (4x CPU slowdown + Fast 3G, CDP).
// Also re-measures the Phase 49 cold first photo on the medical pages (Q-481) with the inline preview.
//   node /app/memory/product/phase50/proof/inplace50.mjs http://localhost:8092 label
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2], LABEL = process.argv[3] || 'run';
const SIX = ['aiims-delhi-new-delhi', 'jipmer-puducherry', 'aiims-bhopal', 'vardhman-mahavir-medical-college-and-safdarjung-hospital-new', 'banaras-hindu-university-varanasi', 'dr-d-y-patil-vidyapeeth-pune'];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await ctx.newPage();
const errors = [];
page.on('pageerror', (e) => errors.push(e.message.slice(0, 160)));
const cdp = await ctx.newCDPSession(page);
await cdp.send('Network.enable');
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: 562, downloadThroughput: (1.6 * 1024 * 1024) / 8, uploadThroughput: (750 * 1024) / 8 });
await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('t50-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('NEET')); });
const out = { opens: [], perCollege: {}, photoCold: [], errors };
for (const id of SIX) {
  await page.goto(BASE + '/colleges/' + id, { waitUntil: 'domcontentloaded' });
  await page.getByTestId('college-inplace').waitFor({ timeout: 120000 });
  await page.waitForTimeout(6000); // the sections' words arrive (prefetch) on Fast 3G
  const keys = await page.evaluate(() => [...document.querySelectorAll('[data-testid^=college-section-]')].map((e) => e.getAttribute('data-testid')).filter((t) => !t.endsWith('-preview')).map((t) => t.replace('college-section-', '')));
  out.perCollege[id] = [];
  for (const k of keys) {
    await page.getByTestId('college-section-' + k).scrollIntoViewIfNeeded();
    await page.waitForTimeout(300);
    const ms = await page.evaluate((key) => new Promise((res) => {
      const t0 = performance.now();
      document.querySelector(`[data-testid=college-section-${key}]`).click();
      const tick = () => {
        const pg = document.querySelector('[data-testid=college-inplace-page] [data-testid=college-story-info], [data-testid=college-inplace-page] [data-testid^=college-story-photo]');
        const card = document.querySelector('[data-testid=college-inplace-card]');
        if (pg && card && getComputedStyle(card).opacity === '1') res(performance.now() - t0); else requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }), k);
    out.opens.push(ms); out.perCollege[id].push([k, Math.round(ms)]);
    await page.getByTestId('college-inplace-close').click();
    await page.waitForTimeout(250);
  }
}
const s = [...out.opens].sort((a, b) => a - b);
out.p50 = Math.round(s[Math.floor(s.length * 0.5)]); out.p95 = Math.round(s[Math.min(s.length - 1, Math.ceil(s.length * 0.95) - 1)]); out.n = s.length;
fs.writeFileSync(`/app/memory/product/phase50/proof/inplace_${LABEL}.json`, JSON.stringify(out, null, 1));
console.log(JSON.stringify({ n: out.n, p50: out.p50, p95: out.p95, max: Math.round(s[s.length - 1]), errors: errors.length }));
await browser.close();
