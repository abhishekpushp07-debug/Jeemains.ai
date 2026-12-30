// Phase 135 (iteration_142 item 1): one tap = one request_id = one card screen, on the served build (localhost:8235).
// node guard135.mjs   -> runs/guard.json
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const B = 'http://localhost:8235';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const out = {};
async function fresh() {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135guard' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }); await p0.close();
  const p = await ctx.newPage(); const posts = [];
  p.on('request', (r) => { if (r.method() === 'POST' && /\/api\/rf\/sessions$/.test(r.url())) posts.push(JSON.parse(r.postData() || '{}').request_id); });
  await p.goto(`${B}/chapter/jee-phy-11-laws-of-motion`); await p.waitForSelector('[data-testid="chapter-rapid-fire"]', { timeout: 60000 }); await p.waitForTimeout(2000);
  return { ctx, p, posts };
}
const arenas = (p) => p.locator('[data-testid="rf-card-prompt"]').count();
// 1) double tap
{ const { ctx, p, posts } = await fresh();
  await p.locator('[data-testid="chapter-rapid-fire"]').dblclick(); await p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 30000 }); await p.waitForTimeout(2500);
  out.double_tap = { posts: posts.length, distinct: new Set(posts).size, arenas: await arenas(p), url_r: new URL(p.url()).searchParams.get('r'), r_matches: posts[0] === new URL(p.url()).searchParams.get('r') };
  await ctx.close(); }
// 2) triple tap fast (clicks 40 ms apart)
{ const { ctx, p, posts } = await fresh();
  for (let i = 0; i < 3; i++) { await p.locator('[data-testid="chapter-rapid-fire"]').click({ noWaitAfter: true, force: true }).catch(() => undefined); await p.waitForTimeout(40); }
  await p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 30000 }); await p.waitForTimeout(2500);
  out.triple_tap = { posts: posts.length, arenas: await arenas(p) }; await ctx.close(); }
// 3) tap, back at once, tap again: the button works again on return; each intentional tap = 1 request
{ const { ctx, p, posts } = await fresh();
  await p.locator('[data-testid="chapter-rapid-fire"]').click(); await p.waitForTimeout(300); await p.goBack();
  await p.waitForSelector('[data-testid="chapter-rapid-fire"]', { timeout: 30000 }); await p.waitForTimeout(1500);
  await p.locator('[data-testid="chapter-rapid-fire"]').dblclick(); await p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 30000 }); await p.waitForTimeout(2500);
  out.back_then_double_tap = { posts: posts.length, distinct: new Set(posts).size, arenas: await arenas(p) }; await ctx.close(); }
console.log(JSON.stringify(out));
// 4) the sprint request fails (server 503 once): the card screen shows its error; back on the chapter the button works again
{ const { ctx, p, posts } = await fresh();
  out.after_failure = {}; let failed = 0;
  await p.route(/\/api\/rf\/sessions$/, (r) => { if (r.request().method() === 'POST' && !failed) { failed = 1; return r.fulfill({ status: 503, contentType: 'application/json', body: '{"detail":"busy"}' }); } return r.continue(); });
  await p.locator('[data-testid="chapter-rapid-fire"]').click(); await p.waitForTimeout(3000);
  out.after_failure.screen = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="rf-"]')].map((e) => e.getAttribute('data-testid')).slice(0, 6));
  await p.goBack(); await p.waitForSelector('[data-testid="chapter-rapid-fire"]', { timeout: 30000 }); await p.waitForTimeout(1500);
  await p.locator('[data-testid="chapter-rapid-fire"]').click(); out.after_failure.retap_opens = await p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 30000 }).then(() => true).catch(() => false);
  out.after_failure.posts = posts.length; await ctx.close(); }
fs.writeFileSync('/app/memory/product/phase135/runs/guard.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out));
await browser.close();
