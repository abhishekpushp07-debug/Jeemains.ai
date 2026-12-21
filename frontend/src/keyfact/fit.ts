// Phase 76 (REQ-7601, REQ-7606, REQ-7607, REQ-7613): the key-fact face's text fit, pure and synchronous, so a face
// is laid out on its first frame (no measuring pass) and the gallery script can run the same code over every live
// spec. Widths come from Geist's own advance widths (widths.ts), rounded up; a glyph Geist lacks counts 15 % wider,
// an unknown one 0.75 em. Lines are wrapped greedily at spaces only and a word wider than the line never fits, so a
// word is never broken. Sizes step down together to the floors (term 18, gist / chip 13); nothing fits -> null and
// the caller shows the existing face image instead. Never cut, never ellipsized.
import { CHARS, W400, W600, W700 } from "./widths";

export type FaceSubject = "phy" | "chem" | "math" | "bio";
export type FaceSpec = { term: string; chip: string; gist: string; subject: FaceSubject; kind: string };
export type FaceFit = {
  pad: number; orb: number; label: number; gapHead: number; gap: number; avail: number;
  /** null in the "hero" layout (the surface shows the card's title outside the panel, so the term is not repeated) */
  term: { size: number; line: number; lines: number } | null;
  body: { kind: "chip" | "gist"; size: number; line: number; lines: number; weight?: 400 | 600 };
  height: number; // the text block's estimated height (<= avail)
};

export const TERM_FLOOR = 18, BODY_FLOOR = 13;
export const CHIP_PX = 14, CHIP_PY = 7; // the chip pill's inner padding (its 1 px rim on top)
export const HERO_CHIP_FLOOR = 16, TAKEAWAY_FLOOR = 16; // the hero layout: larger than the body text (15) below the panel
export const TAKE_BAR = 3, TAKE_GAP = 12; // the takeaway's glowing accent bar and its gap to the text
const SUBJECTS = new Set(["phy", "chem", "math", "bio"]);
const clean = (v: unknown) => (typeof v === "string" ? v.replace(/\s+/g, " ").trim() : "");

/** A card figure's live face spec, or null (not a card face, or malformed: no term, unknown subject, no chip and no gist). */
export function faceSpec(fig?: { family?: string; spec?: unknown } | null): FaceSpec | null {
  if (!fig || fig.family !== "cardface" || !fig.spec || typeof fig.spec !== "object") return null;
  const s = fig.spec as Record<string, unknown>;
  const term = clean(s.term), chip = clean(s.chip), gist = clean(s.gist), subject = clean(s.subject);
  if (!term || !SUBJECTS.has(subject) || (!chip && !gist)) return null;
  return { term, chip, gist, subject: subject as FaceSubject, kind: chip ? clean(s.chip_kind).toLowerCase() : "" };
}

/** Phase 76 v2: does the chip repeat the card's own typeset formula (shown on the same screen)? The formula SVG names
 *  its glyphs by code point (href="#TEX-I-1D707" = math italic mu), so its text is read back from them. A number chip
 *  repeats it when every number in the chip is in the formula; any other chip when at least half its letters and
 *  digits are (biased towards "repeats": the formula is on screen either way, so nothing is lost). */
const alnum = (s: string) => [...s.normalize("NFKC").toLowerCase()].filter((c) => /[\p{L}\p{N}]/u.test(c));
export function repeatsFormula(spec: FaceSpec, svg?: string | null): boolean {
  if (!spec.chip || !svg) return false;
  const glyphs = [...svg.matchAll(/href="#TEX-[A-Z0-9]+-([0-9A-F]+)"/g)].map((m) => String.fromCodePoint(parseInt(m[1], 16))).join("").normalize("NFKC");
  if (!glyphs) return false;
  if (spec.kind === "number") {
    const runs = spec.chip.normalize("NFKC").match(/\d+(?:\.\d+)?/g);
    return !!runs && runs.every((r) => glyphs.includes(r));
  }
  const c = alnum(spec.chip);
  if (!c.length) return false;
  const pool = new Map<string, number>();
  for (const g of alnum(glyphs)) pool.set(g, (pool.get(g) ?? 0) + 1);
  let hit = 0;
  for (const ch of c) { const n = pool.get(ch) ?? 0; if (n) { hit += 1; pool.set(ch, n - 1); } }
  return hit / c.length >= 0.5;
}

/** Phase 76 v2: the small label above the hero (the term is not repeated): from `chip_kind`, else KEY IDEA. */
export function faceLabel(spec: FaceSpec): string {
  if (!spec.chip) return "KEY IDEA";
  const k = spec.kind;
  if (k === "formula" || k === "symbol") return "KEY FORMULA";
  if (k === "number") return "KEY NUMBER";
  if (k === "contrast" || (k === "noun" && / vs\.? /i.test(spec.chip))) return "KEY CONTRAST";
  return "KEY IDEA";
}

/** Caret notation in a chip ("S = CA^Z", "e^(-Eₐ/RT)", "x^{2n}") as text + superscript parts. Only a short exponent
 *  (letters, digits, signs, at most 12 characters, no spaces; braces or one pair of brackets optional, the brackets
 *  then dropped) becomes a superscript; any other caret stays as written. */
export type ChipPart = { text: string; sup: boolean };
const SUP = /\^(?:\{([^{}\s]{1,12})\}|\(((?:[^()\s]|\([^()\s]{1,8}\)){1,12})\)|([+\-−]?[\p{L}\p{N}°′]{1,4}))/gu;
export function chipParts(chip: string): ChipPart[] {
  const out: ChipPart[] = [];
  let at = 0;
  for (const m of chip.matchAll(SUP)) {
    const sup = m[1] ?? m[2] ?? m[3];
    if (!sup || !/[\p{L}\p{N}°′]/u.test(sup)) continue;
    if (m.index > at) out.push({ text: chip.slice(at, m.index), sup: false });
    out.push(sup === "°" || sup === "′" ? { text: sup, sup: false } : { text: sup.replace(/-/g, "−"), sup: true }); // a degree sign is raised already
    at = m.index + m[0].length;
  }
  if (at < chip.length) out.push({ text: chip.slice(at), sup: false });
  return out;
}
/** The chip as shown (the carets taken out), for the fit and the screen reader. */
export const chipShown = (chip: string) => chipParts(chip).map((p) => p.text).join("");
export const chipSpoken = (chip: string) => chipParts(chip).map((p) => (p.sup ? ` to the power ${p.text} ` : p.text)).join("").replace(/\s+/g, " ").trim();

const IDX = new Map<string, number>();
[...CHARS].forEach((c, i) => IDX.set(c, i));
const em = (ch: string, t: number[]) => {
  const i = IDX.get(ch);
  if (i === undefined) return 0.75;
  const v = t[i];
  return v < 0 ? (-v / 1000) * 1.15 : v / 1000;
};
const width = (s: string, t: number[], size: number) => { let e = 0; for (const ch of s) e += em(ch, t); return e * size; };

/** Lines the text takes at this size and line width (Infinity when a single word is wider than the line). A ZWSP
 *  (U+200B) is a break opportunity of no width (the hero chip's breaks after = + − × / in a formula with no spaces);
 *  `hyphens`: a hyphen between two letters is one too (a text box breaks "hypothalamic-pituitary" after the hyphen). */
export function lines(text: string, t: number[], size: number, max: number, hyphens = false) {
  const space = em(" ", t) * size;
  let n = 1, cur = -1;
  for (const word of text.split(" ")) {
    word.split(hyphens ? /(?<=[a-z]-)(?=[a-z])|\u200B/i : ZWSP).forEach((part, i) => {
      const w = width(part, t, size), gap = i ? 0 : space;
      if (w > max) n = Infinity;
      else if (cur < 0) cur = w;
      else if (cur + gap + w <= max) cur += gap + w;
      else { n += 1; cur = w; }
    });
  }
  return n;
}
export const ZWSP = "\u200B";
/** The hero chip's text: a formula written without spaces may break after = + − × / (never inside a name or number). */
export const heroBreaks = (text: string) => text.replace(/(?<=\S)([=+−×/])(?=\S)/g, `$1${ZWSP}`);

const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));

/** The face's text fit in a w x h panel; `skip` takes that many further (smaller) fitting steps (the runtime guard).
 *  `withTerm` (only where the card's title is NOT shown outside the panel): the term, then the chip pill or the gist.
 *  Otherwise (Phase 76 v2, every surface today) the "hero" layout: the label, then the chip as the hero in large type,
 *  or the whole gist as a highlighted takeaway, larger than the body text (>= 16). Two layouts each: the roomy one
 *  first; when even the floors do not fit, a compact one (smaller padding, orb and label) before giving up. */
export function fitFace(spec: FaceSpec, w: number, h: number, skip = 0, withTerm = false): FaceFit | null {
  for (const compact of [false, true]) {
    const pad = compact ? clamp(Math.round(w * 0.036), 10, 14) : clamp(Math.round(w * 0.05), 12, 20);
    const orb = compact ? 16 : w < 300 ? 20 : 24;
    const label = compact ? 9.5 : w < 300 ? 10 : 11;
    const gapHead = compact ? 4 : clamp(Math.round(h * 0.04), 6, 12);
    const gap = compact ? 5 : clamp(Math.round(h * 0.035), 6, 12);
    const avail = h - 2 - 2 * pad - orb - gapHead; // the panel's 1 px rim on both sides
    const max = (w - 2 - 2 * pad) * (compact ? 0.985 : 0.97); // a 1.5-3 % margin for kerning and the phone's own shaping
    const at = (term: FaceFit["term"], body: FaceFit["body"], height: number) => ({ pad, orb, label, gapHead, gap, avail, height, term, body });
    if (!withTerm) {
      if (spec.chip) {
        const text = chipParts(spec.chip).map((p) => (p.sup ? p.text : heroBreaks(p.text))).join("");
        for (let s = clamp(Math.round(w * 0.12), 26, 44); s >= HERO_CHIP_FLOOR; s -= 2) {
          const line = Math.ceil(s * 1.2), n = lines(text, W700, s, max);
          if (n * line <= avail && skip-- <= 0) return at(null, { kind: "chip", size: s, line, lines: n }, n * line);
        }
      } else {
        // semibold from the top size down to the floor, then regular at the floor sizes (still larger than the body)
        const steps: [number, 400 | 600][] = [];
        for (let s = clamp(Math.round(w * 0.064), 17, 24); s >= TAKEAWAY_FLOOR; s -= 1) steps.push([s, 600]);
        steps.push([TAKEAWAY_FLOOR + 1, 400], [TAKEAWAY_FLOOR, 400]);
        for (const [s, weight] of steps) {
          const line = Math.ceil(s * 1.32), n = lines(spec.gist, weight === 600 ? W600 : W400, s, max - TAKE_BAR - TAKE_GAP, true);
          if (n * line <= avail && skip-- <= 0) return at(null, { kind: "gist", size: s, line, lines: n, weight }, n * line);
        }
      }
      continue;
    }
    const tMax = compact ? 20 : clamp(Math.round(w * 0.088), 22, 34);
    const gMax = compact ? 14 : clamp(Math.round(w * 0.054), 14, 16);
    const cMax = compact ? 16 : clamp(Math.round(w * 0.066), 16, 22);
    const chip = chipShown(spec.chip);
    for (let k = 0; k < 40; k++) {
      const ts = Math.max(TERM_FLOOR, tMax - 2 * k);
      const bs = spec.chip ? Math.max(BODY_FLOOR, cMax - k) : Math.max(BODY_FLOOR, gMax - Math.floor(k / 2));
      const tl = Math.ceil(ts * 1.12);
      const tn = lines(spec.term, W700, ts, max);
      const bl = Math.ceil(bs * (spec.chip ? 1.22 : 1.3));
      const bn = spec.chip ? lines(chip, W600, bs, max - (2 * CHIP_PX + 2) * 1.03) : lines(spec.gist, W400, bs, max);
      const height = tn * tl + gap + bn * bl + (spec.chip ? 2 * CHIP_PY + 2 : 0);
      if (height <= avail && skip-- <= 0) return at({ size: ts, line: tl, lines: tn }, { kind: spec.chip ? "chip" : "gist", size: bs, line: bl, lines: bn }, height);
      if (ts === TERM_FLOOR && bs === BODY_FLOOR) break;
    }
  }
  return null;
}
