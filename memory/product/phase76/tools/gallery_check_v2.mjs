// Phase 76 v2 gallery check (anti-duplication layouts). Runs the app's own fit (src/keyfact/fit.ts and the deck's
// src/witcards/fit.ts) over EVERY live face spec, read through the app's API, at 340 and 430 wide:
//   chapter-stories: the hero panel (label + chip hero, or label + gist takeaway), the term never repeated;
//   important (844 and 640 tall): chip faces -> the hero panel in the image's 3:2 box; gist faces -> the slim strip,
//     with the title + gist fitted in the room the strip leaves (shown whole or not, before vs after).
// Then every fitted hero panel's text is laid out in Chromium with the real Geist fonts at the chosen sizes (the
// superscripts as raised smaller spans) to check that the block fits its room, no word sticks out or is broken.
// Usage: node gallery_check_v2.mjs [faces.json]
import { createRequire } from 'module';
import fs from 'fs';
const require = createRequire('/usr/lib/node_modules/');
const { chromium } = require('@playwright/test');

const TMP = '/tmp/p76/kf2'; fs.mkdirSync(TMP, { recursive: true });
fs.copyFileSync('/app/frontend/src/keyfact/widths.ts', `${TMP}/widths.ts`);
fs.writeFileSync(`${TMP}/fit.ts`, fs.readFileSync('/app/frontend/src/keyfact/fit.ts', 'utf8').replace('from "./widths"', 'from "./widths.ts"'));
fs.writeFileSync(`${TMP}/cardfit.ts`, fs.readFileSync('/app/frontend/src/witcards/fit.ts', 'utf8').replace(/^import type .*$/m, ''));
const { faceSpec, fitFace, chipParts, heroBreaks, repeatsFormula, TAKE_BAR, TAKE_GAP } = await import(`${TMP}/fit.ts`);
const { fitCard } = await import(`${TMP}/cardfit.ts`);

let faces = process.argv[2] ? JSON.parse(fs.readFileSync(process.argv[2], 'utf8')) : null;
if (!faces) {
  const B = 'http://127.0.0.1:8001/api', get = async (p) => (await fetch(B + p)).json();
  const ids = new Set();
  for (const ex of ['JEE', 'NEET']) JSON.stringify(await get(`/content/syllabus?exam=${ex}`), (k, v) => { if (v && v.subtopics && v.id) ids.add(v.id); return v; });
  const seen = new Map();
  for (const cid of ids) { const d = await get(`/witcards/chapter/${cid}`).catch(() => null); for (const c of d?.cards ?? []) if (c.figure?.family === 'cardface') seen.set(c.id, { id: c.id, chapter: cid, figure: c.figure, formula: !!c.formula_svg, svg: c.formula_svg || '', title: c.title, core: c.core, gist: c.gist }); }
  faces = [...seen.values()];
  fs.writeFileSync('/tmp/p76/live_faces_v2.json', JSON.stringify(faces));
}
// the screens' own arithmetic (ChapterViewer card width, important.tsx card height, CardFace deckFigH / DeckFace)
const STRIP_H = 44, FORMULA_H = 52;
const stories = (W) => { const inner = Math.min(W - 24, 560) - 40; return [inner, Math.round((inner - 20) * (640 / 960)) + 22]; };
const deck = (W, H) => { const cardW = Math.min(W - 32, 560); return { cardW, inner: cardW - 32, cardH: Math.max(360, H - 111 - 60 - 8 - 64) }; };
const deckBox = (W, H, formula) => { const { inner, cardH } = deck(W, H); const h = Math.round(cardH * 0.5) - 24 - (formula ? 60 : 0), fw = Math.min(inner, Math.floor(h * 1.5)); return [fw, Math.floor(fw / 1.5)]; };
const rows = [], items = [], strips = [];
let malformed = 0;
for (const f of faces) {
  const spec = faceSpec(f.figure);
  if (!spec) { malformed++; continue; }
  for (const W of [340, 430]) {
    const [sw, sh] = stories(W);
    const dup = repeatsFormula(spec, f.svg); // the chip repeats the card's typeset formula: the slim strip
    const sf = dup ? null : fitFace(spec, sw, sh);
    rows.push({ id: f.id, surface: 'chapter-stories', kind: spec.chip ? 'chip' : 'gist', W, w: sw, h: dup ? STRIP_H : sh, fit: dup || !!sf, strip: dup, bs: sf?.body.size });
    if (sf) items.push({ id: f.id, surface: 'chapter-stories', W, w: sw, spec, fit: sf });
    for (const H of [844, 640]) {
      const surface = H === 844 ? 'important' : 'important-640';
      if (spec.chip && !dup) {
        const [w, h] = deckBox(W, H, f.formula);
        const df = fitFace(spec, w, h);
        rows.push({ id: f.id, surface, kind: 'chip', W, w, h, fit: !!df, bs: df?.body.size });
        if (df) items.push({ id: f.id, surface, W, w, spec, fit: df });
      } else {
        // a gist face, or a chip repeating the formula: the strip always fits; what matters is that the title + gist now
        // fit whole in the room it leaves
        const { cardW, cardH } = deck(W, H);
        const figH = STRIP_H + 28 + (f.formula ? FORMULA_H + 8 : 0);
        const core = f.gist || f.core, maxL = f.gist ? 5 : 4;
        const before = fitCard({ title: f.title, core }, cardW, Math.round(cardH * 0.5), maxL), after = fitCard({ title: f.title, core }, cardW, cardH - figH - 1, maxL, true);
        rows.push({ id: f.id, surface, kind: spec.chip ? 'chip' : 'gist', W, w: cardW - 32, h: STRIP_H, fit: true, strip: true });
        strips.push({ id: f.id, kind: spec.chip ? 'chip' : 'gist', surface, W, wholeBefore: before.shown === core, wholeAfter: after.shown === core, titleBefore: before.title.size, titleAfter: after.title.size, coreBefore: before.core.size, coreAfter: after.core.size });
      }
    }
  }
}
// the real layout check in Chromium
const font = (w) => `data:font/ttf;base64,${fs.readFileSync(`/app/frontend/assets/fonts/Geist-${w}.ttf`).toString('base64')}`;
const b = await chromium.launch();
const p = await b.newPage();
await p.setContent(`<style>${[400, 600, 700].map((w) => `@font-face{font-family:Geist-${w};src:url(${font(w)})}`).join('')}
  .t{white-space:pre-wrap;overflow-wrap:break-word;margin:0} .box{position:absolute;left:0;top:0}</style><div id=r></div>`);
await p.evaluate(() => Promise.all(['400', '600', '700'].map((w) => document.fonts.load(`16px Geist-${w}`))));
const payload = items.map((it) => ({ ...it, parts: it.spec.chip ? chipParts(it.spec.chip).map((pt) => (pt.sup ? pt : { ...pt, text: heroBreaks(pt.text) })) : null }));
const bad = await p.evaluate(({ items, TAKE_BAR, TAKE_GAP }) => {
  const r = document.getElementById('r'), out = [];
  for (const it of items) {
    const { fit, spec } = it;
    const cw = it.w - 2 - 2 * fit.pad - (spec.chip ? 0 : TAKE_BAR + TAKE_GAP);
    r.innerHTML = '';
    const box = document.createElement('div'); box.className = 'box'; box.style.width = cw + 'px'; r.appendChild(box);
    const t = document.createElement('div'); t.className = 't';
    Object.assign(t.style, { fontFamily: spec.chip ? 'Geist-700' : fit.body.weight === 400 ? 'Geist-400' : 'Geist-600', fontSize: fit.body.size + 'px', lineHeight: fit.body.line + 'px', letterSpacing: spec.chip ? (-0.01 * fit.body.size) + 'px' : '0' });
    box.appendChild(t);
    // words as spans (split after a hyphen / slash, a normal line break), superscripts as raised smaller spans
    const sup = Math.round(fit.body.size * 0.62);
    const addText = (txt, isSup) => txt.split(/( )/).forEach((piece) => {
      if (piece === ' ') { t.appendChild(document.createTextNode(' ')); return; }
      piece.split(/(?<=[-\u2013/])/).forEach((part) => { if (!part) return; const s = document.createElement('span'); s.textContent = part; if (isSup) Object.assign(s.style, { fontSize: sup + 'px', lineHeight: sup + 'px', verticalAlign: 'super' }); t.appendChild(s); });
    });
    if (it.parts) it.parts.forEach((pt) => addText(pt.text, pt.sup)); else addText(spec.gist, false);
    const H = box.getBoundingClientRect().height;
    const midWord = (s) => {
      const node = s.firstChild, txt = s.textContent, rg = document.createRange(); let top = null;
      for (let i = 0; i < txt.length; i++) {
        rg.setStart(node, i); rg.setEnd(node, i + 1); const rc = rg.getClientRects()[0]; if (!rc) continue;
        if (top !== null && rc.top > top + 2 && /[\p{L}\p{N}]/u.test(txt[i - 1]) && /[\p{L}\p{N}]/u.test(txt[i])) return true;
        top = rc.top;
      }
      return false;
    };
    // a superscript glued to its base (no space between) must stay on the base's line: check base+sup pairs too
    const spans = [...t.querySelectorAll('span')];
    const glued = spans.some((s, i) => i && s.style.verticalAlign === 'super' && s.previousSibling === spans[i - 1] && Math.abs(s.getBoundingClientRect().bottom - spans[i - 1].getBoundingClientRect().bottom) > fit.body.line * 0.6);
    const wordCut = glued || spans.some((s) => s.getBoundingClientRect().right > t.getBoundingClientRect().right + 0.5 || (s.getClientRects().length > 1 && midWord(s)));
    const n = Math.round(t.getBoundingClientRect().height / fit.body.line);
    if (H > fit.avail + 0.5 || wordCut || n > fit.body.lines) out.push({ id: it.id, kind: spec.chip ? 'chip' : 'gist', surface: it.surface, W: it.W, H: Math.round(H), avail: fit.avail, n, est: fit.body.lines, wordCut });
  }
  return out;
}, { items: payload, TAKE_BAR, TAKE_GAP });
await b.close();
const sum = {};
for (const r of rows) {
  const k = `${r.surface} @${r.W} (${r.kind})`;
  const s = (sum[k] ??= { faces: 0, panel: 0, strip: 0, fallback: 0, overflow: 0, box: `${r.w}x${r.h}`, sizeMin: 99, sizeMax: 0 });
  s.faces++;
  if (r.strip) s.strip++; else if (r.fit) { s.panel++; s.sizeMin = Math.min(s.sizeMin, r.bs); s.sizeMax = Math.max(s.sizeMax, r.bs); } else s.fallback++;
}
for (const x of bad) sum[`${x.surface} @${x.W} (${x.kind})`].overflow++;
const stripSum = {};
for (const s of strips) {
  const k = `${s.surface} @${s.W} (${s.kind})`; const o = (stripSum[k] ??= { gistFaces: 0, gistWholeBefore: 0, gistWholeAfter: 0, titleSizeUp: 0, coreSizeUp: 0 });
  o.gistFaces++; if (s.wholeBefore) o.gistWholeBefore++; if (s.wholeAfter) o.gistWholeAfter++; if (s.titleAfter > s.titleBefore) o.titleSizeUp++; if (s.coreAfter > s.coreBefore) o.coreSizeUp++;
}
const res = { specs: faces.length, malformed, summary: sum, deckGistStrip: stripSum, overflowSamples: bad.slice(0, 20), fallbackSamples: rows.filter((r) => !r.fit).slice(0, 30).map((r) => `${r.surface}@${r.W} ${r.id}`) };
fs.writeFileSync('/app/memory/product/phase76/gallery_check_v2.json', JSON.stringify(res, null, 1));
console.log(JSON.stringify(res, null, 1).slice(0, 5000));
