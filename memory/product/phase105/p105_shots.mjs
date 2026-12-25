// Phase 105 shots (412×915, light + dark) of the production web export after the S2 pockets, plus the low-end tier and
// the warm start with the server unreachable. Usage: node p105_shots.mjs <export dir> (served on :8215 with /api proxied).
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2] || '/tmp/p105/web_a3';
const OUT = '/app/memory/product/phase105/shots'; fs.mkdirSync(OUT, { recursive: true });
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.end(fs.readFileSync(f));
}).listen(8215);
const BASE = 'http://localhost:8215';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
async function open(exam, look, low = false) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 } });
  if (low) await ctx.addInitScript(() => { Object.defineProperty(navigator, 'deviceMemory', { get: () => 2 }); });
  const page = await ctx.newPage();
  await page.goto(`${BASE}/manifest.json`);
  await page.evaluate(([e, l]) => {
    localStorage.setItem('witcards.guest_id', JSON.stringify('p105shot-' + Date.now() + Math.random()));
    localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.look', JSON.stringify(l)); localStorage.setItem('witcards.onboarded', JSON.stringify(true));
  }, [exam, look]);
  return { ctx, page };
}
const shot = (page, name) => page.screenshot({ path: `${OUT}/${name}.jpg`, type: 'jpeg', quality: 70 });
const wait = (page, id) => page.getByTestId(id).first().waitFor({ timeout: 90000 });
const n = [];
for (const look of ['light', 'dark']) {
  const { ctx, page } = await open('JEE', look);
  const go = async (url, id, name, settle = 3500) => { try { await page.goto(`${BASE}${url}`); await wait(page, id); await page.waitForTimeout(settle); await shot(page, name); n.push(name); } catch (e) { console.log('FAIL', name, String(e).slice(0, 120)); } };
  await go('/home', 'home-tile-physics', `p105_home_${look}`, 6000);
  await go('/colleges', 'colleges-list', `p105_colleges_${look}`);
  await go('/subject/physics', 'subject-totals', `p105_subject_physics_${look}`);
  await go('/match', 'match-setup', `p105_match_${look}`);
  await go('/quiz', 'rapid-fire-home', `p105_quiz_${look}`);
  await go('/rank', 'tab-rank', `p105_rank_${look}`);
  await go('/formula', 'formula-list', `p105_formula_${look}`);
  await ctx.close();
}
{ const { ctx, page } = await open('JEE', 'light', true);
  await page.goto(`${BASE}/home`); await wait(page, 'home-tile-physics'); await page.waitForTimeout(6000); await shot(page, 'p105_home_lowend_light'); n.push('p105_home_lowend_light'); await ctx.close(); }
{ const { ctx, page } = await open('NEET', 'dark');
  await page.goto(`${BASE}/home`); await wait(page, 'home-tile-physics').catch(() => undefined); await page.waitForTimeout(6000); await shot(page, 'p105_home_neet_dark'); n.push('p105_home_neet_dark'); await ctx.close(); }
console.log('SHOTS', n.length, n.join(' '));
await browser.close(); srv.close();
