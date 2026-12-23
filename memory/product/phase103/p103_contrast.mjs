// Phase 103 (copy of phase99/l2_contrast.mjs, more sizes): text contrast on Home over the water-droplet background.
//   node /app/memory/product/phase99/l2_contrast.mjs <export dir> [look]
// For each text (greeting, name, Explore, Stories labels, Rank card eyebrow/title/subtitle) it reads the text colour and
// box, hides ALL text (colour transparent) and screenshots the same frame; l2_contrast.py then measures the background
// under each box:
// the contrast ratio against the 10th-percentile (dark text) or 90th-percentile (light text) background luminance, so a
// few specks do not decide but a real droplet edge does. Needs 4.5:1.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const DIR = process.argv[2], LOOK = process.argv[3] || 'light', OUT = process.argv[4] || '/tmp/p103/contrast';
fs.mkdirSync(OUT, { recursive: true });
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8204);
const lum = ([r, g, b]) => { const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
const ratio = (a, b) => (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const rows = []; let worst = 99;
for (const exam of ['JEE', 'NEET']) for (const [width, vh] of [[360, 1400], [412, 1400], [673, 1400], [1024, 1400], [1280, 800]]) {
  const ctx = await browser.newContext({ viewport: { width, height: vh }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  await page.goto('http://localhost:8204/manifest.json');
  await page.evaluate(([exam, look]) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99c-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify(look)); }, [exam, LOOK]);
  await page.goto('http://localhost:8204/home', { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  await page.waitForFunction(() => { const im = [...document.querySelectorAll('[data-testid="home-backdrop"] img')]; return im.length && im.every((i) => i.complete && i.naturalWidth > 0); }, null, { timeout: 60000 });
  await page.waitForTimeout(1500); // entrance animations settle
  const grab = () => page.evaluate(() => {
    const ids = ['home-greeting-text', 'home-greeting-name', 'home-explore-label', 'rank-card-cutoff-title', 'rank-card-cutoff-subtitle'];
    const els = [...ids.map((id) => document.querySelector(`[data-testid="${id}"]`)), ...document.querySelectorAll('[data-testid^="story-label-"], [data-testid^="match-portal-"][data-testid$="-label"]')].filter(Boolean);
    const eyebrow = [...document.querySelectorAll('[data-testid="rank-card-cutoff"] *')].find((d) => d.textContent === 'Rank' && d.children.length === 0);
    if (eyebrow) { eyebrow.setAttribute('data-c', 'rank-card-eyebrow'); els.push(eyebrow); }
    return els.map((e) => { const r = e.getBoundingClientRect(); const c = getComputedStyle(e).color.match(/[\d.]+/g).map(Number); return { id: e.getAttribute('data-testid') || e.getAttribute('data-c'), x: r.left, y: r.top, w: r.width, h: r.height, color: c.slice(0, 3), text: e.textContent.slice(0, 24) }; });
  });
  for (const pass of ['start', 'end']) {
    if (pass === 'end') { await page.evaluate(() => { const r = document.querySelector('[data-testid="home-stories-row"]'); const sc = r.scrollWidth > r.clientWidth ? r : r.firstElementChild; sc.scrollLeft = 99999; r.scrollLeft = 99999; }); await page.waitForTimeout(600); }
    const texts = (await grab()).filter((t) => t.x >= 0 && t.x + t.w <= width);
    await page.addStyleTag({ content: '* { color: transparent !important; text-shadow: none !important; }' });
    await page.waitForTimeout(150);
    await page.screenshot({ path: `${OUT}/${LOOK}_${exam}_${width}_${pass}.png` });
    fs.writeFileSync(`${OUT}/${LOOK}_${exam}_${width}_${pass}.json`, JSON.stringify(texts));
    await page.addStyleTag({ content: '* { color: revert-layer; }' });
    await page.evaluate(() => { document.querySelectorAll('style').forEach((st) => { if (st.textContent.includes('color: transparent !important') || st.textContent.includes('revert-layer')) st.remove(); }); });
    await page.waitForTimeout(150);
  }
  await ctx.close();
}
await browser.close(); srv.close();
