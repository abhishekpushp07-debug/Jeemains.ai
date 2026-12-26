// Phase 106 part 2: which modules actually run on a cold start (precise JS coverage at Home ready), by source module.
// node p106_cov.mjs <export dir with source maps>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR = process.argv[2];
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: 8001, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' }); res.end(fs.readFileSync(f));
}).listen(8215);
const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await b.newContext({ viewport: { width: 412, height: 915 } });
const p0 = await ctx.newPage(); await p0.goto('http://localhost:8215/manifest.json');
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p106cov-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
const p = await ctx.newPage(); const c = await ctx.newCDPSession(p);
await c.send('Profiler.enable'); await c.send('Debugger.enable'); await c.send('Profiler.startPreciseCoverage', { callCount: true, detailed: false });
const scripts = {}; c.on('Debugger.scriptParsed', (e) => { scripts[e.scriptId] = e.url; });
await p.goto('http://localhost:8215/home'); await p.getByTestId('home-tile-physics').waitFor({ timeout: 60000 }); await p.waitForTimeout(400);
const { result } = await c.send('Profiler.takePreciseCoverage');
const byFile = {};
for (const s of result) {
  const f = (s.url || scripts[s.scriptId] || '').split('/').pop(); if (!/\.js$/.test(f)) continue;
  const mp = path.join(DIR, '_expo/static/js/web', f + '.map'); if (!fs.existsSync(mp)) continue;
  const secs = JSON.parse(fs.readFileSync(mp, 'utf8')).sections; const src = fs.readFileSync(path.join(DIR, '_expo/static/js/web', f), 'utf8');
  const lineStart = [0]; for (let i = 0; i < src.length; i++) if (src[i] === '\n') lineStart.push(i + 1);
  const offOf = (o) => lineStart[o.line] + o.column;
  const starts = secs.map((x) => offOf(x.offset));
  const mod = (off) => { let lo = 0, hi = starts.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (starts[m] <= off) lo = m; else hi = m - 1; } return lo; };
  const ran = new Set(); const all = new Map();
  for (let i = 0; i < secs.length; i++) all.set(i, (starts[i + 1] ?? src.length) - starts[i]);
  for (const fn of s.functions) for (const r of fn.ranges) if (r.count > 0 && fn.functionName === '' && r.endOffset - r.startOffset > 0) { const m = mod(r.startOffset); if (r.startOffset - starts[m] < 40) ran.add(m); }
  const name = (i) => ((secs[i].map.sources || ['?'])[0] || '?').replace(/.*\/(node_modules|frontend)\//, '');
  let ranB = 0, idleB = 0; const idle = [];
  for (const [i, n] of all) { if (ran.has(i)) ranB += n; else { idleB += n; idle.push([n, name(i)]); } }
  byFile[f] = { modules: secs.length, ran: ran.size, ranKB: Math.round(ranB / 1024), notRunKB: Math.round(idleB / 1024), topNotRun: idle.sort((a, b) => b[0] - a[0]).slice(0, 25).map(([n, k]) => [Math.round(n / 1024), k]) };
  const ranList = [...ran].map((i) => [all.get(i), name(i)]).sort((a, b) => b[0] - a[0]);
  byFile[f].topRan = ranList.slice(0, 40).map(([n, k]) => [Math.round(n / 1024), k]);
  const grp = {}; for (const [n, k] of ranList) { const g = k.startsWith('/') || k.startsWith('src') ? k.split('/').slice(0, 3).join('/') : k.split('/')[0]; grp[g] = (grp[g] || 0) + n; }
  byFile[f].ranByGroup = Object.entries(grp).sort((a, b) => b[1] - a[1]).slice(0, 30).map(([k, v]) => [k, Math.round(v / 1024)]);
}
console.log(JSON.stringify(byFile, null, 1));
await b.close(); srv.close();
