// Runs one /app/.emergent/scripts/checks/<name>.mjs snippet by name (page, expect, request, context in scope).
// usage: node runcheck.mjs <name>
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium, expect } = require('@playwright/test');
const name = process.argv[2], dir = '/app/.emergent/scripts/checks';
const meta = JSON.parse(fs.readFileSync(`${dir}/${name}.meta.json`, 'utf8')), src = fs.readFileSync(`${dir}/${name}.mjs`, 'utf8');
const browser = await chromium.launch();
const context = await browser.newContext({ viewport: meta.viewport, baseURL: new URL(meta.url).origin });
const page = await context.newPage(), request = context.request;
const t0 = Date.now();
try {
  await page.goto(meta.url, { waitUntil: 'domcontentloaded' });
  const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor;
  const shot = async (n) => { await page.screenshot({ path: `/tmp/chk-${name}-${n}.png` }); };
  const test = { setTimeout: () => {}, info: () => ({ annotations: [] }) };
  await new AsyncFunction('page', 'expect', 'request', 'context', 'browser', 'shot', 'test', src)(page, expect, request, context, browser, shot, test);
  console.log(`PASS ${name} ${Math.round((Date.now() - t0) / 1000)}s`);
} catch (e) { console.log(`FAIL ${name} ${Math.round((Date.now() - t0) / 1000)}s: ${String(e).slice(0, 600)}`); process.exitCode = 1; }
await browser.close();
