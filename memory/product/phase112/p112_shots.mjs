// Phase 109 (REQ-10905 + shots): every "Soon" item on Home (JEE and NEET), tapped: where it goes and what it says.
// Also takes the Me screen and the Colleges shots. node p109_soon.mjs <export-dir> <out-dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, OUT] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f + '.html') ? f + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8215);
fs.mkdirSync(OUT, { recursive: true });
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
for (const look of ['light', 'dark']) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce', colorScheme: look }); const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await p.goto('http://localhost:8215/manifest.json');
  await p.evaluate(() => { localStorage.setItem('witcards.exam', JSON.stringify('NEET')); localStorage.setItem('rank.neet.v1', JSON.stringify(JSON.stringify({ rank: '3500', category: 'Open', pwd: false, course: 'MBBS', state: '' }))); });
  await p.goto('http://localhost:8215/rank'); await p.waitForTimeout(12000);
  const sec = p.getByTestId('neet-state-section'); await sec.scrollIntoViewIfNeeded(); await p.waitForTimeout(800);
  const t0 = Date.now(); await p.getByTestId('neet-state-MH').click(); await p.getByTestId('neet-state-label').waitFor({ timeout: 10000 }); const ms = Date.now() - t0;
  await p.waitForTimeout(600); await sec.screenshot({ path: `${OUT}/rank_state_mh_${look}.png` });
  const rows = await p.locator('[data-testid^="neet-state-row-"]').count();
  await p.getByTestId('neet-state-UP').click(); await p.getByTestId('neet-state-not-published').waitFor({ timeout: 10000 }); await p.waitForTimeout(400);
  await sec.screenshot({ path: `${OUT}/rank_state_up_${look}.png` });
  await p.goto('http://localhost:8215/colleges/seth-gs-medical-college-and-kem-hospital-mumbai'); await p.waitForTimeout(9000);
  const card = p.getByTestId('college-state-quota'); let has = await card.count();
  if (has) { await card.scrollIntoViewIfNeeded(); await p.waitForTimeout(500); await p.screenshot({ path: `${OUT}/college_state_${look}.png` }); }
  const vals = await p.evaluate(() => [...document.querySelectorAll('[data-testid^="college-state-close-"]')].map((e) => e.getAttribute('data-testid').replace('college-state-close-', '') + '=' + e.innerText));
  console.log(look, vals.join(' '));
  console.log(look, 'state view open ms (4x CPU, click -> label)', ms, 'rows', rows, 'college card', has);
  await ctx.close();
}
await b.close(); srv.close();
