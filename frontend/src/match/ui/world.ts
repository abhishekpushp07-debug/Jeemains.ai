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


// Phase 141 (REQ-14101/14106): both worlds are the app's plain near-white page with clean glass and near-black ink; the
// accent CTA is the app's plain black pill; the game's state colours (moves, time, hearts, stars) stay as they were.
const CLEAN = {
  bg: ["#F7F8FA", "#F7F8FA", "#F7F8FA"] as const, corner: "#F7F8FA", swirl: "rgba(255,255,255,0)",
  wave: "rgba(255,255,255,0)", bubble: "rgba(255,255,255,0)", bubbleRim: "rgba(255,255,255,0)", bubbleTint: "rgba(255,255,255,0)",
  ink: "#121418", inkSoft: "#454A56", deep: "#121418",
  accent: "#121418", accentHi: "#121418", accentLo: "#121418",
  bar: ["#121418", "#121418"] as const, track: "rgba(18,20,24,0.08)",
  time: ["#5A159E", "#5A159E", "#3F0D70"] as const, // Phase 141: one deep purple (white words 10:1), was a light → deep gradient
  board: "rgba(255,255,255,0.86)", boardRim: "rgba(18,20,24,0.10)", boardGlow: "rgba(18,20,24,0.14)",
  cellShade: "rgba(18,20,24,0.16)", cellLight: "rgba(255,255,255,0.5)",
  heart: ["#FF7CB5", "#E0105E"] as const, star: "#FFC21A",
  tab: ["#121418", "#121418"] as const, accentText: "#121418",
};
export const WORLDS: Record<"NEET" | "JEE", World> = {
  NEET: { ...CLEAN, name: "pink", moves: ["#9E0A52", "#9E0A52", "#6E0639"], cell: "#E8A3C5", heartEmpty: "rgba(194,24,91,0.35)", starOff: "#CDBFC6" },
  JEE: { ...CLEAN, name: "teal", moves: ["#055A60", "#055A60", "#033F44"], cell: "#93D6CE", heartEmpty: "rgba(11,94,99,0.30)", starOff: "#BCCBC9" },
};

/** The app palette inside a Match world: the light scheme with the world's inks and accent CTA, so the shared glass
 *  components (cards, CTAs, text) sit on the pink / teal background. */
export function worldPalette(w: World): Palette {
  const l = palettes.light;
  return { ...l, surface: w.bg[0], text: w.ink, textLarge: w.ink, textSecondary: w.inkSoft, textTertiary: w.inkSoft, textHalo: "transparent",
    brand: w.accent, brandPrimary: w.accent, brandSecondary: w.accent, onBrandPrimary: "#FFFFFF", info: w.accent,
    ctaFillTop: w.accent, ctaFill: w.accent, ctaRim: w.accent, ctaGlow: "rgba(0,0,0,0)", ctaLabel: "#FFFFFF" }; // Phase 141: a plain black pill
}
