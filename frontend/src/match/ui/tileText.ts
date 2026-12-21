// Phase 94b v2: tile text layout WITHOUT automatic mid-word hyphenation. Lines break only at spaces, right after an
// explicit hyphen/dash/minus inside a word ("non-|contact", "Electron−|Proton"), or at an authored soft hyphen (U+00AD,
// shown as "-" only when the line breaks there). Same Geist width table as the content gate.
// v4.2: SHAPE-aware. Cells are 1:1; facts are rounded squares (r = 0.2 side) with corner marks, anchors are circles
// (or, when a circle can't hold the text at 12 px, rounded squares) with a top cap row. Every line gets its own width -
// the chord of the circle / the rounded corner / the mark beside it at that line's height - so text never touches the
// curve. Order per tile: whole words 15 -> 12 px; explicit-hyphen/minus breaks; whole words at 12 px condensed (>= 0.72);
// soft-hyphen breaks; last resort under 12 px (a content-gate gap, see report). Pure TS.
import { CHARS, W600 } from "../../keyfact/widths";

const IDX = new Map<string, number>();
[...CHARS].forEach((c, i) => IDX.set(c, i));
const em = (ch: string) => { if (ch === "\u20D7") return 0; /* the vector arrow is drawn above its letter */ if (ch === "\u00AD") ch = "-"; /* measured as the hyphen it may print (conservative) */ const i = IDX.get(ch); if (i === undefined) return 0.75; const v = W600[i]; return v < 0 ? (-v / 1000) * 1.15 : v / 1000; };
export const textWidth = (s: string, size: number, ls = 0) => { let e = 0, n = 0; for (const c of s) { e += em(c); n++; } return e * size + ls * n; };

export const LINE = 1.18;
// v5.2 (owner: "font thoda chota"): the tile text tops out at 12.5 px (was 15; -17 %), so short tiles read calm, near the
// reference's proportion; long texts still step down to the 12 px floor. The freed room goes to inner padding (PAD).
const SIZES = [12.5, 12], SAFE = 1, M = 2.5, MV = 1.5; // M: border + rim, the least side margin; MV: top/bottom (the ink sits a further 0.12 em in)
const SHY = "\u00AD";
const HARD = /(?<=[-–—−])/, SOFT = /(?<=[-–—−\u00AD])/; // split AFTER a hyphen, dash or minus (then also a soft hyphen); the mark stays at the line end
const show = (l: string) => (l.endsWith(SHY) ? l.slice(0, -1) + "-" : l).split(SHY).join(""); // a soft hyphen prints only at a break

/** s: side; circle or rounded square (r = 0.2 s); wide: the face's width factor (bold anchors ~1.06); max: lines;
 *  cap: a reserved top row (circle anchors) - the text block starts below it; mark: corner marks [top, bottom, inset];
 *  inline: the symbol sits inline before line 1 instead (a fact the corner symbol would push under 12 px). */
export type Shape = { s: number; pad?: number; r?: number; circle?: boolean; wide?: number; max: number; cap?: number; mark?: [number, number, number]; inline?: number };
export type TileText = { size: number; ls: number; lines: string[]; squeeze: number; widths: number[]; top: number; at?: number }; // at: the line the inline badge sits on

/** The usable width (px) for a line whose box spans y0..y1 (tile coordinates). */
function avail(sh: Shape, y0: number, y1: number, size: number) {
  const k = 0.12 * size, s = sh.s; y0 += k; y1 -= k; // the ink, not the leading
  let m: number;
  const pad = sh.pad ?? 0; // v5.2: the comfortable inset, on top of the rim margin
  if (sh.circle) { const R = s / 2, dy = Math.max(Math.abs(y0 - R), Math.abs(y1 - R)); m = dy >= R ? R : R - Math.sqrt(R * R - dy * dy) + M + pad; }
  else {
    const r = (sh.r ?? 0.2) * s, d = Math.min(y0, s - y1); // v5.1: the squircle's corner radius (fraction of the side)
    m = Math.max(M, d < r ? r - Math.sqrt(r * r - (r - d) ** 2) + 1.5 : 0) + pad;
    if (sh.mark && y0 < sh.mark[1] && y1 > sh.mark[0]) m = Math.max(m, sh.mark[2] + pad); // centred lines: a mark on one side costs both
  }
  return Math.max(0, s - 2 * m);
}

/** Candidate tops for a block of height h: centred in the tile (kept below the cap), and just below the corner marks. */
function tops(sh: Shape, h: number, vec: number) {
  const pv = (sh.pad ?? 0) * 0.75, lo = (sh.cap === undefined ? MV : sh.cap + vec) + pv, hi = sh.s - MV - pv - h; // vec: a vector arrow above line 1 must clear the cap row
  if (hi < lo - 0.01) return [];
  const c = Math.min(hi, Math.max(lo, (sh.s - h) / 2)), out = [c];
  if (sh.mark && sh.mark[1] + 0.5 > c && sh.mark[1] + 0.5 <= hi) out.push(sh.mark[1] + 0.5);
  return out;
}

function wrap(text: string, size: number, W: number[], ls: number, punct: 0 | 1 | 2, force: boolean): string[] | null {
  const out: string[] = [], maxW = Math.max(...W), at = (i: number) => W[Math.min(i, W.length - 1)];
  let cur = "";
  const fits = (s: string, w: number) => textWidth(s, size, ls) <= w - SAFE;
  for (const word of (text || "").split(/\s+/).filter(Boolean)) {
    let pieces = [word];
    if (!fits(word, maxW)) {
      if (punct) pieces = word.split(punct === 1 ? HARD : SOFT).filter(Boolean);
      if (pieces.some((pc) => !fits(pc, maxW)) && !force) return null;
    }
    pieces.forEach((pc, i) => {
      const join = i === 0 ? (cur ? cur + " " + pc : pc) : cur + pc; // pieces of one word join without a space
      if (cur && fits(join, at(out.length))) cur = join;
      else { if (cur) out.push(cur); cur = pc; }
    });
  }
  if (cur) out.push(cur);
  if (!force && out.some((l, i) => !fits(l, at(i)))) return null;
  return out;
}

type Lay = { lines: string[]; widths: number[]; top: number; at?: number };
/** Every (line count, top, inline-badge line) layout of src at this size; the first that fits, or (force) the least condensed. */
function lay(sh: Shape, src: string, size: number, ls: number, punct: 0 | 1 | 2, force: boolean): (Lay & { sq: number }) | null {
  const wide = sh.wide ?? 1, lh = size * LINE, vec = src.includes("\u20D7") ? 0.3 * size : 0;
  let best: (Lay & { sq: number }) | null = null;
  for (let n = 1; n <= sh.max; n++) for (const top of tops(sh, n * lh, vec)) for (let j = 0; j < (sh.inline ? n : 1); j++) {
    const widths = Array.from({ length: n }, (_, i) => avail(sh, top + i * lh, top + (i + 1) * lh, size) - (sh.inline && i === j ? sh.inline : 0));
    const lines = wrap(src, size, widths.map((w) => w / wide), ls, punct, force);
    if (!lines || lines.length !== n) continue;
    const at = sh.inline ? j : undefined;
    const sq = Math.min(1, ...lines.map((l, i) => (widths[i] - SAFE) / (textWidth(l, size, ls) * wide)));
    if (!force) return { lines, widths, top, at, sq: 1 };
    if (!best || sq > best.sq) best = { lines, widths, top, at, sq };
  }
  return best;
}

const cache = new Map<string, TileText>();
/** The largest size (and loosest tracking) at which the text fits the shape with no mid-word break. */
export function fitTileText(text: string, sh: Shape): TileText {
  const key = `${text}|${sh.s}|${sh.pad ?? 0}|${sh.r ?? 0.2}|${sh.circle ? 1 : 0}|${sh.wide}|${sh.max}|${sh.cap}|${sh.mark}|${sh.inline}`;
  const hit = cache.get(key);
  if (hit) return hit;
  if (cache.size > 600) cache.clear();
  // v5.2: first with the comfortable inner padding (only a clean fit: >= 12 px, not condensed); else exactly as before
  const r = (sh.pad === undefined ? fit({ ...sh, pad: padOf(sh.s) }, text, true) : null) ?? fit(sh, text, false)!;
  cache.set(key, r);
  return r;
}

export const padOf = (s: number) => Math.max(2, s * 0.04);

function fit(sh: Shape, text: string, clean: boolean): TileText | null {
  const plain = text.split(SHY).join("");
  const pass = (src: string, punct: 0 | 1 | 2): TileText | null => {
    for (const size of SIZES) for (const ls of size === 12 ? [0, -0.25, -0.5] : [0]) {
      const l = lay(sh, src, size, ls, punct, false);
      if (l) return { size, ls, lines: l.lines.map(show), squeeze: 1, widths: l.widths, top: l.top, at: l.at };
    }
    return null;
  };
  const cond = (): TileText | null => { const l = lay(sh, plain, 12, -0.5, 1, true); return l && l.sq >= 0.72 ? { size: 12, ls: -0.5, lines: l.lines, squeeze: l.sq, widths: l.widths, top: l.top, at: l.at } : null; };
  if (clean) return pass(plain, 0) ?? pass(plain, 1) ?? (plain !== text ? pass(text, 2) : null);
  const r = pass(plain, 0) ?? pass(plain, 1) ?? cond() ?? (plain !== text ? pass(text, 2) : null);
  if (r) return r;
  let out: TileText | null = null;
  for (const size of [12, 11.5, 11, 10.5, 10]) { // last resort: under 12 px, the least condensed layout
    const l = lay(sh, text, size, -0.5, 2, true);
    if (l) out = { size, ls: -0.5, lines: l.lines.map(show), squeeze: l.sq, widths: l.widths, top: l.top, at: l.at };
    if (out && out.squeeze >= 0.8) return out;
  }
  return out ?? { size: 10, ls: -0.5, lines: [plain], squeeze: 0.5, widths: [sh.s - 2 * M], top: (sh.s - 10 * LINE) / 2, at: sh.inline ? 0 : undefined };
}

/** v4.2: the anchor may be a circle when its text fits one at >= 12 px (condensed >= 0.72 allowed, as for every tile). */
export const fitsAt12 = (t: TileText) => t.size >= 12 && t.squeeze >= 0.72;

export const BOLD = 1.06; // anchors are set in Geist Bold, ~6 % wider than the semibold width table
export const COUNT = 9; // the anchor's k/n count (px)
/** The marks' geometry for a tile of side s: corner offset o, symbol size sz, the circle cap row's top and height. */
export const marks = (s: number, r = 0.2) => ({ o: Math.max(4, s * (0.07 + (r - 0.2) * 0.45)), sz: Math.round(Math.min(11, Math.max(8, s * 0.12))), cap: Math.max(3, s * 0.05), row: Math.max(9, Math.round(s * 0.12)) });
export const FROST_D = 11; // the frost countdown dot (facts, top-right)
export const ring = (s: number) => marks(s).sz + 3; // the square anchor's ring badge (its symbol inside)

/** The text shape of a tile. Facts: a rounded square with corner marks - symbol top-left (L1-20), frost dot top-right
 *  ("corner"); when that costs the 12 px floor the marks sit inline before the line with the most room ("inline"), and
 *  as a last step they are left out (the hue and the frost rim still show; "none"). Anchors: a circle (<= 3 lines) under
 *  a small cap row (symbol + k/n), or - when the circle can't hold the text at 12 px - a rounded square (<= 4 lines)
 *  with its symbol in a ring badge inline. */
export function shapeOf(kind: "corner" | "inline" | "none" | "circle" | "square", s: number, sym = false, frost = false, r = 0.2): Shape {
  const m = marks(s, r);
  if (kind === "circle") return { s, circle: true, wide: BOLD, max: 3, cap: m.cap + m.row + 0.5 };
  if (kind === "square") return { s, r, wide: BOLD, max: 4, inline: ring(s) + 2 };
  if (kind === "none" || (!sym && !frost)) return { s, r, max: 4 };
  if (kind === "inline") return { s, r, max: 4, inline: (sym ? m.sz + 2 : 0) + (frost ? FROST_D + 2 : 0) };
  const w = Math.max(sym ? m.sz : 0, frost ? FROST_D : 0);
  return { s, r, max: 4, mark: [m.o, m.o + w, m.o + w + 1.5] };
}

export type Badges = "corner" | "inline" | "none";
/** A fact's layout and where its marks (symbol, frost dot) show. */
/** v5.1 "jelly": facts are puffy squircles (r = 0.32 side) whenever the text keeps 12 px there; a long fact steps down to
 *  r 0.26, then the v4.2 0.2 - so the puffier shape never costs the 12 px floor or a gated fact. */
export const RADII = [0.32, 0.26, 0.2] as const;
export function factFit(text: string, s: number, sym: boolean, frost: boolean): { marks: Badges; fit: TileText; r: number } {
  for (const k of ["corner", "inline", "none"] as const) for (const r of RADII) { // the marks first (a learning hint), then puffiness
    const f = fitTileText(text, shapeOf(k, s, sym, frost, r));
    if (fitsAt12(f) || (!sym && !frost && r === 0.2)) return { marks: k, fit: f, r };
  }
  return { marks: "corner", fit: fitTileText(text, shapeOf("corner", s, sym, frost)), r: 0.2 };
}

/** An anchor's layout: the circle when it fits at >= 12 px, else the rounded square - its ring badge inline, or in a
 *  top cap row; Geist Bold, and only if neither keeps 12 px, semibold (the ring badge, glow and rim still mark it). */
export function anchorFit(text: string, s: number): { circle: boolean; cap: boolean; semi: boolean; fit: TileText; r: number } {
  const c = fitTileText(text, shapeOf("circle", s));
  if (fitsAt12(c)) return { circle: true, cap: true, semi: false, fit: c, r: 0.5 };
  let best: { circle: boolean; cap: boolean; semi: boolean; fit: TileText; r: number } | null = null;
  for (const rr of RADII) for (const wide of [BOLD, 1]) for (const cap of [false, true]) {
    const fit = fitTileText(text, cap ? { s, r: rr, wide, max: 4, cap: marks(s).cap + ring(s) + 0.5 } : { ...shapeOf("square", s, false, false, rr), wide });
    const r = { circle: false, cap, semi: wide === 1, fit, r: rr };
    if (fitsAt12(fit)) return r;
    if (!best || fit.size > best.fit.size) best = r;
  }
  return best!;
}

/** The first right-hand corner (top, then bottom) where a w x h badge clears every laid-out line. */
export function freeCorner(t: TileText, s: number, w: number, h: number, wide: number, inline = 0): "tr" | "br" | null {
  const o = marks(s).o, lh = t.size * LINE;
  const clear = (y0: number) => t.lines.every((l, i) => {
    const a = t.top + i * lh, b = a + lh;
    if (b - 0.12 * t.size <= y0 || a + 0.12 * t.size >= y0 + h) return true;
    const lw = Math.min(t.widths[i], textWidth(l, t.size, t.ls) * wide) + (i === t.at ? inline : 0);
    return (s - lw) / 2 >= o + w + 1;
  });
  return clear(o) ? "tr" : clear(s - o - h) ? "br" : null;
}
