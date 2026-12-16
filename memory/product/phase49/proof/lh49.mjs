// Phase 49: Lighthouse mobile (default throttling) on the production web export, 3 runs each, median.
// A guest session is put in localStorage first (same Chrome profile, storage reset off).
//   node /app/memory/product/phase49/proof/lh49.mjs http://localhost:8090 label
import { createRequire } from 'module';
import { execFileSync } from 'child_process';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const BASE = process.argv[2], LABEL = process.argv[3] || 'run';
const PAGES = { home: '/colleges', college: '/colleges/aiims-delhi-new-delhi', story: '/colleges/story/iit-delhi' };
const dir = '/tmp/lh49'; fs.mkdirSync(dir, { recursive: true });
const ctx = await chromium.launchPersistentContext(dir + '/profile', { executablePath: '/usr/bin/google-chrome', args: ['--headless=new', '--no-sandbox'] });
const p = await ctx.newPage();
await p.goto(BASE + '/', { waitUntil: 'domcontentloaded' });
await p.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('lh49-guest')); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
await ctx.close();  // the profile keeps the guest session; Lighthouse opens its own Chrome on it
const out = {};
for (const [k, path] of Object.entries(PAGES)) {
  const scores = [];
  for (let i = 0; i < 3; i++) {
    const f = `${dir}/${LABEL}_${k}_${i}.json`;
    const prof = `${dir}/p_${LABEL}_${k}_${i}`;  // a fresh profile: only the guest session (Local Storage), a COLD HTTP cache
    fs.mkdirSync(prof + '/Default', { recursive: true });
    fs.cpSync(dir + '/profile/Default/Local Storage', prof + '/Default/Local Storage', { recursive: true });
    try {
      execFileSync('nice', ['-n', '10', 'lighthouse', BASE + path, `--chrome-flags=--headless=new --no-sandbox --user-data-dir=${prof}`, '--disable-storage-reset', '--max-wait-for-load=45000', '--only-categories=performance', '--output=json', `--output-path=${f}`, '--quiet'], { stdio: 'ignore', timeout: 240000 });
      const r = JSON.parse(fs.readFileSync(f, 'utf8'));
      scores.push({ score: Math.round(r.categories.performance.score * 100), lcp: Math.round(r.audits['largest-contentful-paint'].numericValue), tbt: Math.round(r.audits['total-blocking-time'].numericValue), fcp: Math.round(r.audits['first-contentful-paint'].numericValue), url: r.finalDisplayedUrl });
    } catch (e) { scores.push({ error: String(e).slice(0, 120) }); }
  }
  const ok = scores.filter((s) => s.score !== undefined).sort((a, b) => a.score - b.score);
  out[k] = { median: ok[Math.floor(ok.length / 2)] || null, runs: scores };
}
fs.writeFileSync(`/app/memory/product/phase49/proof/lh_${LABEL}.json`, JSON.stringify(out, null, 1));
console.log(JSON.stringify(Object.fromEntries(Object.entries(out).map(([k, v]) => [k, v.median]))));
