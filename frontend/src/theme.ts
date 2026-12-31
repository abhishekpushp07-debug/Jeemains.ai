// Wit Cards design tokens (Phase 1, pocket d). Keys of the "color" block match /app/design_guidelines.json;
// the glass keys below them are Wit Cards' own. Two themes: dark smoked glass and light pearl glass.
// One quiet accent per theme (ice periwinkle). Everything else is near-monochrome.
import { createContext, useContext } from "react";

export type Scheme = "light" | "dark";

const dark = {
  name: "dark" as string, // the palette's name (keys its gradients)
  surface: "#0A0E1A",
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
  bgTop: "#0A0E1A", // Phase 141: one plain deep near-black navy page (was a three-stop gradient)
  bgMid: "#0A0E1A",
  bgBottom: "#0A0E1A",
  bgDiagonal: false, // Royal Navy's backdrop runs top-left → bottom-right; the others stay vertical
  glowCool: "#A9BCFF",
  glowCoolOpacity: 0,
  glowSoft: "#FFFFFF",
  glowSoftOpacity: 0,

  // Glass (pocket e): cheap fills + rims + inner highlight
  glassTop: "rgba(255,255,255,0.06)", // Phase 141: clean white-on-dark glass, one rim, one shadow
  glassBottom: "rgba(255,255,255,0.06)",
  glassHighlight: "rgba(255,255,255,0)",
  rim: "rgba(255,255,255,0.12)",
  rimBright: "rgba(255,255,255,0.18)",
  innerLight: "rgba(255,255,255,0)",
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
  glassGloss: "rgba(255,255,255,0)",
  rimHi: "rgba(255,255,255,0.12)",
  rimLo: "rgba(255,255,255,0.12)",
  innerShade: "rgba(0,0,0,0)",
  dropShadow: "rgba(0,0,0,0.55)",
  // Luminous background orbs (low saturation): periwinkle, a hint of violet, a hint of teal
  orbA: "#7C93E6",
  orbB: "#6E5CB6",
  orbC: "#3F8F9C",
  orbOpacity: 0,
  // Story ring boundary (Revision 4): ice periwinkle → violet → deep crimson
  storyRing: ["#A9BCFF", "#8C72E0", "#B3264A"] as string[],
  // The owner's one exception to the one-accent rule (REQ-86/88/89), Home's 2×2 tiles only:
  // dark = a whisper of blood red (deep crimson), light = a whisper of baby pink
  blush: "#A3122A",
  blushFill: 0,
  blushRim: 0,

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
  // Phase 141 (REQ-14101..14106): CRED-like clean glass. A plain near-white page, big plain near-black labels, quiet grey
  // secondary text, ONE red accent for state, glass = translucent white + one hairline rim + one soft shadow.
  surface: "#F7F8FA",
  onSurface: "#121418",
  surfaceSecondary: "rgba(255,255,255,0.72)",
  onSurfaceSecondary: "#121418",
  surfaceTertiary: "#FFFFFF",
  onSurfaceTertiary: "#121418",
  surfaceInverse: "#121418",
  onSurfaceInverse: "#FFFFFF",
  brand: "#D3263A",
  brandPrimary: "#D3263A",
  onBrandPrimary: "#FFFFFF",
  brandSecondary: "#D3263A",
  onBrandSecondary: "#FFFFFF",
  brandTertiary: "rgba(211,38,58,0.08)",
  onBrandTertiary: "#B01E30",
  success: "#D3263A",
  onSuccess: "#FFFFFF",
  warning: "#D3263A",
  onWarning: "#FFFFFF",
  error: "#D3263A",
  onError: "#FFFFFF",
  info: "#D3263A",
  onInfo: "#FFFFFF",
  border: "rgba(18,20,24,0.10)",
  borderStrong: "rgba(18,20,24,0.16)",
  divider: "rgba(18,20,24,0.07)",
  muted: "#5C616E",
  onBrand: "#FFFFFF",

  // plain, high-contrast labels (all >= 4.5:1 on #F7F8FA and on the white glass)
  text: "#121418",
  textLarge: "#121418",
  textHalo: "transparent",
  textSecondary: "#454A56",
  textTertiary: "#5C616E",
  iconMuted: "#3A3F4B",
  ctaBg: "#121418",
  ctaText: "#FFFFFF",
  // main action: a plain black pill (the reference's "INSTANT" pill), white label
  ctaFillTop: "#121418",
  ctaFill: "#121418",
  ctaRim: "#121418",
  ctaGlow: "rgba(0,0,0,0)",
  ctaLabel: "#FFFFFF",
  inputText: "#121418",

  // one plain page colour (no gradient, no art)
  bgTop: "#F7F8FA",
  bgMid: "#F7F8FA",
  bgBottom: "#F7F8FA",
  bgDiagonal: false,
  glowCool: "#F7F8FA",
  glowCoolOpacity: 0,
  glowSoft: "#FFFFFF",
  glowSoftOpacity: 0,

  // clean glass: translucent white fill, one hairline rim, one soft shadow (no sheen, highlight or inner shade)
  glassTop: "rgba(255,255,255,0.78)",
  glassBottom: "rgba(255,255,255,0.78)",
  glassHighlight: "rgba(255,255,255,0)",
  rim: "rgba(18,20,24,0.08)",
  rimBright: "rgba(18,20,24,0.12)",
  innerLight: "rgba(255,255,255,0)",
  shadow: "rgba(18,20,24,0.08)",
  lensTop: "#FFFFFF",
  lensBottom: "#FFFFFF",
  lensRim: "rgba(18,20,24,0.10)",
  track: "rgba(18,20,24,0.04)",
  hairline: "rgba(18,20,24,0.10)",
  barFill: "rgba(255,255,255,0.86)",
  barFillStill: "rgba(255,255,255,0.97)",
  keyFill: "#FFFFFF",
  blurTint: "light",

  glassGloss: "rgba(255,255,255,0)",
  rimHi: "rgba(18,20,24,0.08)",
  rimLo: "rgba(18,20,24,0.08)",
  innerShade: "rgba(0,0,0,0)",
  dropShadow: "rgba(18,20,24,0.14)",
  orbA: "#F7F8FA",
  orbB: "#F7F8FA",
  orbC: "#F7F8FA",
  orbOpacity: 0,
  storyRing: ["#D9DBE1", "#D9DBE1"],
  blush: "#FFFFFF",
  blushFill: 0,
  blushRim: 0,

  orbCore: "#FFFFFF",
  orbEdge: "#D9DBE1",
  objectLine: "rgba(18,20,24,0.42)",
  ring: null,
  peek: null,
  sapphire: "#2B4FD0",
  emerald: "#0C8460",
  ruby: "#C21D3D",
  gold: "#8A6620",
  silver: "#5E6878",
  sapphireFill: "rgba(43,79,208,0.08)",
  emeraldFill: "rgba(12,132,96,0.09)",
  rubyFill: "rgba(194,29,61,0.08)",
  goldFill: "rgba(138,102,32,0.09)",
};

export const palettes = { dark, light };

/** Phase 36a: Home story rings: a vivid complementary gradient per subject (the same in both themes), slowly turning. */
/** Phase 36a follow-up: JEELIVE's Quiz key (the same in both themes, like the dock it rises from) and its gold label. */
export const quizKey = {
  disc: "#0B0B0D", glow: "#4D7CFF", rim: "#8FA7F5", rimGlow: "rgba(143,167,245,0.75)",
  core: "#FFEFCD", coreEdge: "#FF8A2A", glint: "#FFFFFF",
  label: { light: "#9A6412", dark: "#FFC24D" }, // gold; the light bar's is deeper to stay readable
  labelGlow: "rgba(255,122,47,0.6)", // the navy bar's soft fire glow under "QUIZ"
};

export const storyRing = {
  band: ["#FDCB52", "#FA7E1E", "#D62976", "#962FBF"] as readonly string[], // Phase 36a2: Instagram-like gold → orange → magenta → purple
  gloss: "rgba(255,255,255,0.28)", ray: "rgba(255,255,255,0.85)", clear: "rgba(255,255,255,0)",
  /** each ring's bold icon colour on navy's lucent droplet */
  // Phase 141: monochrome line icons on the clean ring faces (were one colour per subject)
  icon: { Physics: "#FFFFFF", Chemistry: "#FFFFFF", Maths: "#FFFFFF", Botany: "#FFFFFF", Zoology: "#FFFFFF", Dream: "#FFFFFF", Biology: "#FFFFFF" } as Record<string, string>,
  /** Phase 36a2: the Home face is a glossy pearl water droplet. Light: a translucent pearl-white body; navy: lucent
   *  glass with a pearl sheen (never a dark disc). `tint` is each subject's faint colour, `iconLight` its deeper icon. */
  pearl: {
    light: { top: "rgba(255,255,255,0.97)", bottom: "rgba(233,241,247,0.94)", spec: "rgba(255,255,255,1)", reflect: "rgba(255,255,255,0.85)", edge: "rgba(110,130,160,0.22)", tint: 0.2 },
    dark: { top: "rgba(255,255,255,0.22)", bottom: "rgba(190,205,255,0.09)", spec: "rgba(255,255,255,0.7)", reflect: "rgba(255,255,255,0.3)", edge: "rgba(0,0,20,0.35)", tint: 0.26 },
  },
  tint: { Physics: "rgba(60,150,230,1)", Chemistry: "rgba(140,90,220,1)", Maths: "rgba(240,140,60,1)", Botany: "rgba(60,180,110,1)", Zoology: "rgba(230,90,120,1)", Biology: "rgba(60,180,110,1)", Dream: "rgba(220,110,150,1)" } as Record<string, string>,
  iconLight: { Physics: "#121418", Chemistry: "#121418", Maths: "#121418", Botany: "#121418", Zoology: "#121418", Biology: "#121418", Dream: "#121418" } as Record<string, string>,
};

/** Phase 36a: Home's three Rank cards in coloured glass: Cut off light-teal, Rank (World) blood-red with white text,
 *  Target royal gold. `ink: "white"` cards draw their words in white in both themes. */
export const rankSkin = {
  teal: { light: { from: "rgba(190,240,234,0.92)", to: "rgba(226,248,245,0.9)", rim: "rgba(43,166,181,0.45)", glow: "rgba(43,166,181,0.22)" },
    dark: { from: "rgba(43,166,181,0.26)", to: "rgba(30,110,140,0.18)", rim: "rgba(134,221,234,0.42)", glow: "rgba(134,221,234,0.18)" } },
  blood: { light: { from: "rgba(184,18,46,0.96)", to: "rgba(122,8,30,0.96)", rim: "rgba(255,150,160,0.55)", glow: "rgba(255,120,130,0.3)" },
    dark: { from: "rgba(170,16,42,0.92)", to: "rgba(100,6,24,0.92)", rim: "rgba(255,150,160,0.45)", glow: "rgba(255,120,130,0.24)" } },
  /** Phase 36a2: the Target card is glossy tangerine-orange glass (not yellow / gold) */
  orange: { light: { from: "rgba(255,178,92,0.97)", to: "rgba(252,128,36,0.96)", rim: "rgba(214,92,14,0.55)", glow: "rgba(255,232,200,0.6)" },
    dark: { from: "rgba(255,178,92,0.97)", to: "rgba(252,128,36,0.96)", rim: "rgba(255,196,140,0.6)", glow: "rgba(255,232,200,0.5)" } }, // (unused: the orange card keeps its light glass in navy)
};
/** Phase 36a2: the deep ink of the words on the light tangerine card (≥ 4.5:1 on its deepest orange) */
export const orangeInk = { ...light, text: "#3A1606", textSecondary: "rgba(58,22,6,0.92)", textTertiary: "rgba(58,22,6,0.9)", textLarge: "#3A1606", textHalo: "transparent",
  onSurface: "#3A1606", hairline: "rgba(58,22,6,0.28)", surfaceSecondary: "rgba(255,255,255,0.32)" };
export const whiteInk = { ...dark, text: "#FFFFFF", textSecondary: "rgba(255,255,255,0.9)", textTertiary: "rgba(255,255,255,0.8)", textLarge: "#FFFFFF", textHalo: "transparent",
  onSurface: "#FFFFFF", hairline: "rgba(255,255,255,0.4)", surfaceSecondary: "rgba(255,255,255,0.16)" };

/** Phase 34h Story streak flame: ember → gold when today is done; a richer static glow on milestones. */
export const flame = {
  ember: "#E2412B", gold: "#F6B23C", rim: "rgba(246,178,60,0.55)",
  glow: "rgba(246,178,60,0.16)", richGlow: "rgba(246,160,60,0.24)",
  pillLit: { light: "rgba(255,238,218,0.92)", dark: "rgba(255,160,90,0.14)" },
  scrim: "rgba(0,0,0,0.35)", chip: "rgba(20,12,8,0.78)", chipText: "#FFFFFF",
};

/** Phase 34f: the chapter-stories viewer reads on true black in both themes: white text and formulas, the section
 *  bands as calm dark glass with their colour markers, diagrams on a soft pearl plate, a faint exam glow at the top. */
export const story = {
  bg: "#0A0E1A", // Phase 141: the app's one deep near-black navy (was true black)
  glow: { JEE: "rgba(246,185,138,0.22)", NEET: "rgba(243,163,180,0.22)" },
  plate: "rgba(246,249,252,0.96)", plateRim: "rgba(255,255,255,0.7)",
  seg: { done: "#FFFFFF", next: "rgba(255,255,255,0.28)" },
  chip: "rgba(255,255,255,0.12)", chipRim: "rgba(255,255,255,0.24)",
  shimmer: "rgba(255,255,255,0.14)",
  // Phase 39b, the College Story viewer: info cards are calm glass over a dimmed backdrop photo; photo captions sit on a scrim
  dim: "rgba(0,0,0,0.64)", panel: "rgba(14,16,26,0.62)", scrim: ["rgba(0,0,0,0)", "rgba(0,0,0,0.78)"] as const, chromeScrim: ["rgba(0,0,0,0.88)", "rgba(0,0,0,0.6)", "rgba(0,0,0,0)"] as const, link: "#9CC8FF",
  palette: {
    ...dark, text: "#FFFFFF", textSecondary: "rgba(255,255,255,0.84)", textTertiary: "rgba(255,255,255,0.64)", textLarge: "#FFFFFF", textHalo: "transparent",
    onSurface: "#FFFFFF", iconMuted: "rgba(255,255,255,0.72)", hairline: "rgba(255,255,255,0.18)", glassTop: "rgba(255,255,255,0.10)", rimBright: "rgba(255,255,255,0.3)", muted: "rgba(255,255,255,0.64)",
  },
};
export type Palette = typeof dark;

// Dark mode = Royal Navy only (Phase 29b, REQ-750/751; owner reference design_refs/navy_dark_ref.png). A complete palette
// over the classic dark keys: a soft diagonal navy backdrop, navy glass, all text and line icons in white tones, no maroon.
// The classic `dark` above stays for Rank's app chrome and Rapid Fire's few shared screens.
export const navy: Palette = {
  ...dark, name: "navy",
  // Phase 141: one deep near-black navy page, clean white-on-dark glass (fill + one rim + one shadow), plain white
  // labels, quiet grey secondary text, ONE red accent for state.
  surface: "#0A0E1A", onSurface: "#FFFFFF", surfaceSecondary: "rgba(255,255,255,0.06)", onSurfaceSecondary: "#FFFFFF", surfaceTertiary: "#161B2A", onSurfaceTertiary: "#FFFFFF",
  surfaceInverse: "#F4F5F8", onSurfaceInverse: "#0A0E1A",
  brand: "#FF6B78", brandPrimary: "#FF6B78", onBrandPrimary: "#0A0E1A", brandSecondary: "#FF6B78", onBrandSecondary: "#0A0E1A", brandTertiary: "rgba(255,107,120,0.12)", onBrandTertiary: "#FF8F99",
  success: "#FF6B78", warning: "#FF6B78", error: "#FF6B78", info: "#FF6B78", onSuccess: "#0A0E1A", onWarning: "#0A0E1A", onError: "#0A0E1A", onInfo: "#0A0E1A", onBrand: "#0A0E1A",
  border: "rgba(255,255,255,0.12)", borderStrong: "rgba(255,255,255,0.2)", divider: "rgba(255,255,255,0.08)", muted: "#A6ACBA",
  text: "#FFFFFF", textLarge: "#FFFFFF", textHalo: "transparent", textSecondary: "#CDD1DC", textTertiary: "#A6ACBA", iconMuted: "#CDD1DC",
  ctaBg: "#F4F5F8", ctaText: "#0A0E1A", ctaFillTop: "#F4F5F8", ctaFill: "#F4F5F8", ctaRim: "#F4F5F8", ctaGlow: "rgba(0,0,0,0)", ctaLabel: "#0A0E1A", inputText: "#FFFFFF",
  bgTop: "#0A0E1A", bgMid: "#0A0E1A", bgBottom: "#0A0E1A", bgDiagonal: false, glowCool: "#0A0E1A", glowCoolOpacity: 0, glowSoft: "#0A0E1A", glowSoftOpacity: 0,
  glassTop: "rgba(255,255,255,0.06)", glassBottom: "rgba(255,255,255,0.06)", glassHighlight: "rgba(255,255,255,0)", rim: "rgba(255,255,255,0.12)", rimBright: "rgba(255,255,255,0.18)",
  innerLight: "rgba(255,255,255,0)", shadow: "rgba(0,0,0,0.45)", lensTop: "rgba(255,255,255,0.14)", lensBottom: "rgba(255,255,255,0.14)", lensRim: "rgba(255,255,255,0.22)",
  track: "rgba(255,255,255,0.05)", hairline: "rgba(255,255,255,0.12)", barFill: "rgba(22,27,42,0.9)", barFillStill: "rgba(22,27,42,0.97)", keyFill: "#161B2A",
  glassGloss: "rgba(255,255,255,0)", rimHi: "rgba(255,255,255,0.12)", rimLo: "rgba(255,255,255,0.12)", innerShade: "rgba(0,0,0,0)", dropShadow: "rgba(0,0,0,0.55)",
  orbA: "#0A0E1A", orbB: "#0A0E1A", orbC: "#0A0E1A", orbOpacity: 0, storyRing: ["rgba(255,255,255,0.2)", "rgba(255,255,255,0.2)"],
  blush: "#0A0E1A", blushFill: 0, blushRim: 0, orbCore: "#C9D5FF", orbEdge: "#262B3D", objectLine: "rgba(235,238,255,0.55)",
  ring: null, peek: null,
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

// Phase 34e Water Glass (the owner's pick, Lab D) on the real study screens: a water-glass sheet over a pearl-aqua
// page. JEE: the deep water-teal sheet (white text). NEET: a light baby-pink + light-teal sheet (deep ink); in navy
// both are luminous glass with white text, the tints only as glows and rims. Insides add a whisper of champagne yellow.
// Phase 141 (REQ-14102): the water-glass sheets became clean glass. Light: translucent white + a hairline rim, near-black
// ink (pale); dark: white-on-dark glass, white ink (deep). No tinted sheet, refraction band, caustic or exam glow.
type Tri = readonly [string, string, string];
export type WaterInk = { on: string; soft: string; faint: string; track: string };
const LW: Tri = ["rgba(255,255,255,0.8)", "rgba(255,255,255,0.8)", "rgba(255,255,255,0.8)"];
const DW: Tri = ["rgba(255,255,255,0.06)", "rgba(255,255,255,0.06)", "rgba(255,255,255,0.06)"];
const LR = "rgba(18,20,24,0.10)", DR = "rgba(255,255,255,0.12)";
export const water = {
  sheet: { light: { JEE: LW, NEET: LW }, dark: { JEE: DW, NEET: DW } } as Record<"light" | "dark", Record<"JEE" | "NEET", Tri>>,
  rim: { light: { JEE: LR, NEET: LR }, dark: { JEE: DR, NEET: DR } },
  /** the one soft shadow under a light sheet */
  lift: "0 8px 24px -12px rgba(18,20,24,0.22)",
  /** Phase 36c: the dim behind the shared glass sheet */
  scrim: { light: "rgba(18,20,24,0.32)", dark: "rgba(0,0,0,0.6)" },
  ink: {
    deep: { on: "#FFFFFF", soft: "#CDD1DC", faint: "rgba(255,255,255,0.16)", track: "rgba(255,255,255,0.06)" },
    pale: { on: "#121418", soft: "#454A56", faint: "rgba(18,20,24,0.10)", track: "rgba(18,20,24,0.04)" },
  } as Record<"deep" | "pale", WaterInk>,
  refraction: { deep: "rgba(255,255,255,0)", pale: "rgba(255,255,255,0)" },
  caustic: { deep: { thread: "rgba(255,255,255,0)", ripple: "rgba(255,255,255,0)" }, pale: { thread: "rgba(255,255,255,0)", ripple: "rgba(255,255,255,0)" } },
  confetti: ["#2BA6B5", "#F6B98A", "#E58DB0", "#F2C46B", "#8FD9CB"],
  pillGlow: { JEE: "none", NEET: "none" },
  page: { light: ["#F7F8FA", "#F7F8FA", "#F7F8FA"], dark: ["#0A0E1A", "#0A0E1A", "#0A0E1A"] } as Record<"light" | "dark", Tri>,
  glow: { light: { NEET: "rgba(255,255,255,0)", yellow: "rgba(255,255,255,0)" }, dark: { NEET: "rgba(255,255,255,0)", yellow: "rgba(255,255,255,0)" } },
  /** the chips: clean glass; the chosen one a plain ink outline */
  chip: {
    light: { base: "rgba(255,255,255,0.8)", rim: LR, JEE: { fill: "rgba(18,20,24,0.06)", ink: "#121418" }, NEET: { fill: "rgba(18,20,24,0.06)", ink: "#121418" } },
    dark: { base: "rgba(255,255,255,0.06)", rim: DR, JEE: { fill: "rgba(255,255,255,0.14)", ink: "#FFFFFF" }, NEET: { fill: "rgba(255,255,255,0.14)", ink: "#FFFFFF" } },
  },
  /** the Wit Card: one clean glass panel */
  card: {
    light: { JEE: { base: "rgba(255,255,255,0.86)", deep: "rgba(255,255,255,0.86)", rim: LR, glow: "rgba(0,0,0,0)" }, NEET: { base: "rgba(255,255,255,0.86)", deep: "rgba(255,255,255,0.86)", rim: LR, glow: "rgba(0,0,0,0)" } },
    dark: { JEE: { base: "rgba(255,255,255,0.06)", deep: "rgba(255,255,255,0.06)", rim: DR, glow: "rgba(0,0,0,0)" }, NEET: { base: "rgba(255,255,255,0.06)", deep: "rgba(255,255,255,0.06)", rim: DR, glow: "rgba(0,0,0,0)" } },
  },
  bandUnder: { light: "rgba(255,255,255,0)", dark: "rgba(255,255,255,0)" },
  /** the insides' hue: monochrome now (subject colours stay as small markers elsewhere) */
  hue: {
    light: { JEE: { stroke: "#121418", ink: "#121418", wash: "rgba(18,20,24,0.04)" }, NEET: { stroke: "#121418", ink: "#121418", wash: "rgba(18,20,24,0.04)" } },
    dark: { JEE: { stroke: "#FFFFFF", ink: "#FFFFFF", wash: "rgba(255,255,255,0.06)" }, NEET: { stroke: "#FFFFFF", ink: "#FFFFFF", wash: "rgba(255,255,255,0.06)" } },
  } as Record<"light" | "dark", Record<"JEE" | "NEET", Hue>>,
} as const;

// Phase 34d Design Lab (hidden /design-lab, for the owner to pick a chapter-selection look; no live screen uses these).
// Deep fields carry white text only (all ≥ 7:1); pearl tiles carry the theme's text.
export const lab = {
  /** A: deep jewel header panels per subject, the same in both looks (white text). */
  jewel: {
    Physics: ["#1D3F95", "#122A68", "#0D1F52"], Chemistry: ["#4B2D93", "#321D68", "#24154F"], Mathematics: ["#8C5A12", "#633E0B", "#4A2E08"],
    Biology: ["#0F6049", "#0A4535", "#073428"], Botany: ["#0F6049", "#0A4535", "#073428"], Zoology: ["#7C2B52", "#571C3A", "#41142B"],
  } as Record<string, readonly [string, string, string]>,
  /** B: the deep tinted field under the whole page (subject-tinted teal-indigo), per look. */
  field: {
    light: { Physics: ["#163A63", "#1A2D6B", "#132251"], Biology: ["#0F4A4C", "#123A57", "#0F2B45"] },
    dark: { Physics: ["#0A1634", "#0F1A48", "#0A1230"], Biology: ["#072A2E", "#0B2240", "#081A30"] },
  } as Record<"light" | "dark", Record<string, readonly [string, string, string]>>,
  /** Glass that glows on a deep field (B tiles, A switch). */
  pearl: { light: "rgba(255,255,255,0.93)", dark: "rgba(214,226,255,0.12)" },
  pearlRim: { light: "rgba(255,255,255,1)", dark: "rgba(225,233,255,0.34)" },
  onDeep: "#FFFFFF", onDeepSoft: "rgba(255,255,255,0.84)", onDeepFaint: "rgba(255,255,255,0.22)", deepTrack: "rgba(255,255,255,0.14)",
  /** C: the frosted darker strip over the grid. */
  strip: { light: "rgba(30,56,120,0.09)", dark: "rgba(3,6,26,0.46)" },
  gloss: "rgba(255,255,255,0.16)",
  tileShadow: { light: "0 6px 22px rgba(2,10,30,0.28)", dark: "0 6px 22px rgba(0,0,0,0.3)" },
  tileSheen: { light: "rgba(255,255,255,1)", dark: "rgba(235,242,255,0.3)" },
} as const;

// ---------- Phase 63a: Liquid Glass ("water droplet") tokens ----------
// One material for every navigation surface and control (src/glass/liquid). Per palette: the fill over real blur
// (`tint`), a denser fill over bright / busy content (`tintBusy`, REQ-6313), the no-blur fallback (`fallback`, still
// translucent, REQ-6304) and the Reduce Transparency surface (`solid`, REQ-6305); the specular top-edge line, the top
// sheen, the bottom caustic, the 1 px light inner rim and the darker outer hairline; the lens and the press glow.
export type LiquidTokens = {
  tint: string; tintBusy: string; fallback: string; solid: string; nativeTint: string; scheme: "light" | "dark";
  spec: string; sheen: string; caustic: string; rimIn: string; rimOut: string; shadow: string; shadowBusy: string;
  lensTop: string; lensBottom: string; lensRim: string; lensSpec: string; lensInk: string; lensGlow: string; lensShadow: string;
  glow: string; track: string; trackRim: string; knob: string;
};
// Phase 141 (REQ-14102): the material is now clean glass only - a translucent fill, ONE hairline rim (rimOut) and ONE
// soft shadow. The old sheen / caustic / specular / inner-rim / glow keys stay as transparent so callers keep compiling.
const liquidLight: LiquidTokens = {
  tint: "rgba(255,255,255,0.82)", tintBusy: "rgba(255,255,255,0.9)", fallback: "rgba(255,255,255,0.9)", solid: "#FFFFFF", nativeTint: "rgba(255,255,255,0.82)", scheme: "light",
  spec: "rgba(255,255,255,0)", sheen: "rgba(255,255,255,0)", caustic: "rgba(255,255,255,0)", rimIn: "rgba(255,255,255,0)", rimOut: "rgba(18,20,24,0.10)",
  shadow: "0 8px 24px -12px rgba(18,20,24,0.22)", shadowBusy: "0 10px 28px -12px rgba(18,20,24,0.26)",
  lensTop: "#FFFFFF", lensBottom: "#FFFFFF", lensRim: "rgba(18,20,24,0.10)", lensSpec: "rgba(255,255,255,0)", lensInk: "#121418", lensGlow: "transparent",
  lensShadow: "0 2px 8px -2px rgba(18,20,24,0.18)",
  glow: "rgba(255,255,255,0)", track: "rgba(18,20,24,0.04)", trackRim: "rgba(18,20,24,0.10)", knob: "#FFFFFF",
};
const liquidNavy: LiquidTokens = {
  tint: "rgba(22,27,42,0.9)", tintBusy: "rgba(22,27,42,0.94)", fallback: "rgba(22,27,42,0.94)", solid: "#161B2A", nativeTint: "rgba(22,27,42,0.9)", scheme: "dark",
  spec: "rgba(255,255,255,0)", sheen: "rgba(255,255,255,0)", caustic: "rgba(255,255,255,0)", rimIn: "rgba(255,255,255,0)", rimOut: "rgba(255,255,255,0.12)",
  shadow: "0 10px 28px -12px rgba(0,0,0,0.6)", shadowBusy: "0 12px 30px -12px rgba(0,0,0,0.7)",
  lensTop: "rgba(255,255,255,0.12)", lensBottom: "rgba(255,255,255,0.12)", lensRim: "rgba(255,255,255,0.2)", lensSpec: "rgba(255,255,255,0)", lensInk: "#FFFFFF", lensGlow: "transparent",
  lensShadow: "0 2px 8px -2px rgba(0,0,0,0.5)",
  glow: "rgba(255,255,255,0)", track: "rgba(255,255,255,0.05)", trackRim: "rgba(255,255,255,0.12)", knob: "#F4F5F8",
};
const liquidDark: LiquidTokens = { ...liquidNavy };
export const liquid: Record<string, LiquidTokens> = { light: liquidLight, navy: liquidNavy, dark: liquidDark };
/** The Liquid Glass tokens of a palette (by its `name`). */
export const liquidOf = (p: { name: string }) => liquid[p.name] ?? liquidNavy;
/** One radius family: controls are capsules (pill), bars 32, sheets 28, cards radius.xl. */
export const liquidRadius = { bar: 32, sheet: 28, control: 999, chip: 18 } as const;
/** Blur per surface: native (expo-blur intensity, 1–100) and web (CSS px, with saturate). */
export const liquidBlur = { bar: 42, sheet: 46, control: 28, web: { bar: 20, sheet: 24, control: 12 }, saturate: 1.8, androidReduction: 3.2 } as const;

/** Phase 138 (REQ-13817): Match's red "Select chapter" button - the owner asked for red; the same in light and dark
 *  (white on #D3263A is 5.0:1). */
export const selectRed = { fill: "#D3263A", rim: "#F0707C", label: "#FFFFFF", glow: "rgba(211,38,58,0.35)" } as const;
