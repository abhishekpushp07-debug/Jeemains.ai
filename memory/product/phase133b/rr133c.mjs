// Phase 133b Q-13327 / JRN-13324 / JRN-13325: React re-render counter on an exported build.
// Usage: node swtest133b.mjs <v1 export dir> <v2 export dir>
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const require = createRequire('/usr/lib/node_modules/'); const { chromium } = require('@playwright/test');
const [V1] = process.argv.slice(2); let DIR = V1; const PORT = 8221;
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.svg': 'image/svg+xml' };
const srv = http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { res.writeHead(307, { location: process.env.API + req.url }); res.end(); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  if (process.env.SWLOG && /\.html$/.test(f)) console.error('HTML', req.url, path.basename(DIR), req.headers['service-worker'] || '', req.headers['sec-fetch-mode'] || '');
  res.writeHead(200, { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' }); res.end(fs.readFileSync(f));
}).listen(PORT);
const B = `http://localhost:${PORT}`;
const entry = (d) => (fs.readFileSync(path.join(d, 'index.html'), 'utf8').match(/entry-([0-9a-f]+)\.js/) || [])[1];
const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage'] });
const ctx = await browser.newContext({ viewport: { width: 412, height: 915 }, serviceWorkers: 'block' });
// Phase 133c REQ-13344: React commit counter (devtools-hook stub). Counts commits and which testID'd subtrees re-rendered
// while the screen sits idle -- a busy idle screen is wasted work on a slow phone.
await ctx.addInitScript(() => {
  const w = window; w.__rr = { commits: 0, by: {} , on: false };
  w.__REACT_DEVTOOLS_GLOBAL_HOOK__ = { supportsFiber: true, isDisabled: false, renderers: new Map(), inject() { return 1; }, checkDCE() {}, onScheduleFiberRoot() {}, onCommitFiberUnmount() {}, onPostCommitFiberRoot() {},
    onCommitFiberRoot(_id, root) { if (!w.__rr.on) return; w.__rr.commits++;
      const walk = (f, tag) => { for (let c = f; c; c = c.sibling) { const t = (c.memoizedProps && typeof c.memoizedProps === 'object' && c.memoizedProps.testID) || tag;
        if (c.alternate && (c.flags & 1) && typeof c.type === 'function') { const k = t + ' > ' + (c.type.displayName || c.type.name || '?'); w.__rr.by[k] = (w.__rr.by[k] || 0) + 1; }
        if (c.child && (!c.alternate || c.child !== c.alternate.child || (c.subtreeFlags & 1) || (c.flags & 1))) walk(c.child, t); } };
      walk(root.current.child, 'root'); } };
});
const p0 = await ctx.newPage(); await p0.goto(`${B}/manifest.json`);
await p0.evaluate(() => { localStorage.setItem('witcards.guest_id', JSON.stringify('p133c-rr-' + Math.random().toString(36).slice(2))); localStorage.setItem('witcards.exam', JSON.stringify('JEE')); localStorage.setItem('witcards.onboarded', JSON.stringify(true)); });
await p0.close();
const p = await ctx.newPage();
async function idle(label, sel) {
  await p.waitForSelector(sel, { timeout: 60000 }); await p.waitForTimeout(6000);
  await p.evaluate(() => { window.__rr.commits = 0; window.__rr.by = {}; window.__rr.on = true; });
  await p.waitForTimeout(10000);
  const r = await p.evaluate(() => { window.__rr.on = false; return window.__rr; });
  console.log(label, 'commits_in_10s_idle', r.commits, JSON.stringify(Object.entries(r.by).sort((a, b) => b[1] - a[1]).slice(0, 12)));
}
await p.goto(`${B}/home`, { waitUntil: 'commit' }).catch(() => undefined);
await idle('Home', '[data-testid="home-tile-physics"]');
await p.click('[data-testid="tab-quiz"]');
await idle('Quiz', '[data-testid="rf-start-button"]');
await browser.close(); srv.close();
