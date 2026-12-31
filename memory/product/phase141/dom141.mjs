// Phase 141 (Q-14101 / REQ-14109 support): DOM element count on Home and the Wit Cards viewer (a proxy for layered views).
// Usage: node dom141.mjs <export dir> <label>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.svg') ? 'image/svg+xml' : 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(8235);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const out = {};
for (const scheme of ['light', 'dark']) for (const [name, route, sel] of [['home', '/home', 'home-tile-physics'], ['viewer', '/stories/jee-physics-11?chapter=jee-phy-11-laws-of-motion', 'story-slide-title']]) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block', reducedMotion: 'reduce' });
  const p0 = await ctx.newPage(); await p0.goto('http://localhost:8235/manifest.json');
  await p0.evaluate((s) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p141dom' + Math.random().toString(36).slice(2, 9))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('witcards.look', JSON.stringify(s)); }, scheme); await p0.close();
  const p = await ctx.newPage(); await p.goto('http://localhost:8235' + route); await p.waitForSelector(`[data-testid="${sel}"]`, { timeout: 60000 }); await p.waitForTimeout(6000);
  out[`${scheme}_${name}`] = await p.evaluate(() => ({ elements: document.querySelectorAll('*').length, svg: document.querySelectorAll('svg').length, img: document.querySelectorAll('img').length, bgImage: [...document.querySelectorAll('div')].filter((d) => getComputedStyle(d).backgroundImage !== 'none').length, backdropFilter: [...document.querySelectorAll('div')].filter((d) => { const s = getComputedStyle(d); return (s.backdropFilter && s.backdropFilter !== 'none') || (s.webkitBackdropFilter && s.webkitBackdropFilter !== 'none'); }).length, animations: document.getAnimations().length }));
  await ctx.close();
}
fs.writeFileSync(`/app/memory/product/phase141/runs/dom_${LABEL}.json`, JSON.stringify(out, null, 1)); console.log(LABEL, JSON.stringify(out));
await browser.close(); srv.close();
