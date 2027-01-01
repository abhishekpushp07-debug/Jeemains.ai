// Phase 141: the 12-screen pixel review (+ Home / Wit Cards at the unfolded Fold7 width), light and dark, on an exported
// web build served locally with /api proxied to the preview backend on :8001 (read-only use; guest session).
// Usage: node shots141.mjs <export dir> <label> [only=home,viewer,...]
//   -> /app/memory/product/phase141/shots/<label>/<scheme>_<w>_<screen>.png  and  <label>/report.json (contrast + layers)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL, ONLY = ''] = process.argv.slice(2); const PORT = Number(process.env.PORT || 8235), API_PORT = Number(process.env.API_PORT || 8001);
const OUT = `/app/memory/product/phase143/shots/${LABEL}`; fs.mkdirSync(OUT, { recursive: true });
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
// Phase 143: chooser (NEET, "N top facts"), Botany / Zoology (Key formulas) / p-Block fact pages, Laws of Motion, the Play bar
const BIG = 'jee-math-12-application-of-derivatives', BOT = 'neet-bio-11-plant-kingdom';
const endOf = async (p) => { await p.evaluate(() => { const el = document.querySelector('[data-testid^="formula-list-"]'); const sc = el && (el.scrollHeight > el.clientHeight ? el : el.querySelector('div')); if (sc) sc.scrollTop = 1e7; }); await p.waitForTimeout(1500); };
const SCREENS = [
  ['chooser', '/formula', '[data-testid^="formula-chooser-chapter-"]', async (p) => { await tap(p, sel('formula-chooser-tab-botany')); await p.waitForTimeout(1500); }, 'NEET'],
  ['botany', `/formula/${BOT}`, '[data-testid^="formula-item-"]', null, 'NEET'],
  ['zoology-key', '/formula/neet-bio-12-evolution', '[data-testid^="formula-item-"]', null, 'NEET'],
  ['pblock', '/formula/jee-chem-12-p-block-elements', '[data-testid^="formula-item-"]'],
  ['lom', `/formula/${CH}`, '[data-testid^="formula-item-"]'],
  ['play-end', '/formula/neet-bio-12-evolution', '[data-testid^="formula-item-"]', endOf, 'NEET'],
  ['hr', '/formula/neet-bio-12-human-reproduction', '[data-testid^="formula-item-"]', null, 'NEET'],
  ['cc', '/formula/neet-chem-12-coordination-compounds', '[data-testid^="formula-item-"]', null, 'NEET'],
  ['ak', '/formula/neet-bio-11-animal-kingdom', '[data-testid^="formula-item-"]', null, 'NEET'],
  ['bfac', '/formula/neet-bio-11-body-fluids-and-circulation', '[data-testid^="formula-item-"]', null, 'NEET'],
  ['bfac-fastscroll', '/formula/neet-bio-11-body-fluids-and-circulation', '[data-testid^="formula-item-"]', endOf, 'NEET'],
  ['jee-periodicity', '/formula/jee-chem-11-classification-of-elements-and-periodicity-in-properties', '[data-testid^="formula-item-"]', null, 'JEE'],
];
const FOLD = ['chooser', 'botany', 'zoology-key', 'pblock', 'lom', 'play-end'];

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
for (const scheme of ['light', 'dark']) for (const [name, route, ready, after, exam = 'JEE'] of SCREENS) for (const w of [390, ...(FOLD.includes(name) ? [760] : [])]) {
  if (only && !only.includes(name)) continue;
  const ctx = await browser.newContext({ viewport: { width: w, height: w > 500 ? 900 : 844 }, colorScheme: scheme, serviceWorkers: 'block', reducedMotion: 'reduce' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(([s, exam]) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p143shot' + Math.random().toString(36).slice(2, 10))); localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); localStorage.setItem('witcards.look', JSON.stringify(s)); }, [scheme, exam]); await p0.close();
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
// Q-14203 / Q-14204: the largest chapter, 5 opens from the chooser (tap -> first formula image visible), then a full scroll
const timing = {};
for (const [exam, tabId, chap, first] of [['NEET', 'chemistry', 'neet-chem-12-the-d-and-f-block-elements', '[data-testid^="formula-item-"]'], ['JEE', 'maths', BIG, '[data-testid^="formula-item-"] [data-testid="witcard-formula"]']]) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'light', serviceWorkers: 'block' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate((ex) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p143time' + Math.random().toString(36).slice(2, 10))); localStorage.setItem('witcards.exam', JSON.stringify(ex)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }, exam); await p0.close();
  const p = await ctx.newPage(); const ms = [];
  for (let k = 0; k < 5; k++) {
    await p.goto(B + '/formula'); await has(p, sel(`formula-chooser-tab-${tabId}`), 45000); await tap(p, sel(`formula-chooser-tab-${tabId}`)); await has(p, sel(`formula-chooser-chapter-${chap}`), 20000);
    await p.waitForTimeout(600);
    const t0 = await p.evaluate(() => performance.now());
    await p.locator(sel(`formula-chooser-chapter-${chap}`)).first().click();
    await p.locator(first).first().waitFor({ state: 'visible', timeout: 15000 });
    ms.push(Math.round((await p.evaluate(() => performance.now())) - t0));
  }
  timing[chap] = ms; await ctx.close();
}
fs.writeFileSync(`${OUT}/timing.json`, JSON.stringify(timing, null, 1)); console.log('timing', JSON.stringify(timing));


// JRN-14210: the cards API fails -> "Load nahi hua" + Retry, then Retry loads; JRN-14205: open a card, back = same section + scroll
const journeys = {};
{
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, colorScheme: 'light', serviceWorkers: 'block' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p142jrn' + Math.random().toString(36).slice(2, 10))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }); await p0.close();
  const p = await ctx.newPage();
  await p.route('**/api/formula/chapter/**', (r) => r.abort());
  await p.goto(`${B}/formula/${CH}`);
  journeys.error_shown = await has(p, sel('formula-error-text'), 30000);
  journeys.error_text = journeys.error_shown ? await p.locator(sel('formula-error-text')).first().innerText() : null;
  await p.screenshot({ path: `${OUT}/light_390_error.png` });
  await p.unroute('**/api/formula/chapter/**');
  await tap(p, sel('formula-retry'));
  journeys.retry_loads = await has(p, '[data-testid^="formula-item-"]', 20000);
  // back keeps the section and scroll position
  await tap(p, sel('formula-tab-facts')); await p.waitForTimeout(800);
  await tap(p, sel('formula-tab-formulas')); await p.waitForTimeout(800);
  const scroller = () => p.evaluate(() => { const el = document.querySelector('[data-testid="formula-list-formulas"]'); const sc = el && (el.scrollHeight > el.clientHeight ? el : el.querySelector('div')); return sc; });
  await p.evaluate(() => { const el = document.querySelector('[data-testid="formula-list-formulas"]'); const sc = el.scrollHeight > el.clientHeight ? el : el.querySelector('div'); sc.scrollTop = 2400; });
  await p.waitForTimeout(800);
  const before = await p.evaluate(() => { const el = document.querySelector('[data-testid="formula-list-formulas"]'); const sc = el.scrollHeight > el.clientHeight ? el : el.querySelector('div'); return sc.scrollTop; });
  const vis = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="formula-item-"]')].find((e) => { const r = e.getBoundingClientRect(); return r.top > 120 && r.bottom < innerHeight - 40 && !e.getAttribute('data-testid').match(/-(title|gist|asked|beyond)$/); })?.getAttribute('data-testid'));
  journeys.opened = vis;
  await p.locator(sel(vis)).first().click();
  journeys.card_opened = await p.waitForURL(/\/cards\//, { timeout: 20000 }).then(() => true).catch(() => false);
  journeys.card_url = p.url();
  journeys.card_view = await has(p, '[data-testid="witcard-count"]', 20000);
  journeys.card_shown = journeys.card_view ? await p.locator('[data-testid="witcard-count"]').first().innerText() : null;
  await p.screenshot({ path: `${OUT}/light_390_card.png` });
  await p.waitForTimeout(1200); await p.goBack(); await p.waitForTimeout(1500);
  journeys.back_on_formulas = await has(p, sel('formula-list-formulas'), 10000);
  journeys.scroll_before = before;
  journeys.scroll_after = await p.evaluate(() => { const el = document.querySelector('[data-testid="formula-list-formulas"]'); if (!el) return null; const sc = el.scrollHeight > el.clientHeight ? el : el.querySelector('div'); return sc.scrollTop; });
  void scroller;
  await ctx.close();
}
fs.writeFileSync(`${OUT}/journeys.json`, JSON.stringify(journeys, null, 1)); console.log('journeys', JSON.stringify(journeys));
await browser.close(); srv.close(); console.log('done', LABEL);
