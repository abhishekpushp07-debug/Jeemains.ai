// v4.2: anchors whose text can't fit a CIRCLE at 340 px (tile 61.6 px) without going under 12 px - for the backend
// builder's circle-fit gate. Same layout code as the app: copy src/match/ui/tileText.ts (import "./widths.ts") and
// src/keyfact/widths.ts next to this file, fetch the packs to $PACKS (*.json), then: node circle_misfits.ts (node >= 23).
import fs from "node:fs";
import { anchorFit, fitTileText, fitsAt12, shapeOf } from "./tileText.ts";
const dir = process.env.PACKS || "/tmp/packs";
const packs = fs.readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => JSON.parse(fs.readFileSync(`${dir}/${f}`, "utf8")));
const tile = (W: number) => (Math.min(W - 8, 520) - 8 - 16) / 5;
const s340 = tile(340), out: any[] = []; let total = 0;
for (const p of packs) for (const set of p.sets ?? []) {
  total++;
  const c = fitTileText(set.anchor.text, shapeOf("circle", s340));
  if (fitsAt12(c)) continue;
  const a = anchorFit(set.anchor.text, s340);
  out.push({ set_id: set.set_id, chapter_id: set.chapter_id, level: set.anchor.level ?? set.level, text: set.anchor.text.replace(/\u00AD/g, ""), text_raw: set.anchor.text,
    circle_at_340: { size: c.size, squeeze: +c.squeeze.toFixed(2), lines: c.lines },
    square_at_340: { semibold: a.semi, size: a.fit.size, squeeze: +a.fit.squeeze.toFixed(2), lines: a.fit.lines, ok_12px: fitsAt12(a.fit) },
    circle_ok_at: [360, 390, 430].filter((W) => fitsAt12(fitTileText(set.anchor.text, shapeOf("circle", tile(W))))) });
}
const byCh: Record<string, number> = {}; out.forEach((m) => { byCh[m.chapter_id] = (byCh[m.chapter_id] ?? 0) + 1; });
const doc = {
  generated: new Date().toISOString(), phase: "94b v4.2 squares & circles",
  rule: "An anchor is drawn as a perfect circle when its text fits the circle at 340 px wide screens (tile 61.6 px) at >= 12 px (Geist Bold, ~1.06 x the semibold width table; condensed >= 0.72 allowed), else as a rounded square with a ring badge. These anchors miss the circle at 340.",
  geometry: { screen: 340, tile_px: +s340.toFixed(2), circle: "diameter = tile; per line, width = chord of the circle at the line's ink band (line box inset 0.12 em top and bottom) minus 2 x 2.5 px rim", cap_row_px: +shapeOf("circle", s340).cap!.toFixed(2), line_height: 1.18, sizes_px: [15, 14, 13, 12], max_lines: 3, breaks: "spaces; after - – — − inside a word; soft hyphen only as a later fallback" },
  anchors_total: total, misfit_count: out.length, square_also_under_12px: out.filter((m) => !m.square_at_340.ok_12px).length, by_chapter: byCh, misfits: out,
};
fs.writeFileSync(process.env.OUT || "/app/memory/product/phase94b/anchor_circle_misfits.json", JSON.stringify(doc, null, 1));
console.log(JSON.stringify({ total, misfits: out.length, squareUnder12: doc.square_also_under_12px, byCh }, null, 1));
