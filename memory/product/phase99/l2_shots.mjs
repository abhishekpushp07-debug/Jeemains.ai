// Pocket L2 screenshots + checks: node /app/memory/product/phase99/l2_shots.mjs <export dir> <out dir> [only-prefix]
// Each shot: fresh guest, exam, look (light/dark), optional Match portal flag ON (the catalog reply is rewritten in the
// browser only: features.portal.JEE = true), waits for the owner art to be in, then a 2× screenshot.
import { createRequire } from 'module';
import http from 'http';
import fs from 'fs';
import path from 'path';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');
const [DIR, OUT, ONLY] = [process.argv[2], process.argv[3], process.argv[4]];
fs.mkdirSync(OUT, { recursive: true });
const T = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json' };
const srv = http.createServer((req, res) => {
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  res.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(res);
}).listen(8197);
const base = 'http://localhost:8197';
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
const report = [];
export async function open(page, { exam, look = 'light', portal = false, route }) {
  if (portal) await page.route('**/api/match/v1/catalog', async (r) => {
    try {
      const res = await r.fetch(); const j = await res.json(); j.features = { ...(j.features || {}), portal: { JEE: true, NEET: false } };
      await r.fulfill({ response: res, json: j });
    } catch { /* the page closed mid-request */ }
  });
  await page.goto(base + '/manifest.json');
  await page.evaluate(([exam, look]) => {
    localStorage.setItem('witcards.guest_id', JSON.stringify('t99l2-' + Date.now()));
    localStorage.setItem('witcards.exam', JSON.stringify(exam)); localStorage.setItem('witcards.look', JSON.stringify(look));
  }, [exam, look]);
  await page.goto(base + route, { waitUntil: 'commit' });
}
async function shot(name, width, opts, ready, height = 1080) {
  if (ONLY && !name.startsWith(ONLY)) return;
  const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e).slice(0, 200)));
  await open(page, opts);
  let ok = true;
  try { await ready(page); } catch (e) { ok = false; errors.push('ready: ' + String(e).split('\n')[0].slice(0, 200)); }
  await page.waitForTimeout(700);
  await page.screenshot({ path: path.join(OUT, name + '.png') });
  report.push({ name, ok, errors });
  await ctx.close();
}
const gone = (page, id) => page.getByTestId(id).waitFor({ state: 'detached', timeout: 60000 });
const loadedImg = (page, id) => page.waitForFunction((id) => { const im = [...document.querySelectorAll(`[data-testid="${id}"] img`)]; return im.length > 0 && im.every((i) => i.complete && i.naturalWidth > 0); }, id, { timeout: 60000 });
const home = (tiles, extra = []) => async (page) => {
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 120000 });
  for (const id of tiles) await gone(page, `home-tile-${id}-title`);
  for (const id of extra) await page.getByTestId(id).waitFor({ timeout: 60000 });
  await page.getByTestId('home-backdrop-image').waitFor({ timeout: 60000 });
  await loadedImg(page, 'home-backdrop');
};
const JEE_T = ['physics', 'chemistry', 'mathematics', 'english', 'lr', 'colleges'], NEET_T = ['botany', 'zoology', 'physics', 'chemistry', 'colleges', 'profile'];
const rowEnd = async (page) => { await page.evaluate(() => { const r = document.querySelector('[data-testid="home-stories-row"]'); r.scrollLeft = 99999; if (r.firstElementChild) r.firstElementChild.scrollLeft = 99999; }); await page.waitForTimeout(500); };
const then = (a, b) => async (page) => { await a(page); await b(page); };
const soon = (id, text) => async (page) => { await page.getByTestId(`home-tile-${id}`).click(); await page.getByText(text, { exact: true }).waitFor({ timeout: 8000 }); };
for (const w of [360, 412]) {
  await shot(`l2_jee_flag_on_${w}`, w, { exam: 'JEE', portal: true, route: '/home' }, home(JEE_T, ['match-portal-physics-bubble-image', 'match-portal-maths-bubble-image', 'story-ring-dream-bubble-image']));
  await shot(`l2_jee_flag_on_rowend_${w}`, w, { exam: 'JEE', portal: true, route: '/home' }, then(home(JEE_T, ['match-portal-maths-bubble-image', 'story-ring-lr-bubble-image']), rowEnd), 520);
  await shot(`l2_jee_flag_off_${w}`, w, { exam: 'JEE', route: '/home' }, home(JEE_T, ['story-ring-dream-bubble-image']));
  await shot(`l2_jee_flag_off_rowend_${w}`, w, { exam: 'JEE', route: '/home' }, then(home(JEE_T, ['story-ring-lr-bubble-image']), rowEnd), 520);
  await shot(`l2_neet_home_${w}`, w, { exam: 'NEET', route: '/home' }, home(NEET_T, ['story-ring-dream-bubble-image']));
  await shot(`l2_neet_rowend_${w}`, w, { exam: 'NEET', route: '/home' }, then(home(NEET_T, ['story-ring-dream-bubble-image']), rowEnd), 520);
  await shot(`l2_chooser_${w}`, w, { exam: 'NEET', route: '/subject/biology' }, async (page) => {
    await page.getByTestId('biology-chooser').waitFor({ timeout: 120000 });
    await page.getByTestId('biology-choose-botany-art-image').waitFor({ timeout: 60000 });
    await page.getByTestId('biology-choose-zoology-art-image').waitFor({ timeout: 60000 });
    if (await page.getByTestId('subject-class-tabs').count()) throw new Error('class tabs shown on the chooser');
    if (await page.getByTestId('subject-biology-logo').count()) throw new Error('a logo on the chooser');
  }, 820);
  await shot(`l2_botany_filtered_${w}`, w, { exam: 'NEET', route: '/subject/biology?group=botany' }, async (page) => {
    await page.getByTestId('subject-switch-group').waitFor({ timeout: 120000 });
    await page.getByTestId('subject-totals').waitFor({ timeout: 90000 });
    if (await page.getByTestId('subject-group-zoology').count()) throw new Error('zoology chapters on the botany screen');
  }, 820);
  await shot(`l2_dark_home_${w}`, w, { exam: 'JEE', look: 'dark', route: '/home' }, home(JEE_T));
  await shot(`l2_soon_english_${w}`, w, { exam: 'JEE', route: '/home' }, then(home(JEE_T), soon('english', 'English Wit Cards are coming soon')));
  await shot(`l2_soon_lr_${w}`, w, { exam: 'JEE', route: '/home' }, then(home(JEE_T), soon('lr', 'LR Wit Cards are coming soon')));
}
console.log(JSON.stringify(report, null, 1));
await browser.close(); srv.close();
