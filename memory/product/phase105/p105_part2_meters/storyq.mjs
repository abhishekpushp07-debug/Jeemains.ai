// Phase 105 part 2: Story viewer cold open. Fresh profile, 6x CPU, Fast 4G: Home ready + 3 s, then a ring tap -> the first
// slide's card on screen with its formula image loaded (or its text, for a text slide).
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIRS = process.argv.slice(2); let DIR;
const srv = http.createServer((req, res) => { if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; } let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html'); res.end(fs.readFileSync(f)); }).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
for (const d of DIRS) for (const [exam, ring] of [['JEE', 'story-ring-jee-phy-11'], ['NEET', 'story-ring-neet-chemistry-11']]) {
  DIR = d;
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 } }); const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
  await p.goto('http://localhost:8215/manifest.json'); await p.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('st-' + Math.random())); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }, exam);
  await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 150, downloadThroughput: 9e6 / 8, uploadThroughput: 1.5e6 / 8 }); await c.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  await p.goto('http://localhost:8215/home'); await p.getByTestId('home-tile-physics').waitFor({ timeout: 60000 }); await p.waitForTimeout(3000);
  let id = 'story-ring-neet-chemistry-11';
  if (exam === 'JEE') { await p.getByTestId('story-ring-formula').first().click(); await p.getByTestId('formula-list').first().waitFor({ timeout: 20000 }); await p.waitForTimeout(2500); id = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="formula-ring-"]')].map((e) => e.dataset.testid).find((x) => /^formula-ring-[a-z]+-[a-z]+-1[12]$/.test(x))); }
  const t0 = Date.now(); await p.getByTestId(id).first().click({ noWaitAfter: true });
  let ms = null;
  try { await p.waitForFunction(() => { const s = document.querySelector('[data-testid^="story-slide-"]'); if (!s) return false; const r = s.getBoundingClientRect(); if (!(r.width > 0)) return false; const imgs = [...s.querySelectorAll('img')]; return imgs.every((i) => i.complete && i.naturalWidth > 0); }, null, { timeout: 20000, polling: 30 }); ms = Date.now() - t0; } catch {}
  console.log('STORYQ', path.basename(d), exam, id, ms);
  await ctx.close();
}
await b.close(); srv.close();
