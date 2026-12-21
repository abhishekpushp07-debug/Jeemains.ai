// v4 (owner request): a colourful board. Candy droplet hues; every anchor gets its own hue + symbol in deal order
// (`Session.started`), stable for the game. v5.3 (owner rule: colour must NEVER give the answer away): at EVERY level a
// fact's colour is decoration only - never the colour of any anchor on the board (so it can't hint at a match or point
// at a wrong one), no symbol. Fact colours are seeded per round (stable while it lasts), spread so no two touching facts
// share one and the least-used colour is preferred; if an anchor arrives in a fact's colour, that fact re-tints (fades).
// v5.1: every tile's text is white with a dark soft outline in its hue's shade (report v5.1 has the contrast table).
import type { Session } from "@/src/match/engine";

export type Sym = "star" | "dot" | "heart" | "tri" | "square" | "diamond" | "flower" | "sun" | "cross";
export type Hue = { name: string; sym: Sym; hi: string; mid: string; lo: string; ink: string; shade: string }; // the glow / ripple uses hi

// v5.1 "jelly candy" (owner: vivid and juicy, as the reference): hi = the almost-pastel top-left light, mid = the fully
// saturated body, lo = a slightly deeper bottom-right; shade = the dark soft outline under the white text (the text's
// contrast comes from that halo, as in the reference - see report v5.1).
// name sym hi mid lo shade
export const HUES: Hue[] = `teal star C2FFF7 17C6C2 08939A 03444A|gold dot FFF5B5 F6C626 D99A08 5E3A00|red heart FFC9CD F2475A C41C35 650716|blue tri CCDAFF 4F75F3 2B45CC 111E6A|green square C4F7D3 2CC86B 12904A 053F1D|magenta diamond FFC8E8 EE3FA2 BE1A7B 590535|purple flower E8CCFF B25AEE 7E30CB 360B66|lime sun F0FFBC A6D52F 6E9F10 2F4A06|silver cross F7F9FC ABB7CA 778499 2B3343`
  .split("|").map((row) => { const [name, sym, hi, mid, lo, shade] = row.split(" "); return { name, sym: sym as Sym, hi: `#${hi}`, mid: `#${mid}`, lo: `#${lo}`, ink: "#FFFFFF", shade: `#${shade}` }; });
// v5.3: three fact-only candy hues (never an anchor's), so with 5 anchors on the board facts still have 7 colours.
export const ANCHOR_HUES = HUES.length; // 9: anchors use HUES[0..8] only
HUES.push(...`orange dot FFE3C4 FF8C2E DD5F06 5A2200|sky dot CDEFFF 3AB6F4 1283C7 06304C|coral dot FFD3CB FF7A62 D9472F 5C130A`
  .split("|").map((row) => { const [name, sym, hi, mid, lo, shade] = row.split(" "); return { name, sym: sym as Sym, hi: `#${hi}`, mid: `#${mid}`, lo: `#${lo}`, ink: "#FFFFFF", shade: `#${shade}` }; }));
export const hueOf = (i = 0) => HUES[i % HUES.length];
/** v5.3: coral reads too close to candy red, so while a red anchor is on the board facts don't wear coral either.
 *  (Orange and sky stay clearly apart from golden / cobalt / turquoise on the rendered boards.) */
const NEAR: Record<number, number[]> = { 11: [2] };

/** A seeded 0..1 hash (round seed, fact id, k): stable for the round, different between rounds. */
const rnd = (a: number, b: number) => {
  let h = Math.imul(a ^ 0x9e3779b9, 0x85ebca6b) ^ Math.imul(b + 0x632be5ab, 0xc2b2ae35);
  h = Math.imul(h ^ (h >>> 15), 0x2c1b3c6d); h = Math.imul(h ^ (h >>> 12), 0x297a2d39);
  return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
};

export type Colours = { anchor: (set: string) => number; fact: (id: number) => number };

/** Keeps the assignments across moves (create one per game screen; it resets itself when a new game starts). */
export class ColourBook {
  private sets = new Map<string, number>();
  private facts = new Map<number, number>();
  private seed = -1;

  update(s: Session): Colours {
    if (s.seed !== this.seed || s.moves === 0) { this.sets.clear(); this.facts.clear(); this.seed = s.seed; }
    const cells = s.board, cols = Math.round(Math.sqrt(cells.length));
    const tiles = cells.filter((t): t is NonNullable<typeof t> => !!t && t.kind !== "ice");
    const onBoard = new Set(tiles.filter((t) => t.kind === "anchor").map((t) => t.set));
    const taken = new Set([...onBoard].filter((x) => this.sets.has(x)).map((x) => this.sets.get(x)!));
    for (const set of [...s.started, ...onBoard]) { // anchors in deal order, each a hue no other anchor on the board has
      if (this.sets.has(set) || !onBoard.has(set)) continue;
      let i = 0; while (taken.has(i) && i < ANCHOR_HUES) i++;
      const pick = i < ANCHOR_HUES ? i : this.sets.size % ANCHOR_HUES;
      this.sets.set(set, pick); taken.add(pick);
    }
    const anchorHues = new Set(tiles.filter((t) => t.kind === "anchor").map((t) => this.sets.get(t.set)!));
    const blocked = (i: number) => anchorHues.has(i) || (NEAR[i] ?? []).some((j) => anchorHues.has(j));
    const free = HUES.map((_, i) => i).filter((i) => !blocked(i)); // 12 hues - 5 anchors - coral beside red: >= 6
    const used = new Map<number, number>();
    for (const t of tiles) if (t.kind === "fact") { const c = this.facts.get(t.id); if (c !== undefined && !blocked(c)) used.set(c, (used.get(c) ?? 0) + 1); }
    cells.forEach((t, at) => {
      if (!t || t.kind !== "fact") return;
      const c = this.facts.get(t.id);
      if (c !== undefined && !blocked(c)) return; // stable while the round lasts
      const near = new Set<number>(); // the touching facts' colours: no clumps of one colour
      for (const n of [at - cols, at + cols, at % cols ? at - 1 : -1, (at + 1) % cols ? at + 1 : -1]) {
        const o = n >= 0 ? cells[n] : null, h = o && o.kind === "fact" ? this.facts.get(o.id) : undefined;
        if (h !== undefined) near.add(h);
      }
      const pool = free.filter((i) => !near.has(i)), from = pool.length ? pool : free;
      const least = Math.min(...from.map((i) => used.get(i) ?? 0));
      const pick = from.filter((i) => (used.get(i) ?? 0) === least).sort((x, y) => rnd(s.seed, t.id * 16 + x) - rnd(s.seed, t.id * 16 + y))[0];
      this.facts.set(t.id, pick); used.set(pick, (used.get(pick) ?? 0) + 1);
    });
    const sets = new Map(this.sets), facts = new Map(this.facts);
    return { anchor: (set) => sets.get(set) ?? 0, fact: (id) => facts.get(id) ?? free[0] ?? ANCHOR_HUES };
  }
}
