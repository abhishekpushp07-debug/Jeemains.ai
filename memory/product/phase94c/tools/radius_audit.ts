// v5.1: what the puffier fact squircle (r 0.32 -> 0.26 -> 0.2 fallback) does to every fact in every pack: the radius each
// fact gets, and facts under the 12 px floor vs the v4.2 r 0.2 layout. Copy src/match/ui/tileText.ts (import "./widths.ts")
// and src/keyfact/widths.ts next to this file, packs (*.json, plain) in $PACKS, then: node radius_audit.ts (node >= 23).
import fs from "node:fs";
import { factFit, fitTileText, fitsAt12, shapeOf } from "./tileText.ts";
const dir = process.env.PACKS || "/tmp/packs";
const packs = fs.readdirSync(dir).filter((f) => f.endsWith(".json") && f !== "cat.json").map((f) => JSON.parse(fs.readFileSync(`${dir}/${f}`, "utf8")));
const tile = (W: number) => (Math.min(W - 8, 520) - 8 - 16) / 5;
const out: Record<string, unknown> = {};
for (const W of [340, 390]) {
  const s = tile(W); let n = 0, old12 = 0, new12 = 0, worse = 0; const radii: Record<string, number> = {};
  for (const p of packs) for (const set of p.sets) for (const f of set.fact_pool) for (const sym of [true, false]) {
    n++;
    const o = fitTileText(f.text, shapeOf("corner", s, sym, false)), a = factFit(f.text, s, sym, false);
    const ok0 = fitsAt12(o) || fitsAt12(fitTileText(f.text, shapeOf("none", s))), ok1 = fitsAt12(a.fit);
    if (!ok0) old12++; if (!ok1) new12++; if (ok0 && !ok1) worse++;
    radii[a.r] = (radii[a.r] ?? 0) + 1;
  }
  out[W] = { tile_px: +s.toFixed(1), layouts: n, under12_v42: old12, under12_v51: new12, newly_under12: worse, radius: radii };
}
console.log(JSON.stringify(out));
