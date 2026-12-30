// Phase 135 helper: open the personal screens (Battles, Me, Rank, Quiz) as perf135 student A so the server log has their calls.
// Usage: node screens135.mjs <export dir>   (no throttling; served on 8235 like j135.mjs)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR] = process.argv.slice(2); const PORT = 8235, API_PORT = Number(process.env.API_PORT || 8001);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const ph = process.env.PHONE || '6000000391', pin = process.env.PIN || '3519', exam = process.env.EXAM || 'JEE';
const tok = (await (await fetch(`http://127.0.0.1:${API_PORT}/api/account/signin`, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ phone: ph, pin }) })).json()).token;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(([t, e]) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135s-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('wc_session_token', JSON.stringify(t)); }, [tok, exam]); await p0.close();
const p = await ctx.newPage();
for (const [route, sel] of [['/home', 'home-tile-physics'], ['/battles', 'battles-screen'], ['/me', 'me-screen'], ['/rank', 'rank-screen'], ['/quiz', 'rf-start-button']]) {
  const t0 = Date.now(); await fetch(`http://127.0.0.1:${API_PORT}/api/dev/perf135/reset`, { method: 'POST' });
  await p.goto(B + route); await p.waitForSelector(`[data-testid="${sel}"]`, { timeout: 60000 }).catch((e) => console.error(route, String(e).slice(0, 80))); await p.waitForTimeout(3500);
  const log = await (await fetch(`http://127.0.0.1:${API_PORT}/api/dev/perf135/log`)).json();
  fs.writeFileSync(`/app/memory/product/phase135/runs/screen_${route.slice(1)}_${exam}.json`, JSON.stringify(log, null, 1));
  console.log(route, Date.now() - t0, 'ms', log.length, 'calls', log.map((x) => `${x.method} ${x.path} q=${x.q} ${x.ms}ms`).join(' | ').slice(0, 1500));
}
await browser.close(); process.exit(0);
