// Phase 50: where a cached college open spends its time (4x CPU), CDP profiler, top self-time functions.
//   node /app/memory/product/phase50/proof/prof50.mjs http://localhost:8092 iit-delhi
import { createRequire } from 'module';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2], ID = process.argv[3] || 'iit-delhi';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
const page = await ctx.newPage();
const cdp = await ctx.newCDPSession(page);
await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
await page.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
await page.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('t50p-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
await page.goto(BASE + '/colleges', { waitUntil: 'domcontentloaded' });
await page.getByTestId('colleges-screen').waitFor({ timeout: 120000 });
const open = async () => {
  const t = Date.now();
  await page.evaluate((u) => { window.history.pushState({}, '', u); window.dispatchEvent(new PopStateEvent('popstate')); }, '/colleges/' + ID);
  await page.getByTestId('college-name').first().waitFor({ timeout: 60000 });
  return Date.now() - t;
};
console.log('cold', await open()); await page.goBack(); await page.getByTestId('colleges-screen').waitFor();
await page.waitForTimeout(1500);
await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 200 }); await cdp.send('Profiler.start');
const ms = await open();
const { profile } = await cdp.send('Profiler.stop');
console.log('cached', ms);
const self = new Map(); const byId = new Map(profile.nodes.map((n) => [n.id, n]));
const dt = profile.timeDeltas; const counts = new Map();
profile.samples.forEach((id, i) => counts.set(id, (counts.get(id) || 0) + (dt[i] || 0)));
for (const [id, us] of counts) { const n = byId.get(id); const k = `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop().slice(0, 30)}:${n.callFrame.lineNumber}`; self.set(k, (self.get(k) || 0) + us); }
console.log([...self].sort((a, b) => b[1] - a[1]).slice(0, 25).map(([k, v]) => `${(v / 1000).toFixed(1)}ms ${k}`).join('\n'));
await browser.close();
