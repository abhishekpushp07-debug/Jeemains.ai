// Phase 90 (REQ-9019): the Match tile's text layout - the SAME algorithm and constants as the backend fit gate
// (backend/features/match/tilefit.py): Geist widths (keyfact/widths.ts), greedy wrap at spaces, an over-long word cut
// with a hyphen, 15 -> 12 px, <= 4 lines inside a portrait 1:1.5 tile of a 5x5 board. Pure TS (no React), so it can be shared.
import { CHARS, W600 } from "@/src/keyfact/widths";

export const TILE = { cols: 5, margin: 4, boardPad: 4, gap: 4, textPad: 4, ratio: 1.5, badge: 12, border: 2.5, hpad: 1.5, sizes: [15, 14, 13, 12], line: 1.25, maxLines: 4 } as const; // 5x5, near edge to edge
const IDX = new Map<string, number>();
[...CHARS].forEach((c, i) => IDX.set(c, i));
const em = (ch: string) => { const i = IDX.get(ch); if (i === undefined) return 0.75; const v = W600[i]; return v < 0 ? (-v / 1000) * 1.15 : v / 1000; };
const width = (s: string, size: number) => { let e = 0; for (const c of s) e += em(c); return e * size; };

export function geometry(screen: number) {
  const tile = (screen - 2 * TILE.margin - 2 * TILE.boardPad - (TILE.cols - 1) * TILE.gap) / TILE.cols;
  return { tileW: tile, tileH: tile * TILE.ratio, textW: tile - 2 * TILE.hpad - 2 * TILE.border, textH: tile * TILE.ratio - 2 * TILE.textPad - TILE.badge };
}

export function wrap(text: string, size: number, maxW: number, hyphens = true): string[] | null {
  const out: string[] = [];
  let cur = "";
  for (const word of (text || "").split(/\s+/).filter(Boolean)) {
    let pieces = [word];
    if (width(word, size) > maxW) {
      if (!hyphens) return null;
      pieces = [];
      let p = "";
      for (const ch of word) {
        if (p && width(p + ch + "-", size) > maxW) { pieces.push(p + "-"); p = ch; } else p += ch;
      }
      pieces.push(p);
      if (p.length < 3) return null;
    }
    pieces.forEach((pc, i) => {
      if (i === 0 && cur && width(cur + " " + pc, size) <= maxW) cur += " " + pc;
      else { if (cur) out.push(cur); cur = pc; }
    });
  }
  if (cur) out.push(cur);
  return out;
}

/** The largest size whose wrap fits the tile's text box; null = does not fit (the content gate rejects such text). */
export function layoutTile(text: string, textW: number, textH: number): { size: number; lines: string[] } | null {
  for (const hy of [false, true]) { // whole words at any size first; a hyphen break only when nothing else fits
    for (const size of TILE.sizes) {
      const lines = wrap(text, size, textW, hy);
      if (lines && lines.length <= TILE.maxLines && lines.length * size * TILE.line <= textH) return { size, lines };
    }
  }
  return null;
}
