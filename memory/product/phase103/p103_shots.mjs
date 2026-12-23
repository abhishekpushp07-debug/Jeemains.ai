// Phase 103 screenshots and checks: node /app/memory/product/phase103/p103_shots.mjs <export dir> <out dir> [only-prefix]
// Serves the web export (SPA fallback). For each shot it starts a fresh guest, sets the exam and look, opens /home, waits
// until every Home image is in (tiles, ring bubbles, background), then saves a jpeg. It also checks the layout from the
// DOM: every tile is inside the viewport, no two tiles overlap, the grid is centred (left gap = right gap ± 1 px), tiles
// have equal sizes, and the background image covers the whole viewport.
// "relayout" runs: 360×800 → 673×841 → 360×800 and 800×1280 → 1280×800 → 800×1280. On the first frame after each resize
// it checks, on the 2nd animation frame (the resize event lands in frame 1, React commits before frame 2), that a loaded
// background image covers the screen, so there is no flash, and that no tile is clipped. Frame 1 itself always has the
// loaded background on screen: the old image stays until the new one is in.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, OUT, ONLY] = [process.argv[2], process.argv[3], process.argv[4]];
fs.mkdirSync(OUT, { recursive: true });
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8203);
const base = 'http://localhost:8203';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const report = [];
const JEE_T = ['physics', 'chemistry', 'mathematics', 'english', 'lr', 'colleges'];
const NEET_T = ['botany', 'zoology', 'physics', 'chemistry', 'colleges', 'profile'];

async function open(page, { exam, look, portal = false }) {
  // portal: Match's JEE switch ON as in production (the catalog reply is rewritten in the browser only, as in l2_shots)
  if (portal) await page.route('**/api/match/v1/catalog', async (r) => {
    try { const res = await r.fetch(); const j = await res.json(); j.features = { ...(j.features || {}), portal: { JEE: true, NEET: false } }; await r.fulfill({ response: res, json: j }); } catch { /* closed */ }
  });
  await page.goto(base + '/manifest.json');
  await page.evaluate(([exam, look]) => {
    localStorage.setItem('witcards.guest_id', JSON.stringify('t103-' + Date.now() + Math.random()));
    localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify(look));
  }, [exam, look]);
  await page.goto(base + '/home', { waitUntil: 'commit' });
}
async function ready(page, tiles) {
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 90000 });
  await page.waitForFunction((tiles) => {
    const ok = (sel) => { const im = [...document.querySelectorAll(sel)]; return im.length > 0 && im.every((i) => i.complete && i.naturalWidth > 0); };
    return tiles.every((t) => ok(`[data-testid="home-tile-${t}-art"] img`)) && ok('[data-testid="home-backdrop-image"] img')
      && ok('[data-testid="story-ring-dream-bubble"] img');
  }, tiles, { timeout: 90000 });
}
// the layout checks, from the real DOM boxes
const layout = (page, tiles) => page.evaluate((tiles) => {
  const W = innerWidth, H = innerHeight;
  const r = tiles.map((t) => { const e = document.querySelector(`[data-testid="home-tile-${t}-card"]`); const b = e.getBoundingClientRect(); return { t, x: b.x, y: b.y, w: b.width, h: b.height }; });
  const fails = [];
  for (const a of r) if (a.x < -0.5 || a.x + a.w > W + 0.5) fails.push(`${a.t} outside x`);
  for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
    const a = r[i], b = r[j];
    if (a.x < b.x + b.w - 0.5 && b.x < a.x + a.w - 0.5 && a.y < b.y + b.h - 0.5 && b.y < a.y + a.h - 0.5) fails.push(`${a.t}/${b.t} overlap`);
  }
  if (new Set(r.map((a) => `${Math.round(a.w)}x${Math.round(a.h)}`)).size !== 1) fails.push('unequal tile sizes');
  const left = Math.min(...r.map((a) => a.x)), right = W - Math.max(...r.map((a) => a.x + a.w));
  if (Math.abs(left - right) > 1.5) fails.push(`grid off-centre ${left.toFixed(1)}/${right.toFixed(1)}`);
  const bg = document.querySelector('[data-testid="home-backdrop-image"] img');
  const bb = bg ? bg.getBoundingClientRect() : null;
  if (!bb || bb.x > 0.5 || bb.y > 0.5 || bb.right < W - 0.5 || bb.bottom < H - 0.5) fails.push('background does not cover');
  if (bg && getComputedStyle(bg).objectFit !== 'cover') fails.push('background not cover');
  const cols = new Set(r.map((a) => Math.round(a.y))).size;
  return { W, H, tile: `${Math.round(r[0].w)}×${Math.round(r[0].h)}`, rows: cols, gapL: Math.round(left), gapR: Math.round(right), fails };
}, tiles);

async function shot(name, w, h, exam, look, extra) {
  if (ONLY && !name.startsWith(ONLY)) return;
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: w < 600 ? 2 : 1 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
  await open(page, { exam, look });
  const tiles = exam === 'JEE' ? JEE_T : NEET_T;
  let lay = null;
  try { await ready(page, tiles); await page.waitForTimeout(900); lay = await layout(page, tiles); if (extra) await extra(page); }
  catch (e) { errors.push('ready: ' + String(e).split('\n')[0].slice(0, 200)); }
  await page.screenshot({ path: path.join(OUT, name + '.jpg'), type: 'jpeg', quality: 84 });
  report.push({ name, layout: lay, errors });
  await ctx.close();
}

const SIZES = [[412, 915], [360, 800], [673, 841], [884, 1104], [800, 1280], [1280, 800], [1024, 1366]];
for (const look of ['light', 'dark']) for (const exam of ['JEE', 'NEET']) for (const [w, h] of SIZES)
  await shot(`p103_${exam.toLowerCase()}_${look}_${w}x${h}`, w, h, exam, look);

// Stories-row close-ups (412 wide, 2×): the row itself, scrolled to its start and to its end
async function rowShots(exam, look, portal = false) {
  const name = `p103_stories_${exam.toLowerCase()}${portal ? '_portal' : ''}_${look}`;
  if (ONLY && !name.startsWith(ONLY)) return;
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 3 });
  const page = await ctx.newPage();
  const errors = [];
  await open(page, { exam, look, portal });
  try {
    await ready(page, exam === 'JEE' ? JEE_T : NEET_T);
    if (portal) await page.getByTestId('match-portal-physics-bubble').waitFor({ timeout: 60000 });
    const last = exam === 'JEE' ? 'story-ring-lr-bubble' : 'story-ring-jee-zoology-12-bubble';
    await page.waitForFunction(() => [...document.querySelectorAll('[data-testid="home-stories-row"] img')].every((i) => i.complete && i.naturalWidth > 0), null, { timeout: 60000 });
    await page.waitForTimeout(700);
    const row = page.getByTestId('home-stories-row');
    await row.screenshot({ path: path.join(OUT, name + '_start.jpg'), type: 'jpeg', quality: 88 });
    await page.evaluate(() => { const s = document.querySelector('[data-testid="home-stories-row"]'); s.scrollLeft = s.scrollWidth; });
    await page.waitForTimeout(900);
    await page.waitForFunction(() => [...document.querySelectorAll('[data-testid="home-stories-row"] img')].every((i) => i.complete && i.naturalWidth > 0), null, { timeout: 60000 });
    await row.screenshot({ path: path.join(OUT, name + '_end.jpg'), type: 'jpeg', quality: 88 });
    void last;
  } catch (e) { errors.push(String(e).split('\n')[0].slice(0, 200)); }
  report.push({ name, errors });
  await ctx.close();
}
for (const look of ['light', 'dark']) { for (const exam of ['JEE', 'NEET']) await rowShots(exam, look); await rowShots('JEE', look, true); }

// fold / unfold / rotate: the first frame after each resize
async function relayout(name, seq, exam = 'JEE', look = 'light') {
  if (ONLY && !name.startsWith(ONLY)) return;
  const ctx = await browser.newContext({ viewport: { width: seq[0][0], height: seq[0][1] } });
  const page = await ctx.newPage();
  const errors = [], frames = [];
  await open(page, { exam, look });
  const tiles = exam === 'JEE' ? JEE_T : NEET_T;
  try {
    await ready(page, tiles); await page.waitForTimeout(3500); // the other background variant warms in the cache
    for (const [w, h] of seq.slice(1)) {
      await page.setViewportSize({ width: w, height: h });
      const f = await page.evaluate(() => new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(() => {
        const bg = [...document.querySelectorAll('[data-testid="home-backdrop"] img')].filter((i) => i.complete && i.naturalWidth > 0 && getComputedStyle(i).opacity !== '0');
        const cover = bg.some((i) => { const b = i.getBoundingClientRect(); return b.x <= 0.5 && b.y <= 0.5 && b.right >= innerWidth - 0.5 && b.bottom >= innerHeight - 0.5; });
        const clipped = [...document.querySelectorAll('[data-testid$="-card"][data-testid^="home-tile-"]')].filter((e) => { const b = e.getBoundingClientRect(); return b.x < -0.5 || b.right > innerWidth + 0.5; }).length;
        res({ size: `${innerWidth}x${innerHeight}`, bgLoadedAndCovering: cover, clippedTiles: clipped });
      }))));
      await page.waitForTimeout(600);
      f.after = await layout(page, tiles);
      frames.push(f);
      await page.screenshot({ path: path.join(OUT, `${name}_${w}x${h}.jpg`), type: 'jpeg', quality: 70 });
    }
  } catch (e) { errors.push(String(e).split('\n')[0].slice(0, 200)); }
  report.push({ name, frames, errors });
  await ctx.close();
}
await relayout('p103_fold', [[360, 800], [673, 841], [360, 800]]);
await relayout('p103_rotate', [[800, 1280], [1280, 800], [800, 1280]]);
await relayout('p103_rotate_dark', [[1024, 1366], [1366, 1024], [1024, 1366]], 'NEET', 'dark');

fs.writeFileSync(path.join(OUT, 'p103_shots.json'), JSON.stringify(report, null, 1));
const bad = report.filter((r) => r.errors.length || (r.layout && r.layout.fails.length) || (r.frames || []).some((f) => !f.bgLoadedAndCovering || f.clippedTiles || f.after.fails.length));
console.log(`shots ${report.length}, with problems ${bad.length}`);
for (const b of bad) console.log(JSON.stringify(b).slice(0, 400));
await browser.close(); srv.close();
