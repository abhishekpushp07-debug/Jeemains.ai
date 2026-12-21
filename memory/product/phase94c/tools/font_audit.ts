// v5.2: tile font sizes over every fact and anchor in every pack, before (v5.1: max 15 px, no inner pad) vs after (v5.2:
// max 12.5 px + inner pad), at 340 / 390 / 430. Copy src/match/ui/tileText.ts as t52.ts (import "./widths.ts"), make
// t51.ts from it (SIZES [15, 14, 13, 12]; `(sh.pad === undefined ? fit(` -> `(false ? fit(`), widths.ts beside; $PACKS.
import fs from "node:fs";
import * as A from "./t51.ts";
import * as B from "./t52.ts";
const dir = process.env.PACKS || "/tmp/packs";
const packs = fs.readdirSync(dir).filter((f) => f.endsWith(".json") && f !== "cat.json").map((f) => JSON.parse(fs.readFileSync(`${dir}/${f}`, "utf8")));
const tile = (W: number) => (Math.min(W - 8, 520) - 8 - 16) / 5;
const stat = (v: number[]) => { v.sort((a, b) => a - b); return { n: v.length, min: v[0], median: v[v.length >> 1], max: v[v.length - 1], under12: v.filter((x) => x < 12).length }; };
const out: Record<string, unknown> = {};
for (const W of [340, 390, 430]) {
  const s = tile(W), r: Record<string, number[]> = { fact51: [], fact52: [], anchor51: [], anchor52: [] }; let newly = 0, padded = 0, total = 0;
  for (const p of packs) for (const set of p.sets) {
    for (const f of set.fact_pool) for (const sym of [true, false]) {
      const a = A.factFit(f.text, s, sym, false).fit, b = B.factFit(f.text, s, sym, false).fit;
      r.fact51.push(a.size); r.fact52.push(b.size); if (a.size >= 12 && b.size < 12) newly++;
    }
    const a = A.anchorFit(set.anchor.text, s).fit, b = B.anchorFit(set.anchor.text, s).fit;
    r.anchor51.push(a.size); r.anchor52.push(b.size); if (a.size >= 12 && b.size < 12) newly++;
  }
  // how many v5.2 layouts got the comfortable padding (the clean padded fit), facts with a symbol
  for (const p of packs) for (const set of p.sets) for (const f of set.fact_pool) { total++; const sh = B.shapeOf("corner", s, true, false, 0.32); const c = B.fitTileText(f.text, { ...sh, pad: B.padOf(s) }); const d = B.fitTileText(f.text, sh); if (c.lines.join() === d.lines.join() && c.top === d.top && c.size === d.size) padded++; }
  out[W] = { tile_px: +s.toFixed(1), pad_px: +B.padOf(s).toFixed(2), facts_v51: stat(r.fact51), facts_v52: stat(r.fact52), anchors_v51: stat(r.anchor51), anchors_v52: stat(r.anchor52), newly_under12: newly, padded_share_r032: +(padded / total).toFixed(3) };
}
console.log(JSON.stringify(out, null, 1));
