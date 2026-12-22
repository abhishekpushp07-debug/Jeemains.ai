import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const DIR='/tmp/l2/after';
const srv = http.createServer((req, res) => { let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0])); if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html'); res.writeHead(200, { 'content-type': f.endsWith('.js') ? 'application/javascript' : f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream' }); fs.createReadStream(f).pipe(res); }).listen(8210);
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
for (const exam of ['JEE', 'NEET']) {
  const page = await (await browser.newContext({ viewport: { width: 390, height: 1000 } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await page.route(/customer-assets|static\.prod-images/, r => r.abort());
  await page.goto('http://localhost:8210/manifest.json');
  await page.evaluate((e) => { localStorage.setItem('witcards.guest_id', JSON.stringify('t99o-' + Date.now())); localStorage.setItem('witcards.exam', JSON.stringify(e)); }, exam);
  await page.goto('http://localhost:8210/home', { waitUntil: 'commit' });
  await page.getByTestId('home-explore-grid').waitFor({ timeout: 90000 });
  await page.waitForTimeout(6000);
  const titles = await page.evaluate(() => document.querySelectorAll('[data-testid^="home-tile-"][data-testid$="-title"]').length);
  await page.screenshot({ path: `/tmp/l2/offline_${exam}.png` });
  console.log(exam, 'placeholder tiles', titles, 'page errors', errs.length);
  if (exam === 'NEET') { await page.goto('http://localhost:8210/subject/biology', { waitUntil: 'commit' }); await page.getByTestId('biology-choose-botany').waitFor({ timeout: 60000 }); await page.waitForTimeout(3000); console.log('chooser placeholders', await page.getByText('Botany', { exact: true }).count(), 'errors', errs.length); }
}
await browser.close(); srv.close();
