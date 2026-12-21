// Phase 76 gallery check (Q-7602): runs the app's own face fit (src/keyfact/fit.ts) over EVERY live face spec
// (read through the app's API, the same payload the app gets) on every surface that shows a face, at 340 and 430 wide,
// then lays each fitted face's text out in Chromium with the real Geist fonts at the chosen sizes and checks the block
// fits its room (no overflow) and no word sticks out. Usage: node gallery_check.mjs [faces.json]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');

const TMP = '/tmp/p76/kf'; fs.mkdirSync(TMP, { recursive: true });
fs.copyFileSync('/app/frontend/src/keyfact/widths.ts', `${TMP}/widths.ts`);
fs.writeFileSync(`${TMP}/fit.ts`, fs.readFileSync('/app/frontend/src/keyfact/fit.ts', 'utf8').replace('from "./widths"', 'from "./widths.ts"'));
const { faceSpec, fitFace, CHIP_PX, CHIP_PY } = await import(`${TMP}/fit.ts`);

let faces = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) : null;
if (!faces) {
  const B = 'http://127.0.0.1:8001/api', get = async (p) => (await fetch(B + p)).json();
  const ids = new Set();
  for (const ex of ['JEE', 'NEET']) JSON.stringify(await get(`/content/syllabus?exam=${ex}`), (k, v) => { if (v && v.subtopics && v.id) ids.add(v.id); return v; });
  const seen = new Map();
  for (const cid of ids) { const d = await get(`/witcards/chapter/${cid}`).catch(() => null); for (const c of d?.cards ?? []) if (c.figure?.family === 'cardface') seen.set(c.id, { id: c.id, chapter: cid, figure: c.figure, formula: !!c.formula_svg }); }
  faces = [...seen.values()];
  fs.writeFileSync('/tmp/p76/live_faces.json', JSON.stringify(faces));
}
// every surface's face box, from the same arithmetic as the screens
const stories = (W) => { const inner = Math.min(W - 24, 560) - 40; return [inner, Math.round((inner - 20) * (640 / 960)) + 22]; };
const important = (W, H, formula) => {
  const cardW = Math.min(W - 32, 560), inner = cardW - 32, cardH = Math.max(360, H - 111 - 60 - 8 - 64);
  const h = Math.round(cardH * 0.5) - 24 - (formula ? 60 : 0), fw = Math.min(inner, Math.floor(h * 1.5));
  return [fw, Math.floor(fw / 1.5)];
};
const ring = (W, H) => { const fw = W - 48 - (H < 760 ? 32 : 48); return [fw, Math.round(fw / 1.5)]; };
const SURF = [
  ['chapter-stories', (W) => stories(W)], ['important', (W, f) => important(W, 844, f)], ['important-short-640', (W, f) => important(W, 640, f)], ['ring-slide', (W) => ring(W, 844)],
];
const rows = [], items = [];
let malformed = 0;
for (const f of faces) {
  const spec = faceSpec(f.figure);
  if (!spec) { malformed++; continue; }
  for (const W of [340, 430]) for (const [name, box] of SURF) {
    const [w, h] = box(W, f.formula);
    const fit = fitFace(spec, w, h);
    rows.push({ id: f.id, surface: name, W, w, h, fit: !!fit, ts: fit?.term.size, bs: fit?.body.size });
    if (fit) items.push({ id: f.id, surface: name, W, w, h, spec, fit });
  }
}
// the real layout check in Chromium (React Native Web draws Text as pre-wrap / break-word blocks)
const font = (w) => `data:font/ttf;base64,${fs.readFileSync(`/app/frontend/assets/fonts/Geist-${w}.ttf`).toString('base64')}`;
const b = await chromium.launch();
const p = await b.newPage();
await p.setContent(`<style>${[400, 600, 700].map((w) => `@font-face{font-family:Geist-${w};src:url(${font(w)})}`).join('')}
  .t{white-space:pre-wrap;overflow-wrap:break-word;margin:0} .box{position:absolute;left:0;top:0}</style><div id=r></div>`);
await p.evaluate(() => Promise.all(['400', '600', '700'].map((w) => document.fonts.load(`16px Geist-${w}`))));
const bad = await p.evaluate(({ items, CHIP_PX, CHIP_PY }) => {
  const r = document.getElementById('r'), out = [];
  for (const it of items) {
    const { fit, spec } = it, cw = it.w - 2 - 2 * fit.pad;
    r.innerHTML = '';
    const box = document.createElement('div'); box.className = 'box'; box.style.width = cw + 'px'; r.appendChild(box);
    const t = document.createElement('div'); t.className = 't'; t.textContent = spec.term;
    Object.assign(t.style, { fontFamily: 'Geist-700', fontSize: fit.term.size + 'px', lineHeight: fit.term.line + 'px', letterSpacing: (-0.01 * fit.term.size) + 'px' });
    box.appendChild(t);
    let body;
    if (spec.chip) {
      const pill = document.createElement('div');
      Object.assign(pill.style, { display: 'inline-block', maxWidth: '100%', boxSizing: 'border-box', marginTop: fit.gap + 'px', padding: `${CHIP_PY}px ${CHIP_PX}px`, border: '1px solid red', borderRadius: '999px' });
      body = document.createElement('div'); body.className = 't'; body.textContent = spec.chip;
      Object.assign(body.style, { fontFamily: 'Geist-600', fontSize: fit.body.size + 'px', lineHeight: fit.body.line + 'px' });
      pill.appendChild(body); const wrap = document.createElement('div'); wrap.appendChild(pill); box.appendChild(wrap);
    } else {
      body = document.createElement('div'); body.className = 't'; body.textContent = spec.gist;
      Object.assign(body.style, { fontFamily: 'Geist-400', fontSize: fit.body.size + 'px', lineHeight: fit.body.line + 'px', marginTop: fit.gap + 'px' });
      box.appendChild(body);
    }
    // a word broken across two lines (not at its own hyphen, which is a normal line break) shows as one span with two boxes
    const words = (el) => { const txt = el.textContent; el.textContent = ''; txt.split(' ').forEach((wd, i) => { if (i) el.appendChild(document.createTextNode(' ')); wd.split(/(?<=[-\u2013/])/).forEach((part) => { const s = document.createElement('span'); s.textContent = part; el.appendChild(s); }); }); };
    words(t); words(body);
    const H = box.getBoundingClientRect().height;
    // a break between two letters / digits is a cut word; a break after punctuation (—, /, ), ]) is a normal line break
    const midWord = (s) => {
      const node = s.firstChild, txt = s.textContent, r = document.createRange(); let top = null;
      for (let i = 0; i < txt.length; i++) {
        r.setStart(node, i); r.setEnd(node, i + 1); const rc = r.getClientRects()[0]; if (!rc) continue;
        if (top !== null && rc.top > top + 2 && /[\p{L}\p{N}]/u.test(txt[i - 1]) && /[\p{L}\p{N}]/u.test(txt[i])) return true;
        top = rc.top;
      }
      return false;
    };
    const wordCut = [t, body].some((el) => [...el.querySelectorAll('span')].some((s) => s.getBoundingClientRect().right > el.getBoundingClientRect().right + 0.5 || (s.getClientRects().length > 1 && midWord(s))));
    const tLines = Math.round(t.getBoundingClientRect().height / fit.term.line), bLines = Math.round(body.getBoundingClientRect().height / fit.body.line);
    if (H > fit.avail + 0.5 || wordCut || tLines > fit.term.lines || bLines > fit.body.lines) out.push({ id: it.id, surface: it.surface, W: it.W, H: Math.round(H), avail: fit.avail, tLines, est: fit.term.lines, bLines, estB: fit.body.lines, wordCut });
  }
  return out;
}, { items, CHIP_PX, CHIP_PY });
await b.close();
const sum = {};
for (const r of rows) {
  const k = `${r.surface} @${r.W}`; const s = (sum[k] ??= { faces: 0, live: 0, fallback: 0, overflow: 0, box: `${r.w}x${r.h}`, termMin: 99, bodyMin: 99, atFloor: 0 });
  s.faces++; if (r.fit) { s.live++; s.termMin = Math.min(s.termMin, r.ts); s.bodyMin = Math.min(s.bodyMin, r.bs); if (r.ts === 18 || r.bs === 13) s.atFloor++; } else s.fallback++;
}
for (const x of bad) sum[`${x.surface} @${x.W}`].overflow++;
const res = { specs: faces.length, malformed, summary: sum, overflowSamples: bad.slice(0, 20), fallbackSamples: rows.filter((r) => !r.fit).slice(0, 30).map((r) => `${r.surface}@${r.W} ${r.id}`) };
fs.writeFileSync('/app/memory/product/phase76/gallery_check.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1).slice(0, 4000));
