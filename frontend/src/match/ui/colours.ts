// v4 (owner request): a colourful board. Nine candy droplet hues, each with a symbol. Every anchor gets its own
// hue + symbol in deal order (`Session.started`), stable for the game. Facts:
//  - L1-20 (Basics): a fact wears its anchor's hue + symbol, as a learning hint;
//  - L21+: hue is decoration only. A fact takes a hue that NO anchor on the board is using, with no symbol, so a
//    colour never points at a wrong anchor. If an anchor arrives in a fact's hue, that fact is re-tinted (the tile fades).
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
export const hueOf = (i = 0) => HUES[i % HUES.length];

export type Colours = { hint: boolean; anchor: (set: string) => number; fact: (id: number, set: string) => number };

/** Keeps the assignments across moves (create one per game screen; it resets itself when a new game starts). */
export class ColourBook {
  private sets = new Map<string, number>();
  private facts = new Map<number, number>();
  private seed = -1;

  update(s: Session): Colours {
    if (s.seed !== this.seed || s.moves === 0) { this.sets.clear(); this.facts.clear(); this.seed = s.seed; }
    const hint = s.level <= 20;
    const tiles = s.board.filter((t): t is NonNullable<typeof t> => !!t && t.kind !== "ice");
    const onBoard = new Set(tiles.filter((t) => t.kind === "anchor" || hint).map((t) => t.set));
    const taken = new Set([...onBoard].filter((x) => this.sets.has(x)).map((x) => this.sets.get(x)!));
    const order = [...s.started, ...tiles.map((t) => t.set)]; // deal order: anchors as they spawned, then any fact-only set
    for (const set of order) {
      if (this.sets.has(set) || !onBoard.has(set)) continue;
      let i = 0; while (taken.has(i) && i < HUES.length) i++;
      const pick = i < HUES.length ? i : this.sets.size % HUES.length;
      this.sets.set(set, pick); taken.add(pick);
    }
    if (!hint) {
      const anchorHues = new Set(tiles.filter((t) => t.kind === "anchor").map((t) => this.sets.get(t.set)!));
      const free = HUES.map((_, i) => i).filter((i) => !anchorHues.has(i));
      for (const t of tiles) if (t.kind === "fact") {
        const c = this.facts.get(t.id);
        if (c === undefined || anchorHues.has(c)) this.facts.set(t.id, free[t.id % free.length]); // >= 5 free: at most 4 anchors at once
      }
    }
    const sets = new Map(this.sets), facts = new Map(this.facts), a = (set: string) => sets.get(set) ?? 0;
    return { hint, anchor: a, fact: (id, set) => (hint ? a(set) : facts.get(id) ?? 0) };
  }
}
