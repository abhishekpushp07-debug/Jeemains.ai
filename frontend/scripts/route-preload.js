/* Speed plan (5 Dec): one small inline <head> script that preloads the lazy JS/CSS chunks of the screen at the current address, so
 * they download alongside main.js instead of after it has run. Built with plain Node (no browser) from build/route-chunks.json
 * (craco's RouteChunkMap) and the <Route>s of src/App.js. Only a network hint: a wrong or missing entry changes timing, nothing else;
 * on any doubt the HTML is returned unchanged. */
const fs = require('fs');
const path = require('path');

const APP = path.join(__dirname, '..', 'src', 'App.js');
const LAZY = /const\s+(\w+)\s*=\s*lazy\(\s*\(\)\s*=>\s*import\(\s*["']([^"']+)["']\s*\)/g;
const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// "/exams/:examSlug" -> ["^/exams/[^/]+$", score]; React Router picks the most specific route, so rows are ranked the same way
function pattern(p) {
  const segs = p.split('/').filter(Boolean);
  const splat = segs[segs.length - 1] === '*';
  const fixed = splat ? segs.slice(0, -1) : segs;
  const body = fixed.map(s => (s.startsWith(':') ? '[^/]+' : reEsc(s))).join('/');
  const score = fixed.reduce((n, s) => n + (s.startsWith(':') ? 3 : 10), 0) - (splat ? 2 : 0);
  return ['^/' + body + (splat ? '(?:/.*)?$' : '$'), score];
}

function routes(app) {
  const lazy = Object.fromEntries([...app.matchAll(LAZY)].map(m => [m[1], m[2]]));
  const wrapped = name => {  // a local wrapper such as PlayerRoute -> the lazy screen it renders
    const at = app.search(new RegExp(`\\nfunction\\s+${name}\\s*\\(`));
    if (at < 0) return null;
    const end = app.indexOf('\nfunction ', at + 1);
    const hit = [...app.slice(at, end < 0 ? undefined : end).matchAll(/<([A-Z]\w*)/g)].find(m => lazy[m[1]]);
    return hit ? lazy[hit[1]] : null;
  };
  const out = [];
  for (const seg of app.split(/<Route\b/).slice(1)) {
    const body = seg.split('</Routes>')[0];
    const p = /\bpath="([^"]+)"/.exec(body);
    if (!p) continue;
    const req = [...body.matchAll(/<([A-Z]\w*)/g)].map(m => lazy[m[1]] || wrapped(m[1])).find(Boolean);
    if (req) out.push([p[1], req]);
  }
  const seo = /const\s+SEO_PATHS\s*=\s*\[([^\]]*)\]/.exec(app);
  if (seo && lazy.SeoPage) for (const m of seo[1].matchAll(/'([^']+)'/g)) out.push([m[1], lazy.SeoPage]);
  return out;
}

function script(chunks, app) {
  const files = [], lists = [], rows = [];
  const id = s => { const k = files.indexOf(s); return k < 0 ? files.push(s) - 1 : k; };
  for (const [p, req] of routes(app)) {
    const need = chunks[req];
    if (!need || !need.length) continue;
    const key = need.map(id).join(',');
    let i = lists.indexOf(key);
    if (i < 0) i = lists.push(key) - 1;
    rows.push([...pattern(p), i]);
  }
  rows.sort((a, b) => b[1] - a[1]);
  const r = rows.map(([re, , i]) => [re, i]);
  return `<script>(function(){var r=${JSON.stringify(r)},n=${JSON.stringify(lists)},f=${JSON.stringify(files)},p=location.pathname.replace(/\\/+$/,'')||'/';`
    + `window.__jlRoutes={r:r,n:n,f:f};`
    + `for(var i=0;i<r.length;i++)if(new RegExp(r[i][0]).test(p)){n[r[i][1]].split(',').forEach(function(k){var s=f[k],l=document.createElement('link');`
    + `l.rel='preload';l.as=/\\.css$/.test(s)?'style':'script';l.fetchPriority='low';l.href='/'+s;document.head.appendChild(l);});break;}})();</script>`;
}

function withRoutePreload(html, build) {
  const file = path.join(build, 'route-chunks.json');
  try {
    const tag = script(JSON.parse(fs.readFileSync(file, 'utf8')), fs.readFileSync(APP, 'utf8'));
    fs.rmSync(file, {force: true});
    const at = html.indexOf('<link href="/static/css/main.');
    return at < 0 ? html.replace('</head>', () => tag + '</head>') : html.slice(0, at) + tag + html.slice(at);
  } catch (e) {
    console.warn('route-preload skipped (pages still work, just without the preload hint):', e && e.message);
    return html;
  }
}

module.exports = {withRoutePreload, routes, pattern};
