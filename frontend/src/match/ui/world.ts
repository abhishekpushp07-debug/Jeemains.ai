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

const PURPLE = ["#B56DF5", "#7424C6", "#5A159E"] as const; // TIME: purple in both worlds (the reference)

export const WORLDS: Record<"NEET" | "JEE", World> = {
  NEET: {
    name: "pink", bg: ["#FFE6F1", "#FBCBE0", "#F5AECF"], corner: "#EC8DBA", swirl: "rgba(255,255,255,0.34)",
    wave: "rgba(255,255,255,0.7)", bubble: "rgba(255,255,255,0.16)", bubbleRim: "rgba(255,255,255,0.95)", bubbleTint: "rgba(236,110,165,0.34)",
    ink: "#5E0F37", inkSoft: "#6B2348", deep: "#8C0E49",
    accent: "#D11771", accentHi: "#FF5FAA", accentLo: "#B00C5C",
    bar: ["#D3136B", "#FF74B5"], track: "rgba(255,255,255,0.85)",
    moves: ["#F2589F", "#B80E60", "#9E0A52"], time: PURPLE,
    board: "rgba(255,244,249,0.84)", boardRim: "#FFFFFF", boardGlow: "rgba(236,96,160,0.45)",
    cell: "#E8A3C5", cellShade: "rgba(160,30,95,0.30)", cellLight: "rgba(255,255,255,0.5)",
    heart: ["#FF7CB5", "#E0105E"], heartEmpty: "rgba(194,24,91,0.35)", star: "#FFC21A", starOff: "#CDBFC6",
    tab: ["#E33A8E", "#A80A57"], accentText: "#970B51",
  },
  JEE: {
    name: "teal", bg: ["#EEFCFA", "#D3F4EF", "#B6E9E2"], corner: "#8ED7CE", swirl: "rgba(255,255,255,0.36)",
    wave: "rgba(255,255,255,0.72)", bubble: "rgba(255,255,255,0.16)", bubbleRim: "rgba(255,255,255,0.95)", bubbleTint: "rgba(50,180,172,0.32)",
    ink: "#0C4A4F", inkSoft: "#235A5E", deep: "#0B5E63",
    accent: "#0A8F95", accentHi: "#2FD3D0", accentLo: "#06737A",
    bar: ["#08868C", "#4FE0D8"], track: "rgba(255,255,255,0.85)",
    moves: ["#22B9B9", "#077077", "#055A60"], time: PURPLE,
    board: "rgba(244,255,253,0.84)", boardRim: "#FFFFFF", boardGlow: "rgba(30,170,165,0.42)",
    cell: "#93D6CE", cellShade: "rgba(10,100,100,0.30)", cellLight: "rgba(255,255,255,0.5)",
    heart: ["#FF7CB5", "#E0105E"], heartEmpty: "rgba(11,94,99,0.30)", star: "#FFC21A", starOff: "#BCCBC9",
    tab: ["#0E9A9A", "#05656B"], accentText: "#056A70",
  },
};

/** The app palette inside a Match world: the light scheme with the world's inks and accent CTA, so the shared glass
 *  components (cards, CTAs, text) sit on the pink / teal background. */
export function worldPalette(w: World): Palette {
  const l = palettes.light;
  return { ...l, surface: w.bg[0], text: w.ink, textLarge: w.ink, textSecondary: w.inkSoft, textTertiary: w.inkSoft, textHalo: "transparent",
    brand: w.accent, brandPrimary: w.accent, brandSecondary: w.accent, onBrandPrimary: "#FFFFFF", info: w.accent,
    ctaFillTop: w.accentHi, ctaFill: w.accentLo, ctaRim: "#FFFFFF", ctaGlow: w.boardGlow, ctaLabel: "#FFFFFF", // v5.1: the saturated glossy pill
    glassTop: "rgba(255,255,255,0.62)", glassBottom: "rgba(255,255,255,0.45)", hairline: "rgba(255,255,255,0.9)" };
}
