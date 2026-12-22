// Pocket L2: where Home's first paint spends its time (4× CPU), before vs after: CDP sampling profile from navigation to
// the grid being visible, self time summed by function, the biggest differences listed.
//   node /app/memory/product/phase99/l2_prof.mjs /tmp/l2/before /tmp/l2/after [runs] [exam]
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [A, B] = [process.argv[2], process.argv[3]];
const RUNS = Number(process.argv[4] || 3), EXAM = process.argv[5] || 'JEE';
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json' };
const serve = (dir, port) => new Promise((ok) => { const s = http.createServer((req, res) => {
  let f = path.join(dir, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(dir, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(port, () => ok(s)); });
const servers = [await serve(A, 8211), await serve(B, 8212)];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
async function once(port) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const page = await ctx.newPage();
  await page.goto(`http://localhost:${port}/manifest.json`);
  await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99p-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(e)); }, EXAM);
  const cdp = await ctx.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 });
  await cdp.send('Profiler.enable'); await cdp.send('Profiler.setSamplingInterval', { interval: 250 }); await cdp.send('Profiler.start');
  await page.goto(`http://localhost:${port}/home`, { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ state: 'visible', timeout: 120000 });
  const { profile } = await cdp.send('Profiler.stop');
  await ctx.close();
  const byId = new Map(profile.nodes.map((n) => [n.id, n])); const self = new Map();
  profile.samples.forEach((id, i) => { const n = byId.get(id); const k = `${n.callFrame.functionName || '(anon)'} ${n.callFrame.url.split('/').pop().slice(0, 24)}:${n.callFrame.lineNumber}`; self.set(k, (self.get(k) || 0) + (profile.timeDeltas[i] || 0) / 1000); });
  return self;
}
const acc = { b: new Map(), a: new Map() };
for (let i = 0; i < RUNS; i++) for (const [k, port] of [['b', 8211], ['a', 8212]]) for (const [f, ms] of await once(port)) acc[k].set(f, (acc[k].get(f) || 0) + ms / RUNS);
const keys = new Set([...acc.b.keys(), ...acc.a.keys()]);
const diff = [...keys].map((k) => [k, (acc.a.get(k) || 0) - (acc.b.get(k) || 0), acc.b.get(k) || 0, acc.a.get(k) || 0]).sort((x, y) => y[1] - x[1]);
const tot = (m) => [...m.values()].reduce((s, v) => s + v, 0);
console.log(`total sampled ms: before ${tot(acc.b).toFixed(0)} after ${tot(acc.a).toFixed(0)}`);
console.log(diff.slice(0, 25).map(([k, d, b, a]) => `${d >= 0 ? '+' : ''}${d.toFixed(1)}ms  (${b.toFixed(1)} → ${a.toFixed(1)})  ${k}`).join('\n'));
await browser.close(); servers.forEach((s) => s.close());
