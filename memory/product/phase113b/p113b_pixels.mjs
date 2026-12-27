// Phase 113b: pixel compare of two web exports (before / after), one headless browser, niced by the caller.
// Each screen: 412x915, reduced motion, light + dark, settled 9 s; PNGs + per-screen differing-pixel counts (PIL in the caller).
// node p113b_pixels.mjs <dirA> <dirB> <out>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [A, B, OUT] = process.argv.slice(2);
const serve = (DIR, port) => http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => res.end()); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { f = fs.existsSync(f.replace(/\/$/, '') + '.html') ? f.replace(/\/$/, '') + '.html' : path.join(DIR, 'index.html'); }
  const ext = path.extname(f); res.writeHead(200, { 'content-type': { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.png': 'image/png', '.webp': 'image/webp' }[ext] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(port);
const sa = serve(A, 8221), sb = serve(B, 8222);
fs.mkdirSync(OUT, { recursive: true });
const ROUTES = ['/home', '/quiz', '/match', '/me', '/colleges', '/rank'];
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--font-render-hinting=none'] });
for (const look of ['light', 'dark']) for (const [tag, port] of [['a', 8221], ['b', 8222]]) {
  const ctx = await b.newContext({ viewport: { width: 412, height: 915 }, reducedMotion: 'reduce', colorScheme: look, timezoneId: 'Asia/Kolkata' });
  await ctx.addInitScript(() => { const T = 1798000000000; const D = Date; globalThis.Date = class extends D { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }; Math.random = () => 0.42; });
  const p = await ctx.newPage();
  await p.goto(`http://localhost:${port}/manifest.json`);
  await p.evaluate(() => { for (const [k, v] of [['witcards.exam', 'JEE'], ['match.guide.v1', true]]) localStorage.setItem(k, JSON.stringify(v)); });
  for (const r of ROUTES) {
    await p.goto(`http://localhost:${port}${r}`); await p.waitForTimeout(9000);
    await p.screenshot({ path: `${OUT}/${r.slice(1)}_${look}_${tag}.png` });
  }
  await ctx.close();
}
await b.close(); sa.close(); sb.close();
console.log('done');
