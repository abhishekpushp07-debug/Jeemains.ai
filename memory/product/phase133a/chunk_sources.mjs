// Byte attribution of a Metro web chunk to its source files, from the .map (VLQ mappings; no deps).
// Usage: node chunk_sources.mjs <chunk.js> [top=40]   -> prints KB raw per package / app folder
import fs from 'fs';
const args = process.argv.slice(2); const TOP = /^\d+$/.test(args[args.length - 1]) ? args.pop() : '40';
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'; const V = {}; [...B64].forEach((c, i) => (V[c] = i));
function vlq(s) { const out = []; let v = 0, sh = 0; for (const c of s) { const d = V[c]; v += (d & 31) << sh; if (d & 32) sh += 5; else { out.push(v & 1 ? -(v >> 1) : v >> 1); v = 0; sh = 0; } } return out; }
const by = {}; let lines = [];
function walk(m, off) {
  let src = 0;
  m.mappings.split(';').forEach((ln, li0) => {
    const li = li0 + off.line; const L = lines[li] || ''; let col = li0 === 0 ? off.column : 0; const segs = [];
    for (const s of ln.split(',')) { if (!s) continue; const v = vlq(s); col += v[0]; if (v.length > 1) src += v[1]; segs.push([col, v.length > 1 ? src : -1]); }
    for (let i = 0; i < segs.length; i++) { const [c, s] = segs[i]; const end = i + 1 < segs.length ? segs[i + 1][0] : L.length; const k = s < 0 ? '(unmapped)' : m.sources[s]; by[k] = (by[k] || 0) + Math.max(0, end - c); }
  });
}
for (const file of args) { lines = fs.readFileSync(file, 'utf8').split('\n'); const map = JSON.parse(fs.readFileSync(file + '.map', 'utf8'));
  if (map.sections) for (const sec of map.sections) walk(sec.map, sec.offset); else walk(map, { line: 0, column: 0 }); }
const group = (p) => { const m = p.match(/node_modules\/((?:@[^/]+\/)?[^/]+)/); if (m) return 'npm:' + m[1]; const a = p.match(/\/app\/frontend\/((?:src|app)\/[^/]+(?:\/[^/]+)?)/); return a ? a[1] : p.slice(-60); };
const g = {}; for (const [k, v] of Object.entries(by)) g[group(k)] = (g[group(k)] || 0) + v;
const tot = Object.values(g).reduce((a, b) => a + b, 0);
console.log('total KB raw', Math.round(tot / 1024));
for (const [k, v] of Object.entries(g).sort((a, b) => b[1] - a[1]).slice(0, Number(TOP))) console.log(String(Math.round(v / 1024)).padStart(5), k);
