// Runner for saved .emergent checks (page/expect/shot) — shot is a no-op (no screenshot evidence)
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium, expect } = require('@playwright/test');
const BASE = 'https://witcards-jee--7dwx0gi8.preview.emergentagent.com';
const dir = '/app/.emergent/scripts/checks/';
const names = process.argv.slice(2);
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
const browser = await chromium.launch();
const results = {};
for (const name of names) {
  const meta = JSON.parse(fs.readFileSync(dir + name + '.meta.json', 'utf8'));
  const body = fs.readFileSync(dir + name + '.mjs', 'utf8');
  const ctx = await browser.newContext({ baseURL: BASE, viewport: meta.viewport || { width: 390, height: 844 } });
  const page = await ctx.newPage();
  const consoleErrs = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrs.push(m.text().slice(0, 200)); });
  page.on('pageerror', (e) => consoleErrs.push('PAGEERROR ' + e.message.slice(0, 200)));
  const t0 = Date.now();
  try {
    await page.goto(meta.url || BASE + '/', { waitUntil: 'domcontentloaded' });
    const fn = new AsyncFunction('page', 'expect', 'shot', body);
    await fn(page, expect, async () => {});
    results[name] = 'PASS';
  } catch (e) {
    results[name] = 'FAIL: ' + String(e.message).split('\n').slice(0, 6).join(' | ');
  }
  console.log(`== ${name}: ${results[name]} (${Date.now() - t0} ms) consoleErrors=${consoleErrs.length}`, consoleErrs.slice(0, 3));
  await ctx.close();
}
await browser.close();
console.log(JSON.stringify(results, null, 1));
