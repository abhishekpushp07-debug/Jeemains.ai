// Phase 94c (UI v5): the Match "world" - the owner's baby-pink reference for NEET, the same in very light teal for JEE.
// One token set per exam; every v5 surface (background, HUD, board, status line, results, setup) reads it.
import { palettes, type Palette } from "@/src/theme";

export type World = {
  name: "pink" | "teal";
  bg: readonly [string, string, string]; // the vertical gradient (v5.1: lighter top, richer bottom)
  corner: string; swirl: string; // v5.1: the deeper lower corners, the big soft swirl shapes
  wave: string; bubble: string; bubbleRim: string; bubbleTint: string; // the background's lines and droplets
  ink: string; inkSoft: string; deep: string; // "LEVEL 9" / labels, tips / the huge score
  accent: string; accentHi: string; accentLo: string; // the hint button, "n" of tiles left, status titles
  bar: readonly [string, string]; track: string; // the tiles-left progress
  moves: readonly [string, string, string]; time: readonly [string, string, string]; // badge fill hi, fill lo, ring
  board: string; boardRim: string; boardGlow: string; cell: string; cellShade: string; cellLight: string;
  heart: readonly [string, string]; heartEmpty: string; star: string; starOff: string;
  tab: readonly [string, string]; // v5.1: the active subject tab's gradient
  accentText: string; // v5.1: the accent as small text on the world (>= 4.5:1), e.g. "7" tiles left, status titles
};


// TIME: purple in both worlds; Phase 141 kept it one deep purple so its white words read at 10:1 (was light → deep)
const PURPLE = ["#5A159E", "#5A159E", "#3F0D70"] as const;

// Phase 141 (REQ-14101): both worlds sit on the app's plain calm page (no gradient, wave lines or bubbles).
// Revision 2 (REQ-14113/14114): the worlds' original colours are back - teal (JEE) / pink (NEET) inks, accents, bars,
// tabs and board - drawn as Apple-style clear glass: the board a near-transparent fill with one thin hairline of the
// world's hue and one soft shadow; the main action a flat pill in the world's deep accent (white words >= 4.5:1).
const PLAIN = { bg: ["#F2F4F8", "#F2F4F8", "#F2F4F8"] as const, corner: "#F2F4F8", swirl: "rgba(255,255,255,0)", wave: "rgba(255,255,255,0)",
  bubble: "rgba(255,255,255,0)", bubbleRim: "rgba(255,255,255,0)", bubbleTint: "rgba(255,255,255,0)", cellLight: "rgba(255,255,255,0.5)",
  heart: ["#FF7CB5", "#E0105E"] as const, star: "#FFC21A", time: PURPLE };
export const WORLDS: Record<"NEET" | "JEE", World> = {
  NEET: {
    ...PLAIN, name: "pink",
    ink: "#5E0F37", inkSoft: "#6B2348", deep: "#8C0E49",
    accent: "#B00C5C", accentHi: "#D11771", accentLo: "#B00C5C",
    bar: ["#D3136B", "#FF74B5"], track: "rgba(209,23,113,0.10)",
    moves: ["#9E0A52", "#9E0A52", "#6E0639"], // Phase 141: deep, so the white count reads at 4.5:1+
    board: "rgba(255,255,255,0.6)", boardRim: "rgba(209,23,113,0.18)", boardGlow: "rgba(150,40,90,0.16)",
    cell: "#E8A3C5", cellShade: "rgba(160,30,95,0.30)",
    heartEmpty: "rgba(194,24,91,0.35)", starOff: "#CDBFC6",
    tab: ["#E33A8E", "#A80A57"], accentText: "#970B51",
  },
  JEE: {
    ...PLAIN, name: "teal",
    ink: "#0C4A4F", inkSoft: "#235A5E", deep: "#0B5E63",
    accent: "#06737A", accentHi: "#0A8F95", accentLo: "#06737A",
    bar: ["#08868C", "#4FE0D8"], track: "rgba(10,143,149,0.10)",
    moves: ["#055A60", "#055A60", "#033F44"],
    board: "rgba(255,255,255,0.6)", boardRim: "rgba(10,143,149,0.18)", boardGlow: "rgba(20,110,110,0.16)",
    cell: "#93D6CE", cellShade: "rgba(10,100,100,0.30)",
    heartEmpty: "rgba(11,94,99,0.30)", starOff: "#BCCBC9",
    tab: ["#0E9A9A", "#05656B"], accentText: "#056A70",
  },
};

/** The app palette inside a Match world: the light scheme with the world's inks and accent CTA, so the shared glass
 *  components (cards, CTAs, text) sit on the pink / teal background. */
export function worldPalette(w: World): Palette {
  const l = palettes.light;
  return { ...l, surface: w.bg[0], text: w.ink, textLarge: w.ink, textSecondary: w.inkSoft, textTertiary: w.inkSoft, textHalo: "transparent",
    brand: w.accent, brandPrimary: w.accent, brandSecondary: w.accent, onBrandPrimary: "#FFFFFF", info: w.accent,
    ctaFillTop: w.accentLo, ctaFill: w.accentLo, ctaRim: w.accentLo, ctaGlow: "rgba(0,0,0,0)", ctaLabel: "#FFFFFF" }; // P141r2: a flat pill in the world's deep accent
}
