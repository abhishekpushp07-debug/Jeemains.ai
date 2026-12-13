// Wit Cards design tokens (Phase 1, pocket d). Keys of the "color" block match /app/design_guidelines.json;
// the glass keys below them are Wit Cards' own. Two themes: dark smoked glass and light pearl glass.
// One quiet accent per theme (ice periwinkle). Everything else is near-monochrome.
import { createContext, useContext } from "react";

export type Scheme = "light" | "dark";

const dark = {
  name: "dark" as string, // the palette's name (keys its gradients)
  surface: "#0D0E12",
  onSurface: "#F2F3F6",
  surfaceSecondary: "rgba(255,255,255,0.05)",
  onSurfaceSecondary: "#F2F3F6",
  surfaceTertiary: "rgba(255,255,255,0.09)",
  onSurfaceTertiary: "#F2F3F6",
  surfaceInverse: "#F2F3F6",
  onSurfaceInverse: "#0D0E12",
  brand: "#A9BCFF",
  brandPrimary: "#A9BCFF",
  onBrandPrimary: "#0D0E12",
  brandSecondary: "#A9BCFF",
  onBrandSecondary: "#0D0E12",
  brandTertiary: "rgba(169,188,255,0.12)",
  onBrandTertiary: "#A9BCFF",
  success: "#A9BCFF",
  onSuccess: "#0D0E12",
  warning: "#A9BCFF",
  onWarning: "#0D0E12",
  error: "#A9BCFF",
  onError: "#0D0E12",
  info: "#A9BCFF",
  onInfo: "#0D0E12",
  border: "rgba(255,255,255,0.09)",
  borderStrong: "rgba(255,255,255,0.18)",
  divider: "rgba(255,255,255,0.07)",
  muted: "#AEB2BB",
  onBrand: "#0D0E12",

  // Text (Revision 4, REQ-108–113): never pure black or white. Dark = luminous royal red, with rose-pearl below it.
  // Small text (< 24px, or < 18.66px bold) needs ≥ 4.5:1 on the brightest dark glass: lightest red that stays red, not salmon.
  // Large text (WCAG large: ≥ 24px, or ≥ 18.66px bold) needs ≥ 3:1: true rich royal red, with a faint dark halo.
  // Audited on screenshots: scripts/phase1_r4_shots.py.
  text: "#FF889D",
  textLarge: "#F2445C",
  textHalo: "rgba(14,3,6,0.75)",
  textSecondary: "#EEC6CB",
  textTertiary: "#E2B0B7",
  // Icons keep their earlier neutral tones (only text changed colour)
  iconMuted: "#C3C6CE",
  ctaBg: "rgba(255,136,157,0.12)",
  ctaText: "#FF889D",
  // Main action button (kit GlossyCTA / PrimaryButton): luminous sapphire glass with a bright rim, so it reads active
  ctaFillTop: "rgba(60,90,208,0.95)",
  ctaFill: "rgba(42,68,182,0.95)",
  ctaRim: "#B9CCFF",
  ctaGlow: "rgba(111,143,255,0.55)",
  ctaLabel: "#F4F6FB",
  // Typed text in inputs: ≥ 7:1 on the glass fields
  inputText: "#FFD9E0",

  // Backdrop (pocket g)
  bgTop: "#17191F",
  bgMid: "#101215", // the straight midpoint: the classic two-stop gradient, unchanged
  bgBottom: "#0A0B0E",
  bgDiagonal: false, // Royal Navy's backdrop runs top-left → bottom-right; the others stay vertical
  glowCool: "#A9BCFF",
  glowCoolOpacity: 0.10,
  glowSoft: "#FFFFFF",
  glowSoftOpacity: 0.035,

  // Glass (pocket e): cheap fills + rims + inner highlight
  glassTop: "rgba(255,255,255,0.075)",
  glassBottom: "rgba(255,255,255,0.04)",
  glassHighlight: "rgba(255,255,255,0.07)",
  rim: "rgba(255,255,255,0.12)",
  rimBright: "rgba(255,255,255,0.22)",
  innerLight: "rgba(255,255,255,0.10)",
  shadow: "rgba(0,0,0,0.45)",
  lensTop: "rgba(255,255,255,0.09)",
  lensBottom: "rgba(255,255,255,0.04)",
  lensRim: "rgba(255,255,255,0.26)",
  track: "rgba(255,255,255,0.05)",
  hairline: "rgba(255,255,255,0.13)",
  barFill: "rgba(22,24,30,0.62)",
  barFillStill: "rgba(26,28,35,0.94)",
  keyFill: "#1B1D24",
  blurTint: "dark" as "dark" | "light",

  // Lucid glass (Revision 3): reflection band, gradient rim, inner bottom shade, wide drop shadow
  glassGloss: "rgba(255,255,255,0.085)",
  rimHi: "rgba(255,255,255,0.55)",
  rimLo: "rgba(255,255,255,0.05)",
  innerShade: "rgba(0,0,0,0.30)",
  dropShadow: "rgba(0,0,0,0.55)",
  // Luminous background orbs (low saturation): periwinkle, a hint of violet, a hint of teal
  orbA: "#7C93E6",
  orbB: "#6E5CB6",
  orbC: "#3F8F9C",
  orbOpacity: 0.23,
  // Story ring boundary (Revision 4): ice periwinkle → violet → deep crimson
  storyRing: ["#A9BCFF", "#8C72E0", "#B3264A"] as string[],
  // The owner's one exception to the one-accent rule (REQ-86/88/89), Home's 2×2 tiles only:
  // dark = a whisper of blood red (deep crimson), light = a whisper of baby pink
  blush: "#A3122A",
  blushFill: 0.09,
  blushRim: 0.38,

  // Glass objects (orb, dial, rings)
  orbCore: "#C9D5FF",
  orbEdge: "#2A2F45",
  objectLine: "rgba(255,255,255,0.55)",
  ring: null as string[] | null, // progress rings: a two-colour sweep (Royal Navy only); null = the theme's own single colour
  peek: null as string | null, // Home deck-folder cards: a navy surface fill (Royal Navy only); null = the subject tint
  // Rapid Fire arena (Phase 13, pocket a): a restrained jewel palette for feedback and gems only
  sapphire: "#8FAEFF",
  emerald: "#46C79A",
  ruby: "#FF5C76",
  gold: "#E2C27C",
  silver: "#C9D1DE", // the silver crown (cups won only against practice rivals)
  sapphireFill: "rgba(143,174,255,0.12)",
  emeraldFill: "rgba(70,199,154,0.13)",
  rubyFill: "rgba(255,92,118,0.13)",
  goldFill: "rgba(226,194,124,0.12)",
};

const light: typeof dark = {
  name: "light",
  surface: "#EEF0F4",
  onSurface: "#15161B",
  surfaceSecondary: "rgba(255,255,255,0.62)",
  onSurfaceSecondary: "#15161B",
  surfaceTertiary: "rgba(255,255,255,0.82)",
  onSurfaceTertiary: "#15161B",
  surfaceInverse: "#15161B",
  onSurfaceInverse: "#FFFFFF",
  brand: "#5D78EA",
  brandPrimary: "#5D78EA",
  onBrandPrimary: "#FFFFFF",
  brandSecondary: "#5D78EA",
  onBrandSecondary: "#FFFFFF",
  brandTertiary: "rgba(93,120,234,0.10)",
  onBrandTertiary: "#3F57C2",
  success: "#5D78EA",
  onSuccess: "#FFFFFF",
  warning: "#5D78EA",
  onWarning: "#FFFFFF",
  error: "#5D78EA",
  onError: "#FFFFFF",
  info: "#5D78EA",
  onInfo: "#FFFFFF",
  border: "rgba(255,255,255,0.70)",
  borderStrong: "rgba(255,255,255,0.95)",
  divider: "rgba(20,22,30,0.07)",
  muted: "#5F626C",
  onBrand: "#FFFFFF",

  // Light = royal blue, with a softer royal blue-slate below it.
  text: "#2341B0",
  textLarge: "#2341B0",
  textHalo: "transparent",
  textSecondary: "#3B4C86",
  textTertiary: "#4A5A8E",
  iconMuted: "#4B4E58",
  ctaBg: "#2341B0",
  ctaText: "#F4F6FB",
  ctaFillTop: "#2341B0",
  ctaFill: "#2341B0",
  ctaRim: "#2341B0",
  ctaGlow: "rgba(0,0,0,0)",
  ctaLabel: "#F4F6FB",
  inputText: "#14267A",

  bgTop: "#F5F6F9",
  bgMid: "#ECEEF3",
  bgBottom: "#E3E6EC",
  bgDiagonal: false,
  glowCool: "#B9C8FF",
  glowCoolOpacity: 0.38,
  glowSoft: "#FFFFFF",
  glowSoftOpacity: 0.9,

  glassTop: "rgba(255,255,255,0.50)",
  glassBottom: "rgba(255,255,255,0.34)",
  glassHighlight: "rgba(255,255,255,0.9)",
  rim: "rgba(255,255,255,0.85)",
  rimBright: "rgba(255,255,255,1)",
  innerLight: "rgba(255,255,255,0.95)",
  shadow: "rgba(40,48,70,0.13)",
  lensTop: "rgba(255,255,255,1)",
  lensBottom: "rgba(246,247,250,0.96)",
  lensRim: "rgba(20,24,40,0.07)",
  track: "rgba(20,24,40,0.05)",
  hairline: "rgba(20,24,40,0.09)",
  barFill: "rgba(250,251,253,0.62)",
  barFillStill: "rgba(250,251,253,0.96)",
  keyFill: "#FBFCFD",
  blurTint: "light",

  glassGloss: "rgba(255,255,255,0.75)",
  rimHi: "rgba(255,255,255,1)",
  rimLo: "rgba(255,255,255,0.30)",
  innerShade: "rgba(108,118,160,0.16)",
  dropShadow: "rgba(70,78,120,0.20)",
  orbA: "#C6B6FF",
  orbB: "#B3D2FF",
  orbC: "#FFD2BE",
  orbOpacity: 0.75,
  storyRing: ["#7F95F0", "#B8A2F2", "#FFB0C8", "#FFC6A4"],
  blush: "#FFB3CA",
  blushFill: 0.16,
  blushRim: 0.55,

  orbCore: "#FFFFFF",
  orbEdge: "#B8C3E6",
  objectLine: "rgba(21,22,27,0.42)",
  ring: null,
  peek: null,
  sapphire: "#2B4FD0",
  emerald: "#0C8460",
  ruby: "#C21D3D",
  gold: "#9A7428",
  silver: "#5E6878",
  sapphireFill: "rgba(43,79,208,0.09)",
  emeraldFill: "rgba(12,132,96,0.10)",
  rubyFill: "rgba(194,29,61,0.09)",
  goldFill: "rgba(154,116,40,0.10)",
};

export const palettes = { dark, light };
export type Palette = typeof dark;

// Dark mode = Royal Navy only (Phase 29b, REQ-750/751; owner reference design_refs/navy_dark_ref.png). A complete palette
// over the classic dark keys: a soft diagonal navy backdrop, navy glass, all text and line icons in white tones, no maroon.
// The classic `dark` above stays for Rank's app chrome and Rapid Fire's few shared screens.
export const navy: Palette = {
  ...dark, name: "navy",
  surface: "#141B45", onSurface: "#FFFFFF", surfaceSecondary: "rgba(200,210,255,0.05)", onSurfaceSecondary: "#FFFFFF", surfaceTertiary: "rgba(34,39,69,0.92)", onSurfaceTertiary: "#FFFFFF",
  surfaceInverse: "#EEF0FD", onSurfaceInverse: "#141B45",
  brand: "#A9BCFF", brandPrimary: "#A9BCFF", onBrandPrimary: "#141B45", brandSecondary: "#A9BCFF", onBrandSecondary: "#141B45", brandTertiary: "rgba(169,188,255,0.12)", onBrandTertiary: "#DFE4FF",
  success: "#A9BCFF", warning: "#A9BCFF", error: "#A9BCFF", info: "#A9BCFF", onSuccess: "#141B45", onWarning: "#141B45", onError: "#141B45", onInfo: "#141B45", onBrand: "#141B45",
  border: "rgba(190,200,255,0.12)", borderStrong: "rgba(190,200,255,0.22)", divider: "rgba(190,200,255,0.09)", muted: "#C4C9E5",
  text: "#FFFFFF", textLarge: "#FFFFFF", textHalo: "rgba(6,9,32,0.6)", textSecondary: "#DFE4FF", textTertiary: "#C4C9E5", iconMuted: "#DFE4FF",
  ctaBg: "rgba(169,188,255,0.12)", ctaText: "#DFE4FF", ctaFillTop: "rgba(52,112,245,0.96)", ctaFill: "rgba(35,99,235,0.96)", ctaRim: "#A9C4FF", ctaGlow: "rgba(35,99,235,0.45)", ctaLabel: "#FFFFFF", inputText: "#FFFFFF",
  bgTop: "#0E1C37", bgMid: "#171A4E", bgBottom: "#102540", bgDiagonal: true, glowCool: "#A9BCFF", glowCoolOpacity: 0.08, glowSoft: "#DFE4FF", glowSoftOpacity: 0.035,
  glassTop: "rgba(26,30,68,0.70)", glassBottom: "rgba(23,26,59,0.58)", glassHighlight: "rgba(220,228,255,0.07)", rim: "rgba(56,60,93,0.95)", rimBright: "rgba(96,104,158,0.9)",
  innerLight: "rgba(210,220,255,0.09)", shadow: "rgba(4,6,22,0.5)", lensTop: "rgba(40,46,84,0.96)", lensBottom: "rgba(34,39,69,0.92)", lensRim: "rgba(84,92,140,0.9)",
  track: "rgba(200,210,255,0.06)", hairline: "rgba(56,60,93,0.95)", barFill: "rgba(20,23,56,0.66)", barFillStill: "rgba(22,25,60,0.96)", keyFill: "#222745",
  glassGloss: "rgba(220,228,255,0.06)", rimHi: "rgba(200,210,255,0.42)", rimLo: "rgba(42,46,82,0.6)", innerShade: "rgba(4,6,24,0.32)", dropShadow: "rgba(3,5,20,0.55)",
  orbA: "#4C50C8", orbB: "#1E6C8A", orbC: "#2D4E9E", orbOpacity: 0.2, storyRing: ["#A9BCFF", "#8C72E0", "#5CB8D0"],
  blush: "#7DB4E0", blushFill: 0.08, blushRim: 0.32, orbCore: "#C9D5FF", orbEdge: "#262B55", objectLine: "rgba(235,238,255,0.55)",
  ring: ["#5CB8D0", "#B4BE84"], peek: "#222745",
  // Jewels: no red in navy. Ruby (errors, losses, streaks, third place) becomes a warm amber; gold is the reference's dot.
  ruby: "#F2A65A", rubyFill: "rgba(242,166,90,0.13)", gold: "#E3B94E", goldFill: "rgba(227,185,78,0.12)",
};

type ThemeValue = { scheme: Scheme; colors: Palette };
export const ThemeContext = createContext<ThemeValue>({ scheme: "dark", colors: dark });
export const useTheme = () => useContext(ThemeContext);

// Static default (dark) for places that render before the provider (never used for themed UI).
export const colors = dark;

export const space = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, "2xl": 32, "3xl": 48 } as const;
export const radius = { sm: 6, md: 12, lg: 20, xl: 26, pill: 999 } as const;

// Typography (pocket h): Geist, bundled locally, three weights. Tabular numbers everywhere.
export const fonts = { regular: "Geist-400", medium: "Geist-500", semibold: "Geist-600", bold: "Geist-700" } as const;
export const type = {
  display: { fontFamily: fonts.semibold, fontSize: 30, lineHeight: 36, letterSpacing: -0.6 },
  title: { fontFamily: fonts.semibold, fontSize: 24, lineHeight: 30, letterSpacing: -0.4 },
  // section: WCAG large-text bold (≥ 18.66px at 700) for "Explore" and tile titles.
  section: { fontFamily: fonts.bold, fontSize: 19, lineHeight: 24, letterSpacing: -0.3 },
  headline: { fontFamily: fonts.semibold, fontSize: 18, lineHeight: 24, letterSpacing: -0.2 },
  body: { fontFamily: fonts.regular, fontSize: 15, lineHeight: 22, letterSpacing: 0 },
  callout: { fontFamily: fonts.regular, fontSize: 14, lineHeight: 20, letterSpacing: 0 },
  label: { fontFamily: fonts.medium, fontSize: 14, lineHeight: 18, letterSpacing: 0 },
  caption: { fontFamily: fonts.medium, fontSize: 12, lineHeight: 16, letterSpacing: 0.1 },
  eyebrow: { fontFamily: fonts.medium, fontSize: 11, lineHeight: 14, letterSpacing: 1.2 },
} as const;
export type TypeVariant = keyof typeof type;

// Phase 34c (Colour life, owner refinement: "a whisper inside glass"): the hues of the study screens. Never painted as
// blocks: `stroke` = thin strokes, icons, markers, rings (non-text); `ink` = small tinted text (light: deep, ≥ 4.5:1 on
// the pearl glass; Royal Navy: white, colour stays on fills / markers / strokes); `wash` = the faint glass tint.
export type HueKey = "teal" | "coral" | "pink" | "sky" | "violet" | "amber" | "green" | "rose" | "indigo" | "cyan";
export type Hue = { stroke: string; ink: string; wash: string };
const hue = (stroke: string, ink: string, a: number): Hue => {
  const n = parseInt(stroke.slice(1), 16);
  return { stroke, ink, wash: `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})` };
};
export const hues: Record<"light" | "dark", Record<HueKey, Hue>> = {
  light: {
    teal: hue("#2BB5A8", "#0C6A62", 0.075), coral: hue("#EE7070", "#A23A3C", 0.07), pink: hue("#EE8DB2", "#963462", 0.07),
    sky: hue("#46A3E0", "#1D5C8C", 0.075), violet: hue("#8F74DA", "#5737A0", 0.07), amber: hue("#D9982A", "#7A4E05", 0.08),
    green: hue("#22B573", "#0B5E3B", 0.08), rose: hue("#E07595", "#962F4E", 0.07), indigo: hue("#6275DA", "#2F3E9E", 0.07), cyan: hue("#3BB7CC", "#0F6676", 0.075),
  },
  dark: {
    teal: hue("#7FDCD2", "#FFFFFF", 0.1), coral: hue("#FF9C9C", "#FFFFFF", 0.09), pink: hue("#F7B3CC", "#FFFFFF", 0.09),
    sky: hue("#8CCBF5", "#FFFFFF", 0.1), violet: hue("#B9A6F5", "#FFFFFF", 0.1), amber: hue("#F2C66B", "#FFFFFF", 0.09),
    green: hue("#6FE0A8", "#FFFFFF", 0.1), rose: hue("#F5A3BB", "#FFFFFF", 0.09), indigo: hue("#A3B1FF", "#FFFFFF", 0.1), cyan: hue("#86DDEA", "#FFFFFF", 0.1),
  },
};
/** The inner screens' light-teal base (light: a luminous pearl-aqua that lifts the page; navy: a faint teal glow)
 *  and the exam's corner glow (JEE pale coral; NEET pale pink over the teal). */
export const innerWash = {
  // light: a luminous pearl-aqua (#EAF8F7 → #F7FBFC) laid nearly opaque over the backdrop, so the page reads lucid, never
  // grey; a faint iridescent lavender-pink sheen rises from the bottom-left corner
  light: { base: ["rgba(234,248,247,0.95)", "rgba(240,250,250,0.93)", "rgba(247,251,252,0.92)"], sheen: "rgba(236,228,255,0.55)", sheen2: "rgba(255,236,246,0.22)", JEE: "rgba(253,228,228,0.55)", NEET: "rgba(253,230,239,0.55)" },
  dark: { base: ["rgba(92,184,208,0.12)", "rgba(92,184,208,0.07)", "rgba(92,184,208,0)"], sheen: null, sheen2: null, JEE: "rgba(255,156,156,0.09)", NEET: "rgba(247,179,204,0.09)" },
} as const;
/** The pearl sheen along a tinted glass's top edge: a white hairline with a blush of pink just under it. */
export const pearl = { light: { top: "rgba(255,255,255,0.95)", blush: "rgba(255,226,242,0.6)" }, dark: { top: "rgba(235,240,255,0.42)", blush: "rgba(255,215,235,0.28)" } } as const;
