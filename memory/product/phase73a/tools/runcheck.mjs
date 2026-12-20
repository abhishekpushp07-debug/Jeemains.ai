import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium, expect } = require('@playwright/test');
const name = process.argv[2];
const dir = '/app/.emergent/scripts/checks/';
const meta = fs.existsSync(dir + name + '.meta.json') ? JSON.parse(fs.readFileSync(dir + name + '.meta.json', 'utf8')) : {}; meta.viewport ??= { width: 390, height: 844 };
const body = fs.readFileSync(dir + name + '.mjs', 'utf8');
const B = 'https://witcards-jee--7dwx0gi8.expo.preview.emergentagent.com';
const url = (meta.url ?? 'https://x/home').replace(/https:\/\/[^/]+/, B);
const browser = await chromium.launch();
const context = await browser.newContext({ viewport: meta.viewport, baseURL: B });
const page = await context.newPage();
const errs = []; page.on('pageerror', e => errs.push(String(e)));
const shot = async (n) => { fs.mkdirSync('/tmp/p73/checkshots', { recursive: true }); await page.screenshot({ path: `/tmp/p73/checkshots/${name}-${n}.png` }); };
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
const t = Date.now();
let ok = true;
try {
  await page.goto(url, { waitUntil: 'domcontentloaded' });
  await new AsyncFunction('page', 'expect', 'shot', 'context', 'browser', body)(page, expect, shot, context, browser);
} catch (e) { ok = false; console.log('FAIL', String(e).slice(0, 800)); }
console.log(name, ok ? 'PASS' : 'FAIL', Date.now() - t, 'ms', 'pageerrors', errs.length);
await browser.close();
process.exit(ok ? 0 : 1);
