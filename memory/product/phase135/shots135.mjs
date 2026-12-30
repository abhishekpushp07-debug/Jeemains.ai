// Phase 135 (Q-13506, JRN-13514): pixel review -- the measured screens as a guest, light and dark, on build A and build B.
// Usage: node shots135.mjs <dir> <label>   -> /tmp/p135/shots/<label>_<scheme>_<screen>.png  (compare with shotdiff135.py)
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL] = process.argv.slice(2); const PORT = 8235, API_PORT = Number(process.env.API_PORT || 8041);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.ttf': 'font/ttf' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`; fs.mkdirSync('/tmp/p135/shots', { recursive: true });
const SCREENS = [['home', 'JEE', '/home', 'home-tile-physics'], ['chapter', 'JEE', '/chapter/jee-phy-11-laws-of-motion', 'chapter-rapid-fire'], ['colleges', 'JEE', '/colleges', 'colleges-row-'],
  ['match', 'JEE', '/match', 'match-setup'], ['quiz', 'JEE', '/quiz', 'rf-start-button'], ['chances', 'NEET', '/rank-neet-chances', 'chances-screen']];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
for (const scheme of ['light', 'dark']) for (const [name, exam, route, sel] of SCREENS) {
  const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, colorScheme: scheme, serviceWorkers: 'block', reducedMotion: 'reduce' });
  const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
  await p0.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('p135shotguest01')); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); }, exam); await p0.close();
  const p = await ctx.newPage(); await p.goto(B + route);
  await p.waitForSelector(`[data-testid^="${sel}"]`, { timeout: 60000 }).catch(() => console.error(name, scheme, 'no', sel));
  await p.waitForTimeout(4000); await p.addStyleTag({ content: '*{caret-color:transparent!important}' });
  await p.screenshot({ path: `/tmp/p135/shots/${LABEL}_${scheme}_${name}.png` }); await ctx.close();
}
await browser.close(); srv.close(); console.log('shots', LABEL);
