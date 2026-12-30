// Phase 135 (iteration_142 item 1): the Quiz arena's Solo Sprint start, double-tapped, on the served build (localhost:8235).
import { createRequire } from 'module'; import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const B = 'http://localhost:8235';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135guardq' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }); await p0.close();
const p = await ctx.newPage(); const posts = [];
p.on('request', (r) => { if (r.method() === 'POST' && /\/api\/rf\/sessions$/.test(r.url())) posts.push(JSON.parse(r.postData() || '{}').request_id); });
await p.goto(`${B}/quiz`); await p.waitForSelector('[data-testid="rf-start-button"]', { timeout: 60000 }); await p.waitForTimeout(5000);
const ids = await p.evaluate(() => [...document.querySelectorAll('[data-testid]')].filter((e) => { const r = e.getBoundingClientRect(); return r.width && r.top < 120 && r.left < 120; }).map((e) => e.getAttribute('data-testid'))); console.error('top-left ids', ids.join(','));
if (ids.includes('rf-daily-popup')) { await p.locator('[data-testid="rf-daily-popup-exit"]').click(); await p.waitForTimeout(1500); } // the daily's once-a-day popup
await p.locator('[data-testid="rf-start-button"]').click(); await p.waitForTimeout(2500);
await p.screenshot({ path: '/tmp/p135/guardq.png' });
await p.locator('[data-testid^="rf-scope-chapter-"]').first().click(); await p.waitForTimeout(800);
await p.locator('[data-testid="rf-scope-done"]').dblclick();
await p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 30000 }).catch(() => undefined); await p.waitForTimeout(2500);
const out = { posts: posts.length, distinct: new Set(posts).size, arenas: await p.locator('[data-testid="rf-card-prompt"]').count(), url: new URL(p.url()).pathname };
fs.writeFileSync('/app/memory/product/phase135/runs/guard_quiz.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out));
await browser.close();
