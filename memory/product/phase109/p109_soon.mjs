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
for (const exam of ['JEE', 'NEET']) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce' }); const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(e.message.slice(0, 100)));
  await p.goto('http://localhost:8215/manifest.json'); await p.evaluate((e) => localStorage.setItem('witcards.exam', JSON.stringify(e)), exam);
  await p.goto('http://localhost:8215/home'); await p.waitForTimeout(8000);
  const soon = await p.evaluate(() => [...document.querySelectorAll('[data-testid]')].filter((e) => /\bSoon\b/.test(e.innerText || '') && (e.getAttribute('role') === 'button' || e.getAttribute('role') === 'link' || e.tabIndex >= 0)).map((e) => e.dataset.testid).filter((t, i, a) => a.indexOf(t) === i));
  console.log(exam, 'soon items', soon.length, soon.join(' '));
  for (const id of soon.slice(0, 10)) {
    await p.goto('http://localhost:8215/home'); await p.waitForTimeout(4000);
    const el = p.getByTestId(id).first();
    try { await el.scrollIntoViewIfNeeded({ timeout: 3000 }); await el.click({ timeout: 3000 }); } catch (e) { console.log('  ', id, 'click failed'); continue; }
    await p.waitForTimeout(1500);
    const r = await p.evaluate(() => ({ path: location.pathname, note: [...document.querySelectorAll('[role="alert"],[aria-live],[data-testid*="note"],[data-testid*="toast"],[data-testid*="soon"]')].map((e) => (e.innerText || '').trim()).filter(Boolean).slice(0, 2) }));
    await p.screenshot({ path: `${OUT}/soon_${exam}_${id}.png` });
    console.log('  ', id, '->', r.path, JSON.stringify(r.note).slice(0, 160));
  }
  if (exam === 'JEE') {
    await p.goto('http://localhost:8215/me'); await p.waitForTimeout(4000); await p.mouse.wheel(0, 2000); await p.waitForTimeout(800);
    await p.screenshot({ path: `${OUT}/me_bottom_light.png` });
  }
  console.log(exam, 'page errors', errs.length, errs[0] || '');
  await ctx.close();
}
await b.close(); srv.close();
