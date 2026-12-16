// Runner for saved checks in /app/.emergent/scripts/checks (usage: node run_check.mjs <name> [baseOrigin])
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('/usr/lib/node_modules/@playwright/test');
const { expect } = require('/usr/lib/node_modules/@playwright/test');
const name = process.argv[2];
const dir = process.env.CHECK_DIR || '/app/.emergent/scripts/checks/';
const body = fs.readFileSync(dir + name + '.mjs', 'utf8');
const meta = JSON.parse(fs.readFileSync(dir + name + '.meta.json', 'utf8') || '{}');
const origin = process.argv[3];
const vp = meta.viewport || { width: 390, height: 844 };
const browser = await chromium.launch({ args: ['--no-sandbox'] });
const ctx = await browser.newContext({ viewport: vp, baseURL: origin });
const page = await ctx.newPage();
const shot = async (n) => page.screenshot({ path: `/tmp/chk-${name}-${n}.jpeg`, quality: 40 });
let ok = true;
try {
  await page.goto(meta.url ? new URL(new URL(meta.url).pathname, origin).href : origin + '/');
  const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
  await new AsyncFunction('page', 'expect', 'shot', body)(page, expect, shot);
} catch (e) { ok = false; console.log('FAIL', String(e).slice(0, 1500)); await shot('fail').catch(() => {}); }
console.log(name, ok ? 'PASSED' : 'FAILED');
await browser.close();
process.exit(ok ? 0 : 1);
