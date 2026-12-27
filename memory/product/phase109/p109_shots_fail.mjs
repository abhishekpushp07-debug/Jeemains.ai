// Phase 109 audit: every reachable route, (1) normal: placeholder/debug text + tap targets < 44 px,
// (2) API failures injected: error card / cached content within 8 s, never blank or an endless spinner.
// node p109_audit.mjs <export-dir> <out.json> [mode=all|normal|fail]
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, OUT, MODE = 'fail'] = process.argv.slice(2); const ONLY = (process.env.ROUTES || '').split(',').filter(Boolean);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f + '.html') ? f + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8215);
const ROUTES = ['/home', '/quiz', '/rank', '/battles', '/mission', '/me', '/subject/physics', '/chapter/jee-phy-11-laws-of-motion', '/chapter-stories/jee-phy-11-laws-of-motion',
  '/cards/important', '/favourites/physics', '/formula', '/stories/jee-physics-11', '/colleges', '/colleges/iit-bhu-varanasi', '/colleges/compare', '/match', '/match/boards', '/match/cups',
  '/match/gangwar', '/match/play', '/rapid/daily', '/rapid/revision', '/rapid/vault', '/rapid/squads', '/rapid/cup', '/rapid/cup/night', '/rapid/player/me', '/rapid/gang/new', '/rapid/join-gang',
  '/rapid/challenge', '/rapid/watch', '/entry', '/choose', '/privacy', '/terms', '/forgot-pin', '/owner-speed'];
const BAD = /lorem|ipsum|\bTODO\b|\bTBD\b|\bFIXME\b|\bdebug\b|placeholder|undefined|\bNaN\b|\[object|null\b|xxx/i;
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const out = { normal: {}, fail: {} };
async function ctxFor(fail) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce' });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8215/manifest.json');
  await p.evaluate(() => { localStorage.setItem('witcards.exam', JSON.stringify('JEE')); });
  if (fail) await p.route('**/api/**', (r) => r.abort());
  return [ctx, p];
}
for (const fail of MODE === 'all' ? [false, true] : [MODE === 'fail']) {
  const [ctx, p] = await ctxFor(fail);
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 120)));
  for (const r of (ONLY.length ? ONLY : ROUTES)) {
    errs.length = 0;
    try { await p.goto('http://localhost:8215' + r, { timeout: 30000 }); } catch {}
    await p.waitForTimeout(fail ? 8000 : 6000);
    const info = await p.evaluate(() => {
      const root = document.querySelector('#root'); const text = (root?.innerText || '').trim();
      const vis = (e) => { const s = getComputedStyle(e); const b = e.getBoundingClientRect(); return s.visibility !== 'hidden' && s.display !== 'none' && b.width > 0 && b.height > 0 && b.bottom > 0 && b.top < innerHeight && Number(s.opacity) > 0.05; };
      const small = [...document.querySelectorAll('[role="button"],[role="link"],[role="tab"],[role="switch"],[role="checkbox"],[role="radio"],a,button,input')].filter(vis).map((e) => {
        const b = e.getBoundingClientRect(); return { id: e.getAttribute('data-testid') || e.getAttribute('aria-label') || e.tagName, w: Math.round(b.width), h: Math.round(b.height) };
      }).filter((x) => x.w < 44 || x.h < 44);
      const spin = [...document.querySelectorAll('[role="progressbar"]')].filter(vis).length;
      return { path: location.pathname, len: text.length, text: text.slice(0, 4000), small, spin, retry: /Retry|Dobara|Phir try|try karo|nahi mil/i.test(text) };
    });
    await p.screenshot({ path: `${OUT}/${(fail ? 'fail' : 'ok')}${r.replace(/\//g, '_')}.png` });
    const bad = (info.text.match(new RegExp(BAD.source, 'gi')) || []);
    const row = { path: info.path, len: info.len, spin: info.spin, retry: info.retry, bad: [...new Set(bad)], small: info.small.slice(0, 12), errs: [...errs] };
    if (!fail) out.normal[r] = row; else out.fail[r] = { ...row, small: undefined, blank: info.len < 30, stuck: info.spin > 0 && !info.retry };
    console.log(fail ? 'FAIL-API' : 'NORMAL', r, '->', info.path, 'len', info.len, 'spin', info.spin, 'retry', info.retry, 'bad', row.bad.join('|'), 'small', info.small.length, errs.length ? 'ERR ' + errs[0] : '');
  }
  await ctx.close();
}
fs.writeFileSync(OUT + '/audit.json', JSON.stringify(out, null, 1)); await b.close(); srv.close();
