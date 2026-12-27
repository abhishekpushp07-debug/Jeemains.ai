// Phase 113 (REQ-11304): no "New" / level / Soon / count badge may cover a name, pill or tab label anywhere in Match.
// For every badge element on Home (the Match bubble) and Match setup (tabs, chapter rows, history), every text box of
// every OTHER element is checked against the badge's box (Range.getClientRects, so the glyphs, not the containers).
// node p113_badges.mjs <export-dir> <out-dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, OUT] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f.replace(/\/$/, '') + '.html') ? f.replace(/\/$/, '') + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8216);
fs.mkdirSync(OUT, { recursive: true });
const AUDIT = () => {
  const BAD = '[data-testid$="-badge"],[data-testid$="-count"],[data-testid*="-check"]';
  // layers: the scrolling page vs what floats above it (the Play dock, sheets). A badge scrolled under the dock is covered BY
  // the dock (not a badge covering a label), so a badge is checked only where it is on screen, against labels of its own layer.
  const layer = (el) => (el.closest('[data-testid="match-scroll"]') ? 'scroll' : 'top');
  const onScreen = (e) => { const r = e.getBoundingClientRect(); const t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!t && layer(t) === layer(e); };
  const badges = [...document.querySelectorAll(BAD)].filter((e) => { const r = e.getBoundingClientRect(); return e.dataset.testid !== 'match-count' && r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden' && onScreen(e); });
  const texts = []; const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    if (!n.textContent.trim()) continue;
    const r = document.createRange(); r.selectNodeContents(n);
    for (const b of r.getClientRects()) if (b.width > 1 && b.height > 1) texts.push({ n, b });
  }
  const hits = [];
  for (const e of badges) {
    const a = e.getBoundingClientRect();
    for (const { n, b } of texts) {
      if (e.contains(n) || layer(n.parentElement) !== layer(e)) continue;
      const host = n.parentElement.closest('[data-testid]');
      if (host && (host.contains(e) && host !== document.body) && host.closest(BAD)) continue;
      const x = Math.min(a.right, b.right) - Math.max(a.left, b.left), y = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (x > 0.5 && y > 0.5) hits.push({ badge: e.dataset.testid, text: n.textContent.trim().slice(0, 40), owner: host?.dataset.testid ?? null, px: Math.round(x * y) });
    }
  }
  return { badges: badges.length, texts: texts.length, hits };
};
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
let total = 0, checked = 0;
for (const width of [320, 360, 412]) for (const look of ['light', 'dark']) {
  const ctx = await b.newContext({ viewport: { width, height: 900 }, reducedMotion: 'reduce', colorScheme: look }); const p = await ctx.newPage();
  await p.goto('http://localhost:8216/manifest.json'); await p.evaluate(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('match.guide.v1', 'true'); });
  await p.goto('http://localhost:8216/home'); await p.waitForSelector('[data-testid="match-bubble"]', { timeout: 30000 }); await p.waitForTimeout(2500);
  const home = await p.evaluate(AUDIT);
  await p.goto('http://localhost:8216/match'); await p.waitForSelector('[data-testid^="match-chapter-"]', { timeout: 30000 }); await p.waitForTimeout(2500);
  const rows = await p.$$('[data-testid^="match-chapter-"]:not([data-testid$="-badge"])'); for (const r of rows.slice(0, 3)) await r.click(); await p.waitForTimeout(600); // count badges on the tabs
  const setup = await p.evaluate(AUDIT);
  for (const t of ['chemistry', 'maths']) { const el = await p.$(`[data-testid="match-subject-${t}"]`); if (el) { await el.click(); await p.waitForTimeout(700); } }
  const setup2 = await p.evaluate(AUDIT);
  if (width === 360) await p.screenshot({ path: `${OUT}/match_setup_badges_${look}.png` });
  for (const [k, r] of Object.entries({ home, setup, setup2 })) { total += r.hits.length; checked += r.badges; if (r.hits.length) console.log(width, look, k, JSON.stringify(r.hits.slice(0, 6))); }
  console.log(width, look, 'badges', home.badges, setup.badges, setup2.badges, 'overlaps', home.hits.length + setup.hits.length + setup2.hits.length);
  await ctx.close();
}
console.log('TOTAL badge checks', checked, 'overlaps', total);
await b.close(); srv.close();
