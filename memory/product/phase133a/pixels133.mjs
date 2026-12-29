// Q-13302 pixel review: the 10 P133a screens of two production web exports, light + dark, 390 and 673 px wide.
// Each export is served on :8215 in turn (the exports call the API there), reduced motion, a fixed clock and random seed,
// settled 9 s; PNGs land in <out>/<label>/; compare with pixels133.py.  Usage: node pixels133.mjs <dir> <label> <out>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [DIR, LABEL, OUT] = process.argv.slice(2);
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200); res.end(fs.readFileSync(f));
}).listen(8215);
const SCREENS = [['home', '/home', 'JEE'], ['subject', '/subject/physics', 'JEE'], ['colleges', '/colleges', 'JEE'], ['match', '/match', 'JEE'], ['quiz', '/quiz', 'JEE'],
  ['rank', '/rank', 'JEE'], ['chances', '/rank-neet-chances', 'NEET'], ['me', '/me', 'JEE'], ['stories', '/stories/jee-chemistry-11', 'JEE'], ['formula', '/formula', 'JEE']];
const SIZES = [[390, 844], [673, 841]];
fs.mkdirSync(path.join(OUT, LABEL), { recursive: true });
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--font-render-hinting=none'] });
for (const [name, route, exam] of SCREENS) for (const scheme of ['light', 'dark']) for (const [w, h] of SIZES) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, colorScheme: scheme, reducedMotion: 'reduce', deviceScaleFactor: 1 });
  await ctx.addInitScript(() => { const T = 1767000000000; const D = Date; class F extends D { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } } window.Date = F; let s = 7; Math.random = () => ((s = (s * 16807) % 2147483647) / 2147483647); });
  const p = await ctx.newPage();
  await p.goto('http://localhost:8215/manifest.json');
  // a fresh guest per shot (the 10-minute trial is server-side), so every shot is a first-minutes guest
  await p.evaluate(([e, g]) => { localStorage.setItem('witcards.guest_id', JSON.stringify(g)); localStorage.setItem('witcards.exam', JSON.stringify(e)); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); localStorage.setItem('match.guide.v1', 'true'); }, [exam, `p133px-${LABEL}-${name}-${scheme}-${w}-${Date.now() % 100000}`]);
  await p.goto('http://localhost:8215' + route); await p.waitForTimeout(9000);
  await p.screenshot({ path: path.join(OUT, LABEL, `${name}_${scheme}_${w}.png`) });
  const nodes = await p.evaluate(() => document.querySelectorAll('*').length);
  fs.appendFileSync(path.join(OUT, LABEL, 'nodes.tsv'), `${name}\t${scheme}\t${w}\t${nodes}\n`);
  await ctx.close();
}
await browser.close(); srv.close(); console.log('done', LABEL);
