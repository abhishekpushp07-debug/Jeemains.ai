// Phase 135 pocket 1 correctness (Q-13504, JRN-13515/13516): the chapter page's Rapid Fire tap sends exactly one POST
// /api/rf/sessions with the same body as before (request_id aside), and offline it still falls back the same way.
// Usage: node body135.mjs <dirA> <dirB>   (served on 8235, API_PORT default 8041)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DA, DB] = process.argv.slice(2); const PORT = 8235, API_PORT = Number(process.env.API_PORT || 8041);
let DIR = DA;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const out = {};
for (const [label, dir] of [['A', DA], ['B', DB]]) for (const offline of [false, true]) {
  DIR = dir;
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: offline ? 'allow' : 'block' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135body' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); }); await p0.close();
  const p = await ctx.newPage(); const posts = [];
  p.on('request', (r) => { if (r.method() === 'POST' && r.url().includes('/api/rf/sessions')) posts.push(JSON.parse(r.postData() || '{}')); });
  await p.goto(`${B}/rapid/session?exam=JEE&picks=x&n=1&r=warm`).catch(() => undefined); await p.waitForTimeout(3000); posts.length = 0; // the session route's code is loaded once, as a returning student's is
  await p.goto(`${B}/chapter/jee-phy-11-laws-of-motion`); await p.waitForSelector('[data-testid="chapter-rapid-fire"]', { timeout: 60000 }); await p.waitForTimeout(2500);
  if (offline) { await p.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller, null, { timeout: 30000 }).catch(() => undefined); await p.waitForTimeout(40000); } // SW installed + its idle precache
  if (offline) await ctx.setOffline(true);
  await p.locator('[data-testid="chapter-rapid-fire"]').click();
  const end = await Promise.race([p.waitForSelector('[data-testid="rf-option-0"]', { timeout: 20000 }).then(() => 'card'),
    p.waitForSelector('[data-testid="rf-error"], [data-testid="rf-offline-note"], [data-testid="rf-empty"]', { timeout: 20000 }).then(async (e) => 'state:' + await e.getAttribute('data-testid'))]).catch(() => 'timeout');
  await p.waitForTimeout(1500); await p.screenshot({ path: `/tmp/p135/body_${label}_${offline ? 'off' : 'on'}.png` });
  const body = posts.map(({ request_id, ...rest }) => ({ ...rest, request_id_is_url_r: request_id === new URL(p.url()).searchParams.get('r') }));
  out[`${label}_${offline ? 'offline' : 'online'}`] = { posts: posts.length, body, end, url_params: [...new URL(p.url()).searchParams.keys()].sort() };
  console.log(label, offline ? 'offline' : 'online', JSON.stringify(out[`${label}_${offline ? 'offline' : 'online'}`]));
  await ctx.close();
}
const strip = (x) => JSON.stringify(x.body.map(({ request_id_is_url_r, ...r }) => r));
out.same_online = strip(out.A_online) === strip(out.B_online) && out.A_online.posts === 1 && out.B_online.posts === 1;
out.same_offline = out.A_offline.end === out.B_offline.end;
fs.writeFileSync('/app/memory/product/phase135/runs/pocket1_body.json', JSON.stringify(out, null, 1));
console.log('same_online', out.same_online, 'same_offline', out.same_offline);
await browser.close(); srv.close();
