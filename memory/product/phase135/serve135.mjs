// Phase 135 (iteration_142 item 4): the exported production web build, served like production on http://localhost:8235
// (gzip, immutable /_expo + /assets, no-cache HTML and sw.js, service worker on). /api/* is proxied to the preview backend
// at 127.0.0.1:8001 (the export bakes EXPO_PUBLIC_BACKEND_URL=http://localhost:8235, so the app only calls its own origin).
// Usage: nohup node serve135.mjs /tmp/p135/serve > /tmp/p135/serve135.log 2>&1 &
import { createRequire } from 'module'; import http from 'http'; import fs from 'fs'; import path from 'path';
const zlib = createRequire('/usr/lib/node_modules/')('zlib');
const [DIR] = process.argv.slice(2); const PORT = 8235, API_PORT = Number(process.env.API_PORT || 8001);
const CT = { '.js': 'application/javascript', '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ttf': 'font/ttf', '.woff2': 'font/woff2', '.ico': 'image/x-icon', '.txt': 'text/plain', '.xml': 'application/xml' };
const gz = new Map();
http.createServer((req, res) => {
  if (req.url.startsWith('/api/')) { const p = http.request({ host: '127.0.0.1', port: API_PORT, path: req.url, method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); }); p.on('error', () => { res.writeHead(502); res.end(); }); req.pipe(p); return; }
  let f = path.join(DIR, decodeURIComponent(req.url.split('?')[0]));
  if ((!fs.existsSync(f) || fs.statSync(f).isDirectory()) && fs.existsSync(f.replace(/\/$/, '') + '.html')) f = f.replace(/\/$/, '') + '.html';
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) f = path.join(DIR, 'index.html');
  const h = { 'content-type': CT[path.extname(f)] || 'application/octet-stream', 'cache-control': /\/_expo\/|\/assets\//.test(req.url) ? 'public, max-age=31536000, immutable' : 'no-cache' };
  if (/\.(js|html|json|css|svg)$/.test(f) && /gzip/.test(req.headers['accept-encoding'] || '')) {
    if (!gz.has(f)) gz.set(f, zlib.gzipSync(fs.readFileSync(f), { level: 6 }));
    h['content-encoding'] = 'gzip'; res.writeHead(200, h); res.end(gz.get(f));
  } else { res.writeHead(200, h); res.end(fs.readFileSync(f)); }
}).listen(PORT, '127.0.0.1', () => console.log(`serving ${DIR} on http://localhost:${PORT}, /api -> 127.0.0.1:${API_PORT}`));
