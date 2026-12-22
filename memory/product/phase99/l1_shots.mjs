// Pocket L1 screenshots: JEE / NEET Home grid and the Physics / Botany subject headers at 360 and 412 wide.
//   node /app/memory/product/phase99/l1_shots.mjs /tmp/l1/after /tmp/l1/shots
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, OUT] = [process.argv[2], process.argv[3]];
fs.mkdirSync(OUT, { recursive: true });
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
}).listen(8193);
const base = 'http://localhost:8193';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const report = [];
const ONLY = process.argv[4]; // optional: re-shoot just the names starting with this
async function shot(name, exam, width, route, ready) {
  if (ONLY && !name.startsWith(ONLY)) return;
  const ctx = await browser.newContext({ viewport: { width, height: 800 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(base + '/manifest.json');
  await page.evaluate((exam) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99l1s-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(exam)); }, exam);
  await page.goto(base + route, { waitUntil: 'commit' });
  let ok = true;
  try { await ready(page); } catch (e) { ok = false; errors.push('ready: ' + String(e).slice(0, 200)); }
  await page.waitForTimeout(600); // let the ≤150 ms fades finish
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  report.push({ name, ok, errors });
  await ctx.close();
}
const homeReady = (ids) => async (page) => {
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  for (const id of ids) await page.getByTestId(`home-tile-${id}-title`).waitFor({ state: 'detached', timeout: 60000 }); // placeholder gone = logo loaded
  await page.getByTestId('home-explore-grid').scrollIntoViewIfNeeded();
};
const subjReady = (sid) => async (page) => {
  await page.getByTestId(`subject-${sid}-logo-image`).waitFor({ timeout: 120000 });
  await page.getByTestId('subject-totals').waitFor({ timeout: 60000 });
};
for (const w of [360, 412]) {
  await shot(`logos_jee_grid_${w}`, 'JEE', w, '/home', homeReady(['physics', 'chemistry', 'mathematics', 'colleges']));
  await shot(`logos_neet_grid_${w}`, 'NEET', w, '/home', homeReady(['physics', 'chemistry', 'botany', 'zoology', 'colleges']));
  await shot(`logos_physics_header_${w}`, 'JEE', w, '/subject/physics', subjReady('physics'));
  await shot(`logos_botany_header_${w}`, 'NEET', w, '/subject/biology?group=botany', subjReady('biology'));
}
// smoke: Zoology focus, and Biology with no group (both groups, no logo, exactly as before)
await shot('smoke_zoology_header_360', 'NEET', 360, '/subject/biology?group=zoology', subjReady('biology'));
await shot('smoke_biology_nogroup_360', 'NEET', 360, '/subject/biology', async (page) => {
  await page.getByTestId('subject-group-botany').waitFor({ timeout: 120000 }); await page.getByTestId('subject-totals').waitFor();
  if (await page.getByTestId('subject-biology-logo').count()) throw new Error('logo shown without a group');
});
await shot('smoke_biology_badgroup_360', 'NEET', 360, '/subject/biology?group=nonsense', async (page) => {
  await page.getByTestId('subject-group-botany').waitFor({ timeout: 120000 });
});
console.log(JSON.stringify(report, null, 1));
await browser.close(); srv.close();
