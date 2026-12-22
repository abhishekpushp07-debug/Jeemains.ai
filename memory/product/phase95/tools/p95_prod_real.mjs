// Phase 95 part 2: the PRODUCTION web export against the REAL backend (no interception): the server flag is OFF there,
// and the dev override is compiled out, so this is the shipped "flag off" behaviour (JRN-9503 / JRN-9505 off / JRN-9511).
import { createRequire } from 'module';
import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const ROOT = '/root/p95/ex', PORT = 8096, B = `http://127.0.0.1:${PORT}`;
const types = { '.js': 'application/javascript', '.html': 'text/html', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.json': 'application/json' };
const srv = http.createServer((q, r) => { let f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(ROOT, 'index.html'); r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(PORT);
const b = await chromium.launch(); const out = {};
const ids = (p, re) => p.evaluate((re) => [...document.querySelectorAll('[data-testid]')].map((e) => e.dataset.testid).filter((t) => new RegExp(re).test(t)), re);
for (const exam of ['JEE', 'NEET']) {
  const c = await b.newContext({ viewport: { width: 390, height: 844 } });
  await c.addInitScript((exam) => { localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('match.portal.dev', 'true'); }, exam); // the override must do nothing in production
  const p = await c.newPage(); const errs = []; p.on('pageerror', (e) => errs.push(String(e).slice(0, 160)));
  let flag = null; p.on('response', async (r) => { if (r.url().includes('/api/match/v1/catalog')) flag = (await r.json().catch(() => null))?.features?.portal ?? 'missing'; });
  await p.goto(`${B}/home`); await p.getByTestId('home-stories-row').waitFor({ timeout: 60000 }); await p.waitForTimeout(4000);
  const r = { serverFlag: flag, portals: (await ids(p, '^match-portal-[a-z]+$')).length, storyRings: (await ids(p, '^story-ring-(jee|neet)-[a-z]+-1[12]$')).length, dream: (await ids(p, '^story-ring-dream$')).length };
  for (const [k, u] of [['match', '/match'], ['deepLink', '/match?subject=chemistry&chapter=jee-chem-11-redox-reactions'], ['play', '/match/play?chapter_ids=jee-phy-11-laws-of-motion&level=1'], ['lab', '/match-lab']]) {
    await p.goto(`${B}${u}`); await p.waitForTimeout(5000); r[k] = new URL(p.url()).pathname + (await p.getByTestId('match-setup').count() ? ' (setup!)' : '') + (await p.getByTestId('match-board').count() ? ' (board!)' : '');
  }
  r.pageErrors = errs; out[exam] = r; console.log(exam, JSON.stringify(r)); await c.close();
}
fs.writeFileSync('/app/memory/product/phase95/check_p2_prod_real.json', JSON.stringify(out, null, 1));
await b.close(); srv.close();
