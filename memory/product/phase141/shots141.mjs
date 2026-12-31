// Phase 141: the 12-screen pixel review (+ Home / Wit Cards at the unfolded Fold7 width), light and dark, on an exported
// web build served locally with /api proxied to the preview backend on :8001 (read-only use; guest session).
// Usage: node shots141.mjs <export dir> <label> [only=home,viewer,...]
//   -> /app/memory/product/phase141/shots/<label>/<scheme>_<w>_<screen>.png  and  <label>/report.json (contrast + layers)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL, ONLY = ''] = process.argv.slice(2); const PORT = Number(process.env.PORT || 8235), API_PORT = Number(process.env.API_PORT || 8001);
const OUT = `/app/memory/product/phase141/shots/${LABEL}`; fs.mkdirSync(OUT, { recursive: true });
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.css': 'text/css' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const CH = 'jee-phy-11-laws-of-motion', MCH = 'jee-phy-11-units-and-measurement';
const sel = (id) => `[data-testid="${id}"]`;
const has = async (p, s, t = 20000) => p.locator(s).first().waitFor({ state: 'visible', timeout: t }).then(() => true).catch(() => false);
const tap = async (p, s, t = 15000) => { if (!(await has(p, s, t))) return false; await p.locator(s).first().click({ force: true }).catch(() => undefined); return true; };

// Match: the red Select chapter -> the sheet -> one chapter -> Done (Phase 138 flow)
const skipCoach = async (p) => { const k = p.getByText('Skip', { exact: true }); if (await k.count()) await k.first().click({ force: true }).catch(() => undefined); await p.waitForTimeout(500); };
const pickMatch = async (p) => { await tap(p, sel('match-select-chapter'), 20000); await p.waitForTimeout(900); await tap(p, `[data-testid$="-chapter-${MCH}"]`, 15000); await p.waitForTimeout(400); await tap(p, sel('match-chooser-done'), 8000); await p.waitForTimeout(900); };
// [name, route, ready selector, after(page) -> extra steps]
const SCREENS = [
  ['home', '/home', sel('home-tile-physics')],
  ['viewer', `/stories/jee-physics-11?chapter=${CH}`, sel('story-slide'), async (p) => { // a slide with a figure (formula / face) if one is near
    for (let k = 0; k < 14; k++) { if (await p.locator('[data-testid="story-slide-formula"],[data-testid="story-slide-face"]').count()) break; await p.keyboard.press('ArrowRight'); await p.waitForTimeout(500); } }],
  ['chooser', '/stories/jee-physics-11', sel('story-chooser-screen'), async (p) => { await p.waitForTimeout(4000); }],
  ['match', '/match', sel('match-setup')],
  ['board', '/match', sel('match-setup'), async (p) => { await pickMatch(p); await tap(p, sel('match-play')); await has(p, sel('match-board'), 30000); await p.waitForTimeout(1500); await skipCoach(p); }],
  ['result', '/match', sel('match-setup'), async (p) => { await pickMatch(p); await tap(p, sel('match-play')); await has(p, sel('match-board'), 30000); await p.waitForTimeout(1500); await skipCoach(p); await tap(p, sel('match-dev-autosolve')); if (!(await has(p, sel('match-results'), 90000))) console.error('no results'); await p.waitForTimeout(2500); }],
  ['rf-question', `/chapter/${CH}`, sel('chapter-rapid-fire'), async (p) => { await p.waitForTimeout(1500); await tap(p, sel('chapter-rapid-fire')); await has(p, sel('rf-option-0'), 30000); }],
  ['rf-result', `/chapter/${CH}`, sel('chapter-rapid-fire'), async (p) => { await p.waitForTimeout(1500); await tap(p, sel('chapter-rapid-fire')); await has(p, sel('rf-option-0'), 30000);
    for (let k = 0; k < 40; k++) { if (await p.locator(sel('rf-summary')).count()) break; if (await p.locator(sel('rf-option-0')).count()) { await tap(p, sel('rf-option-0'), 3000); await p.waitForTimeout(400); }
      const nx = p.locator(sel('rf-next-button')); if (await nx.count()) { await p.waitForFunction(() => { const b = document.querySelector('[data-testid="rf-next-button"]'); return !b || b.getAttribute('aria-disabled') !== 'true'; }, null, { timeout: 8000 }).catch(() => undefined); await nx.first().click({ force: true }).catch(() => undefined); await p.waitForTimeout(700); } }
    await has(p, sel('rf-summary'), 15000); await p.waitForTimeout(1500); }],
  ['rank', '/rank', '[data-testid$="-top-buttons"]'],
  ['colleges', '/colleges', '[data-testid^="colleges-row-"]'],
  ['story', `/chapter-stories/${CH}`, '[data-testid^="chapter-story"]'],
  ['account', '/me', sel('me-screen')],
  ['sheet', `/chapter/${CH}`, sel('chapter-rapid-fire'), async (p) => { await p.waitForTimeout(1500); await tap(p, sel('chapter-rapid-fire')); await has(p, sel('rf-option-0'), 30000); await tap(p, sel('rf-exit-button')); await has(p, sel('rf-exit-sheet'), 8000); await p.waitForTimeout(700); }],
];
const FOLD = ['home', 'viewer'];

// contrast: every visible text node's colour against the colour painted under its centre (screenshot pixel), WCAG 2
const auditJs = () => {
  const lum = (r, g, b) => { const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }; return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b); };
  const parse = (c) => { const m = /rgba?\(([^)]+)\)/.exec(c); if (!m) return null; const a = m[1].split(',').map((x) => parseFloat(x)); return { r: a[0], g: a[1], b: a[2], a: a[3] ?? 1 }; };
  const out = [];
  for (const el of document.querySelectorAll('div[dir], span, div')) {
    if (!el.childNodes.length || ![...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())) continue;
    const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) continue;
    let vis = true; for (let n = el; n && n !== document.body; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || Number(s.opacity) < 0.6) { vis = false; break; } } if (!vis) continue;
    const cx = Math.min(Math.max(r.left + 1, 0), innerWidth - 1), cy = Math.min(Math.max(r.top + r.height / 2, 0), innerHeight - 1);
    const hit = document.elementFromPoint(r.left + Math.min(r.width / 2, 8), cy); if (hit && hit !== el && !el.contains(hit) && !hit.contains(el)) continue; // covered
    const cs = getComputedStyle(el); const fg = parse(cs.color); if (!fg) continue;
    out.push({ t: el.textContent.trim().slice(0, 40), id: el.closest('[data-testid]')?.getAttribute('data-testid') ?? '', fg, size: parseFloat(cs.fontSize), weight: Number(cs.fontWeight) || (/(600|700|bold)/.test(cs.fontFamily) ? 700 : 400), x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height), cx: Math.round(cx), cy: Math.round(cy) });
  }
  return out;
};

const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const report = [];
const only = ONLY ? ONLY.split(',') : null;
for (const scheme of ['light', 'dark']) for (const [name, route, ready, after] of SCREENS) for (const w of [390, ...(FOLD.includes(name) ? [760] : [])]) {
  if (only && !only.includes(name)) continue;
  const ctx = await browser.newContext({ viewport: { width: w, height: w > 500 ? 900 : 844 }, colorScheme: scheme, serviceWorkers: 'block', reducedMotion: 'reduce' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate((s) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p141shot' + Math.random().toString(36).slice(2, 10))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); localStorage.setItem('witcards.look', JSON.stringify(s)); }, scheme); await p0.close();
  const p = await ctx.newPage(); const file = `${OUT}/${scheme}_${w}_${name}.png`;
  try {
    await p.goto(B + route); const ok = await has(p, ready, 45000); if (!ok) console.error(name, scheme, w, 'not ready', ready);
    await p.waitForTimeout(2500); if (after) await after(p); await p.waitForTimeout(1800);
    await p.addStyleTag({ content: '*{caret-color:transparent!important}' });
    await p.screenshot({ path: file });
    const texts = await p.evaluate(auditJs);
    report.push({ scheme, w, name, file, texts });
    console.log('shot', scheme, w, name, texts.length);
  } catch (e) { console.error('fail', scheme, w, name, String(e).slice(0, 200)); }
  await ctx.close();
}
fs.writeFileSync(`${OUT}/texts.json`, JSON.stringify(report));
await browser.close(); srv.close(); console.log('done', LABEL);
