// Design tokens for JEELIVE.AI. Keys match the "color" block of /app/design_guidelines.json.
import { createContext, useContext, useMemo } from "react";
import { Appearance, Platform, StyleSheet, ViewStyle, TextStyle, ImageStyle } from "react-native";
import { componentStyle } from "./websiteDesign";
import { PAINT } from "./witcircle/paint";
import { NEET_PAINT } from "./witcircle/neetPalette";

export type ColorScheme = "light" | "dark";

// Previous dark luxury palette — kept only as the base of the isolated Rapid Fire identity.
const dark = {
  surface: "#08080A",
  onSurface: "#F8FAFC",
  surfaceSecondary: "#14141C",
  onSurfaceSecondary: "#F8FAFC",
  surfaceAlt: "#0F0F14",
  surfaceTertiary: "#280D13",
  onSurfaceTertiary: "#FF6974",
  surfaceInverse: "#D91222",
  onSurfaceInverse: "#FFFFFF",
  muted: "#B0B0BF",
  mutedSecondary: "#9292A5",
  brandText: "#FF6974", // live jeelive.ai text/icon red, distinct from button fill
  brandLine: "#67202C",
  focusRing: "#FF7883",

  brand: "#D91222",
  onBrand: "#FFFFFF",
  brandPrimary: "#D91222",
  onBrandPrimary: "#FFFFFF",
  brandSecondary: "#B91020",
  onBrandSecondary: "#FFFFFF",
  brandTertiary: "#280D13",
  onBrandTertiary: "#FF6974",

  success: "#56D99A",
  onSuccess: "#10231C",
  warning: "#F1BC63",
  onWarning: "#2A2113",
  error: "#FF7883",
  onError: "#2F1118",
  info: "#FF6974",
  onInfo: "#280D13",

  border: "#2A2A38",
  borderStrong: "#454557",
  divider: "#2A2A38",

  // Legacy exam/brand aliases remain stable for existing screens and game UI.
  custom_examJee: "#D91222",
  custom_examJeeDeep: "#280D13",
  custom_examBitsat: "#D91222",
  custom_examBitsatDeep: "#280D13",
  custom_examComedk: "#14141C",
  custom_examComedkGold: "#FF6974",
  custom_series: "#160B10",
  custom_seriesBright: "#FF7883",
  custom_burgundy: "#67202C",
  custom_subjectPhysics: "#FF6974",
  custom_subjectChemistry: "#F1BC63",
  custom_subjectMaths: "#5EEAD4",
  custom_subjectBiology: "#56D99A",
  custom_darkCard: "#14141C",
  custom_amber: "#906224",
  custom_cyan: "#FF6974",
  custom_reading: "#14141C",
  custom_onReading: "#F8FAFC",
  custom_successSoft: "#10231C",
  custom_errorSoft: "#2F1118",
  custom_warningSoft: "#2A2113",
  custom_infoSoft: "#280D13",
  custom_gameBg: "#08080A",
  custom_gameCard: "#14141C",
  custom_gameCardHi: "#1A1A24",
  custom_gameLine: "#2A2A38",
  custom_neonAmber: "#F1BC63",
  custom_neonCyan: "#FF6974",
  custom_neonGreen: "#56D99A",
  custom_neonViolet: "#5EEAD4",
  custom_neonMagenta: "#FF6974",
  custom_rarityRare: "#C0C6CF",
  custom_rarityEpic: "#2DD4BF",
  custom_rarityLegendary: "#F1BC63",
  custom_rarityCommon: "#B0B0BF",
  custom_neonRed: "#FF7883",
  custom_gameMuted: "#B0B0BF",
  custom_overlay: "rgba(8,8,10,0.85)",
  custom_whiteA70: "rgba(248,250,252,0.72)",
  custom_whiteA15: "rgba(248,250,252,0.15)",

  // Exact academic-card colours from the owner's learning-workspace.css handoff.
  // Scoped tokens: changing these must not recolour Rapid Fire.
  custom_webJeeBackground: "#B00000",
  custom_webJeeAccent: "#FFE4E4",
  custom_webJeeMuted: "#FFEAEA",
  custom_webJeeLine: "#FF9494A0",
  custom_webJeeButtonInk: "#8A0000",
  custom_webBitsatBackground: "#FF9933",
  custom_webBitsatInk: "#2B1600",
  custom_webBitsatAccent: "#542600",
  custom_webBitsatMuted: "#4A230B",
  custom_webBitsatLine: "#9E4D1770",
  custom_webBitsatButton: "#3D1D0A",
  custom_webBitsatButtonInk: "#FFF7ED",
  custom_webComedkBackground: "#101115",
  custom_webComedkAccent: "#E5D5AF",
  custom_webComedkMuted: "#CDD0DA",
  custom_webComedkLine: "#DDE3EE40",
  custom_webComedkButton: "#ECEEF2",
  custom_webWhite: "#FFFFFF",
  custom_webGlass: "#FFFFFF09",
  custom_webGlassLine: "#FFFFFF1A",
  custom_webFinishStrong: "#FFFFFF20",
  custom_webFinishSoft: "#FFFFFF05",
  custom_webJeeFinish: "#FFFFFF08",
  custom_webJeeShine: "#FFFFFF40",
  custom_webBitsatShine: "#FFFFFF78",
  custom_webTransparent: "#FFFFFF00",
  custom_webShadowClear: "#00000000",
  custom_webBottomShade: "#0000000A",
  custom_webExamShadow: "#0C1835",
  custom_webLearningMaroon: "#5C0025",
  custom_webLearningCompleted: "#0284C7",
  custom_webLearningSaved: "#2563EB",
  custom_webLearningActive: "#D97706",
  custom_webLearningError: "#DC2626",
  custom_webMaroonSoft: "#FDF2F5",
  custom_webCompletedSoft: "#F0F9FF",
  custom_webCompletedInk: "#075985",
  custom_webSavedSoft: "#EFF6FF",
  custom_webSavedInk: "#1E40AF",
  custom_webActiveSoft: "#FFFBEB",
  custom_webActiveInk: "#92400E",
  custom_webErrorSoft: "#FEF2F2",
  custom_webErrorInk: "#991B1B",

  // 2026 design language: calm dark surfaces, thin lines, All India status pastels.
  custom_card: "#111117",
  custom_cardRaised: "#16161E",
  custom_cardLine: "#26262F",
  custom_cardLineStrong: "#2E2E38",
  custom_bar: "#0B0B0E",
  custom_barLine: "#1E1E26",
  custom_eyebrow: "#8A8A99",
  custom_dim: "#6E6E7A",
  custom_softText: "#D6D6E0",
  custom_pastelInk: "#1A1A22",
  custom_selectedOption: "#1C0D11",
  // The student's choice during any test (never right/wrong): green circles, light green line, faint green wash.
  custom_pick: "#22C55E", custom_pickLine: "#4ADE80", custom_pickWash: "#0F2A1B", custom_pickInk: "#6EE7A0",
  // Analysis: the 8 section pills are glossy light sky blue and light teal that keep changing places (same in both
  // palettes). Words on them are near-black: 11 : 1 or more on every tone.
  // Gloss = the soft light on the upper half, glint = the glass band that crosses on the diagonal.
  custom_sectionSky: "#A8DCFF", custom_sectionAqua: "#8CEBD6", custom_sectionPillInk: "#0F0F12",
  custom_sectionGloss: "rgba(255,255,255,0.78)", custom_sectionGlint: "rgba(255,255,255,0.95)",
  // The Analysis report card, royal (same in both palettes): a deep ruby folder face (bright corner → deep → night), its
  // tab and back darker behind it, gold foil (light, main, deep), fine gold rules, a faint gold India Gate behind the
  // words and a gold button. White title 6.8 : 1 or more, pale gold second line 5.7 : 1 or more, ruby-black on the gold.
  custom_rubyHi: "#B3132A", custom_rubyMid: "#7E0B1C", custom_rubyDeep: "#45050F", custom_rubyBack: "#6A0918", custom_rubyBackDeep: "#3A040C", custom_rubyHalo: "#7A0F22",
  custom_rubyGold: "#E9C46A", custom_rubyGoldLight: "#FFE9A8", custom_rubyGoldDeep: "#A8761C",
  custom_rubyRule: "rgba(255,200,87,0.30)", custom_rubyGate: "rgba(255,206,110,0.20)", custom_rubyGlass: "rgba(255,200,87,0.14)", custom_rubyGlassLine: "rgba(255,200,87,0.55)",
  custom_rubyInk: "#FFFFFF", custom_rubyInkSoft: "#FFE7B0", custom_rubyOnGold: "#4A0610",
  custom_rubyGloss: "rgba(255,255,255,0.12)", custom_rubyGlint: "rgba(255,236,180,0.42)",
  // My Tests tabs (glossy, same in both palettes): Completed is baby pink, In progress yellow, Saved sky blue. The open tab
  // wears its full colour; the other two rest in a softer wash of their own colour. Words are 6.5 : 1 or more on every tone.
  custom_tabPink: "#FFAFC9", custom_tabPinkDeep: "#FF82AB", custom_tabPinkSoft: "#FFD3E1", custom_tabPinkSoftDeep: "#FFBDD2", custom_tabPinkGlow: "#FF4D8F",
  custom_tabSun: "#FFEE5C", custom_tabSunDeep: "#FFD60A", custom_tabSunSoft: "#FFF29A", custom_tabSunSoftDeep: "#FFE455", custom_tabSunGlow: "#FFA200",
  custom_tabSky: "#9BDCFF", custom_tabSkyDeep: "#52BDFF", custom_tabSkySoft: "#C4E8FF", custom_tabSkySoftDeep: "#96D5FF", custom_tabSkyGlow: "#1E90FF",
  // The AITS Leaderboard's "Aas-paas" tab is orange, built the same way (words are 6.5 : 1 or more on every tone).
  custom_tabOrange: "#FFA94D", custom_tabOrangeDeep: "#FF7A1A", custom_tabOrangeSoft: "#FFD8B0", custom_tabOrangeSoftDeep: "#FFC088", custom_tabOrangeGlow: "#FF6A00",
  // Student Choice's subject tabs, built the same way: Physics red, Chemistry amber, Maths teal (words 6.5 : 1 or more),
  // and the soft wash a chosen chapter of that subject wears.
  custom_tabRed: "#FF9AA2", custom_tabRedDeep: "#FF6B76", custom_tabRedSoft: "#FFD1D5", custom_tabRedSoftDeep: "#FFBCC2", custom_tabRedGlow: "#E5343F",
  custom_tabAmber: "#FFD27A", custom_tabAmberDeep: "#FFB52E", custom_tabAmberSoft: "#FFE7B8", custom_tabAmberSoftDeep: "#FFDA94", custom_tabAmberGlow: "#E08A00",
  custom_tabTeal: "#7EEBDC", custom_tabTealDeep: "#2FD4BE", custom_tabTealSoft: "#C2F5EE", custom_tabTealSoftDeep: "#A3EEE3", custom_tabTealGlow: "#0D9488",
  custom_washPhysics: "#FFF1F2", custom_washChemistry: "#FFF7E6", custom_washMaths: "#E9FBF8",
  custom_tabInk: "#0F0F12", custom_tabInkSoft: "#3D3D47", custom_tabChip: "rgba(255,255,255,0.92)",
  custom_tabGloss: "rgba(255,255,255,0.62)", custom_tabGlint: "rgba(255,255,255,0.95)",
  custom_todayFrom: "#FFDDBF", custom_todayTo: "#FFB9CC", custom_todayInk: "#8A3350", custom_todayBody: "#5B4048", custom_todayCta: "#FFE3D6",
  custom_doneFrom: "#DDF5C8", custom_doneTo: "#BCE8A2", custom_doneInk: "#3A6B1F", custom_doneBody: "#44603A", custom_doneCta: "#DDF5C8",
  custom_upFrom: "#C7F2EC", custom_upTo: "#8FDDD3", custom_upSky: "#96D2FF", custom_upInk: "#0F5F58", custom_upBody: "#2C5753", custom_upCta: "#D2F6F1",
  custom_missFrom: "#F3E7D8", custom_missTo: "#ECD6DC", custom_missInk: "#7A4A3C", custom_missBody: "#5E4A44", custom_missCta: "#F3E7D8",
  // A finished series day's cards, result rows and score line are royal blue (the Home share card's family) with white
  // words (4.7 : 1 or more under the gloss). Green is kept for one thing only: a completed day in the day strip and the day map.
  custom_seriesRoyal: "#2F56E0", custom_seriesRoyalInk: "#FFFFFF",
  custom_seriesRoyalGloss: "rgba(255,255,255,0.14)", custom_seriesRoyalGlint: "rgba(255,255,255,0.45)",
  // The streak flame on the series page and the Streak share picture (same in both palettes): amber into hot orange into
  // red into ember. Words on the flame bar are white (4.6 : 1 or more); the picture's top words use the ember-dark ink.
  custom_fireAmber: "#FFB52E", custom_fireOrange: "#FF6F14", custom_fireRed: "#D81E1E", custom_fireEmber: "#6E0A0E", custom_fireInk: "#2A0705", custom_fireCream: "#FFF1D6",
  custom_fireBarFrom: "#D43D0A", custom_fireBarTo: "#B3121A",
  custom_fireGloss: "rgba(255,255,255,0.14)", custom_fireGlint: "rgba(255,255,255,0.45)", custom_fireGlass: "rgba(255,255,255,0.16)", custom_fireLine: "rgba(255,255,255,0.32)", custom_fireShade: "rgba(42,7,5,0.35)",
  custom_qAnswered: "#22C55E", custom_qNotAnswered: "#EF4444", custom_qMarked: "#0D9488", custom_qMarkedInk: "#5EEAD4",
  custom_qMarkedSoft: "#0B2A27", custom_qFresh: "#2A2A33", custom_qFreshLine: "#3A3A46", custom_qInk: "#FFFFFF",
  custom_gold: "#FFC94D", custom_goldDeep: "#5A3B00", custom_flame: "#FF8A3D", custom_flameSoft: "#2A160C",
  custom_goldSoft: "#2A2410", custom_missSoft: "#2A1A20",
  custom_timerAmber: "#FFB547", custom_savedBlue: "#9DB8FF", custom_mint: "#3DDC97", custom_mintSoft: "#10261A",
  custom_comedkGlow: "#8A90A6", custom_bitsatGlow: "#FF9933", custom_jeeGlow: "#B00000",
  custom_diamondFrom: "#FF4A5A", custom_diamondTo: "#A3000E",
  custom_shade: "rgba(0,0,0,0.62)",
  // Ink-black dock, promo and chip tints shared by both palettes.
  custom_dock: "#0B0B0D", custom_dockInk: "#FFFFFF", custom_dockMuted: "#7C7C85", custom_dockOrb: "#141417", custom_dockOrbLine: "#2C2C32",
  custom_chipFrom: "#FFFFFF", custom_chipTo: "#F3F3F6",
  // Home's 2x2 cards as frosted glass (owner, 9 Dec 2026): a near-white pane, a high gloss, a hairline rose rim, a soft
  // rose shadow, and a barely-there baby-pink haze forming in the top-left corner like fog.
  custom_glassTileFrom: "#FFFFFF", custom_glassTileTo: "#F6F4F9", custom_glassTileGloss: "rgba(255,255,255,0.9)", custom_glassTileClear: "rgba(255,255,255,0)",
  custom_glassTileHaze: "rgba(255,186,206,0.34)", custom_glassTileHazeSoft: "rgba(255,214,226,0.12)", custom_glassTileHazeClear: "rgba(255,214,226,0)",
  custom_glassTileRim: "rgba(214,170,190,0.38)", custom_glassTileShadow: "rgba(150,60,100,0.5)",
  // Sign-in Quiz glass card (9 Dec 2026, after the LiquidGlass look): frosted base, the soft light on its upper half,
  // the white rim, the wide soft shadow, and the thick glass rim round the ink-black dock.
  custom_quizGlassFrom: "rgba(30,31,37,0.55)", custom_quizGlassTo: "rgba(19,20,24,0.35)", custom_quizGloss: "rgba(255,255,255,0.08)", custom_quizRim: "rgba(255,255,255,0.16)",
  custom_quizShadow: "rgba(0,0,0,0.45)", custom_quizHalo: "rgba(255,255,255,0.07)", custom_quizHaloLine: "rgba(255,255,255,0.10)",
  custom_quizBase: "#131418", custom_quizBackFrom: "#2A1218", custom_quizBackTo: "#121A36", custom_quizOrbRuby: "rgba(230,40,70,0.35)", custom_quizOrbRoyal: "rgba(60,100,255,0.32)", custom_quizOrbTeal: "rgba(20,184,166,0.26)",
  // All India card: onyx → deep ruby with a soft red glow and a hairline sheen.
  custom_seriesFrom: "#0B0B0D", custom_seriesMid: "#17090D", custom_seriesTo: "#3A0912", custom_seriesGlow: "#E11D2E",
  custom_seriesSheen: "rgba(255,255,255,0.24)", custom_clear: "rgba(255,255,255,0)",
  // Home's All India card: the soft light on its upper half and the glass band that crosses it corner to corner.
  custom_seriesGloss: "rgba(255,255,255,0.11)", custom_seriesGlint: "rgba(255,255,255,0.26)",
  // The series page's cards: the streak card is baby pink (small words on it use the rose ink, 6 : 1 or more); the day
  // cards wear their status colours. All share the same white gloss and white corner-to-corner glint.
  custom_seriesPink: "#FFDCE8", custom_seriesPinkDeep: "#FFB5CE", custom_seriesPinkInk: "#5B3A46",
  custom_seriesPastelGloss: "rgba(255,255,255,0.55)", custom_seriesPastelGlint: "rgba(255,255,255,0.92)",
  // The series page's day chips and 50-day map: a day still to come is blood red with white words (6 : 1 or more); a day
  // that is over is parrot green with black words (7 : 1 or more), whether or not its paper was taken.
  custom_chipBlood: "#C1121F", custom_chipBloodDeep: "#8A0B15", custom_chipBloodInk: "#FFFFFF", custom_chipBloodSoft: "#FFE9EC",
  custom_chipBloodGloss: "rgba(255,255,255,0.26)", custom_chipBloodGlint: "rgba(255,255,255,0.58)",
  // The AITS "Analysis" button as ruby glass (9 Dec 2026): see-through ruby, a bright white rim and a high gloss.
  custom_glassRuby: "rgba(213,24,44,0.86)", custom_glassRubyDeep: "rgba(120,8,22,0.92)", custom_glassRubyGloss: "rgba(255,255,255,0.42)",
  custom_glassRubyRim: "rgba(255,255,255,0.92)", custom_glassRubyRose: "rgba(255,190,200,0.9)",
  // Home's Misfire card is that blood red with white words: a deeper rim carries its row of lights, and its name is in
  // glossy yellow (deep yellow letters, their upper half paler, a dark shade under them).
  custom_misfireRim: "#5C060D", custom_glossYellow: "#FFC61A", custom_glossYellowHi: "#FFF3A6", custom_glossYellowShade: "rgba(45,3,7,0.6)",
  // Misfire's "Naya mock banao": baby sky blue into teal, glossy. Its words are a deep navy (8.4 : 1 on the teal, 11.7 : 1
  // on the sky blue) and its small line a deep teal (5.4 : 1 or more); the round badge is white glass with a white line.
  custom_mockSky: "#BDE8FF", custom_mockTeal: "#3DD6C6", custom_mockDeep: "#0E8F86", custom_mockInk: "#06283D", custom_mockSoft: "#0E4A57",
  custom_mockGlass: "rgba(255,255,255,0.5)", custom_mockLine: "rgba(255,255,255,0.9)",
  // JEE Main's "High chance questions": baby pink into rose, glossy. Its words are blood red (6.1 : 1 on the pink, 4.7 : 1
  // on the rose) and its small line a deep maroon (7.1 : 1 or more); the round badge is white glass with a white line.
  custom_hcPink: "#FFD9E3", custom_hcRose: "#FFB3C7", custom_hcBlood: "#A8001A", custom_hcDeep: "#7A0016", custom_hcSoft: "#6E1022",
  custom_hcGlass: "rgba(255,255,255,0.55)", custom_hcLine: "rgba(255,255,255,0.92)",
  // "Matched" (the JEE Main questions that matched ours): sun yellow into amber into bright orange. Its words, numbers
  // and button are a deep brown (5.4 : 1 on the orange, 11 : 1 on the yellow); its name is that brown, glossy (a lighter
  // upper half, a pale shade under it). Chips and the facts row are white glass; fireworks are rose, violet, teal, red
  // and white (yellow ones would not show).
  custom_matchedFrom: "#FFD426", custom_matchedMid: "#FFA41C", custom_matchedTo: "#FF6A0D", custom_matchedInk: "#431407",
  custom_matchedInkHi: "#7C2D12", custom_matchedInkShade: "rgba(255,255,255,0.55)",
  custom_matchedGlass: "rgba(255,255,255,0.36)", custom_matchedLine: "rgba(255,255,255,0.72)", custom_matchedTrack: "rgba(67,20,7,0.18)",
  custom_matchedGloss: "rgba(255,255,255,0.26)", custom_matchedGlint: "rgba(255,255,255,0.78)",
  custom_matchedRose: "#FF2E7E", custom_matchedViolet: "#6D4BFF", custom_matchedTeal: "#00A38D", custom_matchedRed: "#E5172C",
  custom_chipParrot: "#96EA3A", custom_chipParrotDeep: "#46BE1B", custom_chipParrotInk: "#0F0F12", custom_chipParrotSoft: "#123F08",
  custom_chipParrotGloss: "rgba(255,255,255,0.42)", custom_chipParrotGlint: "rgba(255,255,255,0.85)",
  // Matte royal maroon for exam names; light royal blue that matches the Rapid Fire diamond, light ruby that matches NEET's red one.
  // Rank's light-teal water droplet of light (the owner, 18 Dec 2026): its ring's glow and its rim.
  custom_royalMaroon: "#7A1F35", custom_gemBlue: "#8FA8FF", custom_gemRed: "#FF8F9C", custom_dropTeal: "#2DD4BF", custom_dropTealLight: "#99F6E4",
  // Rank Card: brushed graphite with a soft blood-red glow, sparkle-silver serif and blood-red hairlines (same in both palettes).
  custom_rankFrom: "#1C1D22", custom_rankMid: "#0E0F12", custom_rankTo: "#150A0E", custom_rankGlow: "rgba(153,27,27,0.30)",
  custom_rankSheen: "rgba(255,255,255,0.11)", custom_rankBrush: "rgba(255,255,255,0.022)", custom_rankChrome: "rgba(255,255,255,0.26)",
  custom_rankSilver: "#EEF2F7", custom_rankSilverMuted: "#94A3B8", custom_rankLine: "rgba(148,163,184,0.20)",
  custom_rankBlood: "#B3172F", custom_rankBloodInk: "#F4A3AE", custom_rankBloodSoft: "rgba(179,23,47,0.22)",
  custom_rankSparkle: "#FFFFFF", custom_rankShimmer: "rgba(248,250,252,0.92)", custom_rankSilverLine: "rgba(226,232,240,0.38)",
  custom_rankTrack: "rgba(255,255,255,0.07)",
  custom_whatsapp: "#1FA855",
  // Home share card: royal blue with a soft periwinkle glow and white glass (same in both palettes).
  custom_royalFrom: "#3561F0", custom_royalMid: "#2344CC", custom_royalTo: "#142B8C", custom_royalGlow: "#9DB6FF",
  custom_royalInk: "#DCE5FF", custom_royalDeep: "#132A86", custom_royalGlass: "rgba(255,255,255,0.12)", custom_royalLine: "rgba(255,255,255,0.24)",
  // Mission share card: royal blue (bright → deep → night) with gold foil (light, main, deep, hairline, wash) and white glass (same in both palettes).
  custom_mBlueMid: "#1A36B8", custom_mBlueTo: "#0B1C6B", custom_mBlueNight: "#071241",
  custom_mGold: "#F2C14E", custom_mGoldLight: "#FFE6A3", custom_mGoldDeep: "#A8761C",
  custom_mInk: "#DCE5FF", custom_mWhite: "#FFFFFF", custom_mNavy: "#0B1C6B",
  custom_mGlass: "rgba(255,255,255,0.09)", custom_mLine: "rgba(255,255,255,0.18)",
  custom_mGoldWash: "rgba(242,193,78,0.13)", custom_mGoldLine: "rgba(242,193,78,0.45)", custom_mInkSoft: "rgba(220,229,255,0.74)",
  // Mission story list: royal-blue icon circles on the page.
  custom_royalTint: "#EEF2FF", custom_royalTintLine: "#D6DEFF",
  // Rank page stays pure black; only the cards carry colour.
  custom_rankBg: "#000000", custom_rankPanelSheen: "rgba(255,255,255,0.035)",
  // The Rank Card's one faint diagonal sheen.
  custom_metalSheenSoft: "rgba(255,255,255,0.05)",
  // Rank Card: a quiet black metal card (soft graphite corner → black) with a hairline diamond watermark.
  custom_eliteFrom: "#1F1F23", custom_eliteMid: "#121215", custom_eliteTo: "#0B0B0D", custom_eliteLine: "rgba(255,255,255,0.09)",
  // Rank tool tiles: each tile is its tool's own colour, corner to corner, with no black in it (the page behind stays black).
  // X = the colour, XDeep = its far corner, XChip = the icon circle, XLine = the circle's ring, XSoft = the small line under
  // the title. Words are white (5 : 1 or more) except on gold, where they are near-black (6 : 1 or more). Same in both palettes.
  custom_tileMaroon: "#BC1F55", custom_tileMaroonDeep: "#7C1038", custom_tileMaroonChip: "#93143F", custom_tileMaroonLine: "#FF9DBA", custom_tileMaroonSoft: "#FFE1EA",
  custom_tileIndigo: "#5B4BE0", custom_tileIndigoDeep: "#3323A6", custom_tileIndigoChip: "#4132BC", custom_tileIndigoLine: "#B9B0FF", custom_tileIndigoSoft: "#E6E2FF",
  custom_tileTeal: "#0A7B70", custom_tileTealDeep: "#06574F", custom_tileTealChip: "#07665D", custom_tileTealLine: "#6FE9D7", custom_tileTealSoft: "#DFFBF6",
  custom_tileBlood: "#D10F2A", custom_tileBloodDeep: "#B00C22", custom_tileBloodChip: "#A80B21", custom_tileBloodLine: "#FF6B78", custom_tileBloodSoft: "#FFE1E5",
  custom_tileGold: "#F2C14E", custom_tileGoldDeep: "#C98C16", custom_tileGoldChip: "#FFE08A", custom_tileGoldLine: "#8A5D00", custom_tileGoldSoft: "#3A2700",
  // Get Ready's Solution card (owner, 6 Dec 2026, SC1): the whole card baby pink, the toggle royal blue. On the pink,
  // words are deep plum (12 : 1 title, 7 : 1 small lines) and the kicker royal blue (4.9 : 1); on the royal blue, white
  // (5.8 : 1) and periwinkle-white small lines (4.6 : 1). Same in both palettes.
  custom_solPink: "#FFE0EA", custom_solPinkDeep: "#FFC2D4", custom_solInk: "#4A1830", custom_solInkSoft: "#6B2E48",
  custom_solRoyal: "#2F56E0", custom_solRoyalDeep: "#1E3BB3", custom_solRoyalLine: "#9DB6FF", custom_solRoyalSoft: "#DCE5FF",
  custom_tileViolet: "#8E3BD9", custom_tileVioletDeep: "#58169A", custom_tileVioletChip: "#6C22B5", custom_tileVioletLine: "#D2A8FF", custom_tileVioletSoft: "#F0E2FF",
  custom_tileInk: "#FFFFFF", custom_tileGoldInk: "#1C1300", custom_tileBadge: "#FFFFFF",
  custom_tileGloss: "rgba(255,255,255,0.22)", custom_tileGlint: "rgba(255,255,255,0.5)", custom_tileGoldGloss: "rgba(255,255,255,0.5)", custom_tileGoldGlint: "rgba(255,255,255,0.9)",
  // Rank forms: the gloss and the glass glint on a form's header band. A light band (yellow, teal, lime, sky blue) takes the
  // strong pair; a deep band (blood red) the soft pair, so its white words stay 4.5 : 1 or more.
  custom_formGloss: "rgba(255,255,255,0.46)", custom_formGlint: "rgba(255,255,255,0.9)", custom_formDeepGloss: "rgba(255,255,255,0.18)", custom_formDeepGlint: "rgba(255,255,255,0.5)",
  // Used by the dream meter.
  custom_tealInk: "#9CF2E3",
  // College predictor's score bar after Show: bright shining purple, with the blood red Edit button on it.
  custom_fPurpleFrom: "#B43CFF", custom_fPurpleTo: "#6A16E8", custom_fPurpleGlow: "#A855F7", custom_fPurpleHint: "#F3E8FF",
  custom_fPurpleChip: "rgba(255,255,255,0.2)", custom_fShine: "rgba(255,255,255,0.55)",
  // Dream College Meter ("Kitne marks door?"): shining purple only outside (border, header, glow); inside deep black
  // so the royal blue and teal college cards stand out.
  custom_fPurpleGlassLine: "rgba(255,255,255,0.3)", custom_fPurpleDown: "#FFC2CC",
  custom_dreamBody: "#000000", custom_dreamBodyLine: "rgba(255,255,255,0.12)", custom_dreamGlass: "rgba(255,255,255,0.06)",
  // Dream college rows: royal blue and teal cards, each with a diamond.
  custom_dreamTealFrom: "#12A594", custom_dreamTealMid: "#0B6E64", custom_dreamTealTo: "#084840", custom_dreamTrack: "rgba(0,0,0,0.32)",
  // Rank tool forms: each tool's form gets its own bright colour (main, soft wash, frame line); text on it is near-black,
  // except blood red (College predictor) which carries white text and a lighter red for words on black.
  // Rank predictor's form is maroon, as its tile: white text on it, and a rose for words on black.
  custom_fMaroon: "#B01C4F", custom_fMaroonText: "#FF8FB1", custom_fMaroonSoft: "rgba(188,31,85,0.18)", custom_fMaroonLine: "rgba(255,143,177,0.65)",
  custom_fYellow: "#FFD60A",
  custom_fTeal: "#2DE1C2", custom_fTealSoft: "rgba(45,225,194,0.12)", custom_fTealLine: "rgba(45,225,194,0.62)",
  custom_fLime: "#B5F23D", custom_fLimeSoft: "rgba(181,242,61,0.12)", custom_fLimeLine: "rgba(181,242,61,0.62)",
  custom_fBlood: "#D10F2A", custom_fBloodText: "#FF4D5E", custom_fBloodSoft: "rgba(209,15,42,0.16)", custom_fBloodLine: "rgba(255,59,78,0.75)",
  custom_fSky: "#4CC3FF", custom_fSkySoft: "rgba(76,195,255,0.12)", custom_fSkyLine: "rgba(76,195,255,0.62)",
  custom_fViolet: "#7B2CBF", custom_fVioletText: "#B983FF", custom_fVioletSoft: "rgba(123,44,191,0.18)", custom_fVioletLine: "rgba(185,131,255,0.65)",
  custom_fOn: "#0B0B0F",
  // Dream Progress Chart: grid hairlines and one colour per dream college's target line (matching its row number).
  custom_dreamGrid: "rgba(255,255,255,0.09)", custom_dreamLine1: "#9DB6FF", custom_dreamLine2: "#5EF0D6", custom_dreamLine3: "#FFC94D",
  custom_dreamLine4: "#FF8FC7", custom_dreamLine5: "#C6F36B",
  // Medal coins for list positions 1-3 (light, middle, deep, ink) and the soft wash of their rows.
  custom_medalGoldLight: "#FFF0C2", custom_medalGold: "#E7C26B", custom_medalGoldDeep: "#9A7426", custom_medalGoldInk: "#2A1D05",
  custom_medalSilverLight: "#FFFFFF", custom_medalSilver: "#CDD5E2", custom_medalSilverDeep: "#7C879B", custom_medalSilverInk: "#18202E",
  custom_medalBronzeLight: "#F8D3AE", custom_medalBronze: "#D08D55", custom_medalBronzeDeep: "#7E4A22", custom_medalBronzeInk: "#2A1508",
  custom_washGold: "rgba(231,194,107,0.14)", custom_washSilver: "rgba(205,213,226,0.10)", custom_washBronze: "rgba(208,141,85,0.12)",
  // Score 200's two target mocks, same in both palettes. WingFire is a phoenix in flight (char → flame red → ember → molten
  // gold); Bloodline is a battle (black steel → war crimson → blood red). Light = the silk's gloss, Glow = the card's outer light.
  custom_wfNight: "#170702", custom_wfDeep: "#4A1203", custom_wfMid: "#C2340A", custom_wfBright: "#FF7A1A", custom_wfGold: "#FFC94A", custom_wfLight: "#FFF1CF",
  custom_wfGlow: "#FF6A13", custom_wfLine: "rgba(255,201,74,0.42)", custom_wfInk: "#2A0E00",
  custom_blNight: "#0C0204", custom_blSteel: "#2A2D35", custom_blDeep: "#4A0610", custom_blMid: "#9E0B20", custom_blBright: "#E3132F", custom_blLight: "#FFD0D6",
  custom_blGlow: "#E3132F", custom_blLine: "rgba(255,92,112,0.42)",
  // Glass on the two tracks' dark pages.
  custom_s2Glass: "rgba(255,255,255,0.06)", custom_s2GlassLine: "rgba(255,255,255,0.11)", custom_s2Ink: "#FFFFFF", custom_s2Muted: "rgba(255,255,255,0.68)",
  custom_s2Faint: "rgba(255,255,255,0.52)", custom_s2Shine: "#FFFFFF",
  // Score 200 page's "Raktbhoomi" (battlefield) background: blood red at the top to near black, faint steel blades, embers.
  custom_warTop: "#3E040B", custom_warMid: "#1C0206", custom_warBottom: "#080103", custom_warGlow: "rgba(227,19,47,0.38)",
  custom_warBlade: "rgba(255,208,214,0.075)", custom_warEmber: "#FF5A3C", custom_warEmberHot: "#FFC08A",
  // BITSAT's card on that page, "Neeli Bijli" (a target and a rocket arrow): navy-black top-left → deep navy → ocean
  // blue, with electric cyan; Accent = its bright ice-cyan (tab, line, target, button), Light = the arrow's shaft,
  // Ink = the dark ink on the ice-cyan button.
  custom_btNight: "#020C1A", custom_btDeep: "#06305A", custom_btMid: "#0A6EA8", custom_btBright: "#22D3EE", custom_btAccent: "#7DF3FF",
  custom_btLight: "#DDFBFF", custom_btFlame: "#FF9A3C", custom_btInk: "#021826", custom_btLine: "rgba(34,211,238,0.45)",
  // BITSAT's lists on that navy: a paper's state in bright tones that read on it (in progress, completed, saved).
  custom_btAmber: "#FFB547", custom_btMint: "#3DDC97", custom_btSaved: "#9DB8FF",
  // Home's Stories ring (src/stories/Ring.tsx): Instagram's ring colours, blended into one smooth gradient that turns,
  // a glossy sheen on the face and a light ray that crosses it. The same in light and dark.
  custom_storyRing1: "#FEDA75", custom_storyRing2: "#FA7E1E", custom_storyRing3: "#D62976", custom_storyRing4: "#962FBF",
  custom_storyRing5: "#4F5BD5", custom_storyGloss: "rgba(255,255,255,0.28)", custom_storyRay: "rgba(255,255,255,0.85)",
  custom_storyClear: "rgba(255,255,255,0)",
};

export type ThemeColors = typeof dark;

// 2026 "quiet light" academic palette: white canvas, near-black ink, hairline borders,
// red only as a small brand accent, black primary actions.
const light: ThemeColors = {
  ...dark,
  surface: "#FFFFFF", onSurface: "#0F0F12",
  surfaceSecondary: "#FFFFFF", onSurfaceSecondary: "#0F0F12",
  surfaceAlt: "#F6F6F8",
  surfaceTertiary: "#FFF1F2", onSurfaceTertiary: "#C1121F",
  surfaceInverse: "#0F0F12", onSurfaceInverse: "#FFFFFF",
  muted: "#6B6B75", mutedSecondary: "#8C8C96",
  brandText: "#C1121F", brandLine: "#F5C9CE", focusRing: "#D91222",
  brand: "#D91222", onBrand: "#FFFFFF", brandPrimary: "#D91222", onBrandPrimary: "#FFFFFF",
  brandSecondary: "#A50E1B", onBrandSecondary: "#FFFFFF",
  brandTertiary: "#FFF1F2", onBrandTertiary: "#C1121F",
  success: "#15803D", onSuccess: "#FFFFFF", warning: "#B45309", onWarning: "#FFFFFF",
  error: "#DC2626", onError: "#FFFFFF", info: "#3C3C44", onInfo: "#FFFFFF",
  border: "#E8E8EC", borderStrong: "#D4D4DA", divider: "#EFEFF2",

  custom_examJee: "#D91222", custom_examJeeDeep: "#FFF1F2", custom_examBitsat: "#D97706", custom_examBitsatDeep: "#FFF6E8",
  custom_examComedk: "#3C3C44", custom_examComedkGold: "#A27B2C",
  custom_series: "#0E0E10", custom_seriesBright: "#FF5A66", custom_burgundy: "#8A1C2B",
  custom_subjectPhysics: "#D9363E", custom_subjectChemistry: "#C27C0E", custom_subjectMaths: "#0D9488", custom_subjectBiology: "#15803D",
  custom_darkCard: "#F6F6F8", custom_amber: "#B45309", custom_cyan: "#C1121F",
  custom_reading: "#FFFFFF", custom_onReading: "#1A1A1F",
  custom_successSoft: "#EAF7EE", custom_errorSoft: "#FEF2F2", custom_warningSoft: "#FFF7E6", custom_infoSoft: "#F4F4F7",
  custom_gameBg: "#FFFFFF", custom_gameCard: "#FFFFFF", custom_gameCardHi: "#F6F6F8", custom_gameLine: "#ECECF0",
  custom_neonAmber: "#B45309", custom_neonCyan: "#0F766E", custom_neonGreen: "#15803D", custom_neonViolet: "#0D9488", custom_neonMagenta: "#C1121F",
  custom_rarityRare: "#6B7280", custom_rarityEpic: "#0D9488", custom_rarityLegendary: "#B7791F", custom_rarityCommon: "#8E8E97",
  custom_neonRed: "#DC2626", custom_gameMuted: "#6B6B75",
  custom_overlay: "rgba(15,15,18,0.55)",

  custom_card: "#FFFFFF", custom_cardRaised: "#F6F6F8", custom_cardLine: "#ECECF0", custom_cardLineStrong: "#DEDEE4",
  custom_bar: "#F6F6F8", custom_barLine: "#ECECF0",
  custom_quizGlassFrom: "rgba(255,255,255,0.50)", custom_quizGlassTo: "rgba(255,255,255,0.16)", custom_quizGloss: "rgba(255,255,255,0.70)", custom_quizRim: "#FFFFFF",
  custom_quizShadow: "rgba(120,20,50,0.16)", custom_quizHalo: "rgba(255,255,255,0.78)", custom_quizHaloLine: "rgba(16,24,40,0.06)",
  // The Quiz card's glass (9 Dec 2026): a soft rose-to-royal backdrop with three colour orbs (ruby, royal, teal) seen through
  // a frosted white pane, so the glass reads as glass on the white screen.
  custom_quizBase: "#F3E6EE", custom_quizBackFrom: "#FFCCD8", custom_quizBackTo: "#C9D6FF", custom_quizOrbRuby: "rgba(225,29,72,0.42)", custom_quizOrbRoyal: "rgba(47,86,224,0.40)", custom_quizOrbTeal: "rgba(20,184,166,0.34)",
  custom_eyebrow: "#74747E", custom_dim: "#A6A6AE", custom_softText: "#3C3C44", custom_pastelInk: "#111114",
  custom_selectedOption: "#FFF4F5",
  custom_pick: "#16A34A", custom_pickLine: "#4ADE80", custom_pickWash: "#F2FBF5", custom_pickInk: "#15803D",
  custom_qAnswered: "#16A34A", custom_qNotAnswered: "#DC2626", custom_qMarked: "#0D9488", custom_qMarkedInk: "#0F766E",
  custom_qMarkedSoft: "#E6F6F4", custom_qFresh: "#F1F1F4", custom_qFreshLine: "#D9D9DF", custom_qInk: "#FFFFFF",
  custom_gold: "#B7791F", custom_goldDeep: "#7A4E00", custom_flame: "#EA580C", custom_flameSoft: "#FFF0E6",
  custom_goldSoft: "#FFF6DB", custom_missSoft: "#FBEFF1",
  custom_timerAmber: "#B45309", custom_savedBlue: "#2563EB", custom_mint: "#15803D", custom_mintSoft: "#EAF7EE",
  custom_jeeGlow: "#D91222",
  custom_shade: "rgba(15,15,18,0.45)",
};

export const defaultScheme = "light" satisfies ColorScheme;
Appearance.setColorScheme?.(defaultScheme); // academic screens are always the light palette

export const colors = light;

// Rank tab: the Rank Card's dark brushed-metal world carried across the whole tab and the sheets it opens.
export const rankColors: ThemeColors = {
  ...light,
  surface: "#0A0A0E", onSurface: "#E6E8EE", onSurfaceInverse: "#0A0A0E", custom_softText: "#C3C6D0",
  muted: "#8F92A3", custom_dim: "#868A9C", custom_eyebrow: "#9095AB",
  custom_card: "#121218", custom_cardRaised: "#1A1A23", custom_cardLine: "#23232E", custom_cardLineStrong: "#30303E", custom_barLine: "#1D1D27",
  brandText: "#F4A3AE", brandPrimary: "#B3172F", onBrandPrimary: "#FFFFFF",
  success: "#6EE7B7", custom_successSoft: "#0E3A2D", error: "#FCA5A5", custom_errorSoft: "#3A1418",
  warning: "#FCD34D", custom_warningSoft: "#33270C", info: "#93C5FD", custom_infoSoft: "#151B2E",
  custom_flame: "#FCD34D", custom_flameSoft: "#33270C", custom_savedBlue: "#93C5FD", custom_webSavedSoft: "#14213F",
  custom_gold: "#E9C46A", custom_goldSoft: "#2E2712", custom_royalMaroon: "#F9A8C0", custom_webMaroonSoft: "#36141F",
  custom_qMarked: "#5EEAD4", custom_qMarkedSoft: "#0F2E2B", custom_webLearningCompleted: "#C4B5FD", custom_webCompletedSoft: "#231B3D",
  custom_qFreshLine: "#3A3A48", custom_shade: "rgba(0,0,0,0.72)",
};

// Rapid Fire is its own world: the Blood Red Arena. Academic tokens above never recolour it.
// Shining blood red is the stage, teal is only for things you press, gold is only for wins, rewards and special frames.
export const arena = {
  bgTop: "#B0101E", bg: "#7C0913", bgDeep: "#45050C", mark: "#C2283A", vignette: "#140103", glow: "#FF3B4E",
  // Cards and player rows are near-black cherry glass with a ruby rim, so they stand clear of the blood-red stage.
  panel: "#16070A", panelHi: "#2B0C12", panelEdge: "#0A0304", rim: "#8E2231", rimHi: "#FF6B7A", bar: "#0D0406",
  teal: "#14B8A6", tealHi: "#3EE6D0", tealDeep: "#0B6F65", tealOutline: "#064E47",
  gold: "#FFD75E", goldDeep: "#C98A12", goldSoft: "rgba(255,215,94,0.16)",
  aqua: "#9EF3E6", text: "#FFFFFF", muted: "#EBBFC6", faint: "#C9929C",
  badge: "#FFE14D", badgeInk: "#3A0610", online: "#3DDC84", danger: "#FFB4B4", black: "#000000",
  clear: "rgba(255,255,255,0)", sheen: "rgba(255,255,255,0.5)", gloss: "rgba(255,255,255,0.26)", shade: "rgba(0,0,0,0.45)", scrim: "rgba(20,2,6,0.86)",
  // The shine: a band of light that crosses the stage, and the glassy top of every card.
  shine: "rgba(255,255,255,0.12)", panelGloss: "rgba(255,255,255,0.08)", glint: "rgba(255,255,255,0.78)",
};
// Witcircle (plan/plan.md v4): the first-open exam and class question is neutral dark; JEE's card is the arena's own
// crimson, NEET's the NEET Blue (navy, sapphire, icy glow, silver-blue rim) that part 3 spreads over NEET's screens.
export const wc = {
  night: "#0E0F14", nightHi: "#191B23", nightEdge: "#2C2F3B", text: "#FFFFFF", muted: "#B9BDC9", faint: "#7E8394",
  jeeTop: arena.bgTop, jee: arena.bg, jeeDeep: arena.bgDeep, jeeGlow: arena.rimHi, jeeRim: arena.mark, jeeSoft: "rgba(176,16,30,0.30)",
  neetTop: "#2F6BFF", neet: "#163FA6", neetDeep: "#0B1A3A", neetGlow: "#7FDBFF", neetRim: "#8FA6D6", neetSoft: "rgba(47,107,255,0.26)",
  gloss: "rgba(255,255,255,0.14)", soon: "rgba(0,0,0,0.38)", clear: "rgba(14,15,20,0)",
  // NEET's Biology is Botany and Zoology: two greens (light screens; glows for the dark Quiz world).
  botany: "#15803D", zoology: "#4D7C0F", botanyGlow: "#4ADE80", zoologyGlow: "#A3E635",
};
// Witcircle NEET Rank (plan/witcircle/part11/neet_rank_design.md): the JEE Rank tab's world in NEET Blue pearl glass on
// night navy. Six tool stones of one blue family (sapphire, aqua, ice pearl, cobalt, periwinkle, violet), their form
// colours, the pearl Rank Card and the water droplets that sit on the glass. JEE never reads these.
export const neetRank = {
  page: "#040B1A", pageGlow: "rgba(47,107,255,0.20)", pageGlowSoft: "rgba(127,219,255,0.08)", pageClear: "rgba(4,11,26,0)",
  title: "#F4F8FF", sub: "#8FA6D6", halo: "rgba(127,219,255,0.45)",
  rank: "#2A5BE0", rankDeep: "#0B1F5C", rankChip: "#16399E", rankLine: "#9CC2FF", rankSoft: "#D6E4FF",
  cutoff: "#0C8DB5", cutoffDeep: "#04435A", cutoffChip: "#08708F", cutoffLine: "#8BE3FA", cutoffSoft: "#D3F4FD",
  target: "#F4F8FF", targetDeep: "#B4D0FF", targetChip: "#FFFFFF", targetLine: "#5C8FE6", targetSoft: "#24427F", targetInk: "#0B1A3A",
  college: "#3B7BFF", collegeDeep: "#1440B8", collegeChip: "#2457D6", collegeLine: "#BFE9FF", collegeSoft: "#E1EEFF",
  compare: "#5259D9", compareDeep: "#22286F", compareChip: "#3A40B0", compareLine: "#C3C6FF", compareSoft: "#E4E5FF",
  dream: "#7547D6", dreamDeep: "#2D1673", dreamChip: "#5530B0", dreamLine: "#D3BFFF", dreamSoft: "#EDE4FF",
  tileInk: "#FFFFFF", tileGloss: "rgba(255,255,255,0.22)", tileGlint: "rgba(255,255,255,0.55)",
  lightGloss: "rgba(255,255,255,0.65)", lightGlint: "rgba(255,255,255,0.95)", lustre: "rgba(243,232,255,0.20)", lustreClear: "rgba(243,232,255,0)",
  fRank: "#2456D8", fRankText: "#8FB6FF", fRankSoft: "rgba(36,86,216,0.22)", fRankLine: "rgba(143,182,255,0.65)",
  fCutoff: "#1FB5DE", fCutoffText: "#6FDCF7", fCutoffSoft: "rgba(31,181,222,0.14)", fCutoffLine: "rgba(111,220,247,0.62)",
  fTarget: "#BFD9FF", fTargetSoft: "rgba(191,217,255,0.13)", fTargetLine: "rgba(191,217,255,0.62)", fOn: "#0B1A3A",
  fCollege: "#2F6BFF", fCollegeText: "#7FDBFF", fCollegeSoft: "rgba(47,107,255,0.18)", fCollegeLine: "rgba(127,219,255,0.7)",
  fCompare: "#6E75F2", fCompareText: "#AEB3FF", fCompareSoft: "rgba(110,117,242,0.16)", fCompareLine: "rgba(174,179,255,0.62)",
  fDream: "#7C4DFF", fDreamText: "#C2A8FF", fDreamSoft: "rgba(124,77,255,0.18)", fDreamLine: "rgba(194,168,255,0.65)",
  fGloss: "rgba(255,255,255,0.45)", fGlint: "rgba(255,255,255,0.8)", fDeepGloss: "rgba(255,255,255,0.18)", fDeepGlint: "rgba(255,255,255,0.45)",
  barFrom: "#2F6BFF", barTo: "#0E2F86", barGlow: "#4D8BFF", barHint: "#D6F3FF", barChip: "rgba(255,255,255,0.2)",
  pearl0: "#FFFFFF", pearl1: "#EEF4FF", pearl2: "#F6ECFF", pearl3: "#D4E3FF", pearlSheen: "rgba(255,255,255,0.8)", pearlWater: "#1D4FD1",
  pearlInk: "#0B1A3A", pearlMuted: "#55698F", pearlAccent: "#1D4FD1", pearlRule: "#6F9BFF", pearlLine: "rgba(29,79,209,0.16)",
  pearlSpark: "#2F6BFF", pearlHalo: "rgba(255,255,255,0.9)", pearlGlow: "rgba(127,219,255,0.5)",
  pearlClear: "rgba(255,255,255,0)", drop: "#FFFFFF", dropMid: "#D6E8FF", dropShade: "#0B1F5C", pearlBead: "#F6ECFF", pearlBeadDeep: "#B9C9F0",
};
// The colours that run round each NEET tile and form (the first comes back at the end), and round the pearl card.
export const neetRankEdges = {
  rank: ["#4D84FF", "#BFE9FF", "#F3E8FF", "#2F6BFF", "#4D84FF"],
  cutoff: ["#2FC4EA", "#B9F1FF", "#4D84FF", "#2FC4EA"],
  target: ["#FFFFFF", "#7FDBFF", "#F3E8FF", "#9CB7F0", "#FFFFFF"],
  college: ["#7FDBFF", "#FFFFFF", "#2F6BFF", "#B9CCFF", "#7FDBFF"],
  compare: ["#8C92FF", "#D9DBFF", "#4D84FF", "#8C92FF"],
  dream: ["#A77BFF", "#F3E8FF", "#6F9BFF", "#A77BFF"],
  pearl: ["#FFFFFF", "#9CC2FF", "#F3E6FF", "#7FDBFF", "#FFFFFF"],
} as const;
// The five streak diamonds, and the lights used by entry effects.
export const gemColors = { red: "#FF4D5E", blue: "#4D7CFF", emerald: "#2FD27A", gold: "#FFD75E", kohinoor: "#F4F8FF" };
export const fx = { fire: "#FF7A2F", ember: "#FFC24D", bolt: "#7DF9FF", white: "#FFFFFF", smoke: "#C9CED6", gold: "#FFD75E", crimson: "#FF4D5E", sky: "#4D7CFF", ice: "#9EF3E6", night: "#0B1026" };
// Stories 2.0's "jewel-box" (src/stories/config.ts): each story's deep two-colour world behind its slides (never black)
// and what its tile is made of where no other colour here fits. A story is always its own world, in light or dark.
export const storyFx = {
  pyqWorld: "#4A0A1C", pyqNight: "#22040D", pyqDeep: "#6E0A24", pyqChip: "#A50E2A",
  btNight: "#041A33", btSoft: "#D8F7FF", btChip: "#0B5C8F",
  blNight: "#250309", blChip: "#7A0818", blLine: "#FF8A99",
  wfNight: "#260A02", wfChip: "#8A2606",
  chWorld: "#4A2E06", chNight: "#241603",
  ckSaffron: "#FF9933", ckDeep: "#B23A05", ckPage: "#7A2A04", ckNight: "#3D1402", ckChip: "#D9560B", ckLine: "#FFC680", ckSoft: "#FFE3C2",
  wbEmerald: "#10B981", wbDeep: "#04704F", wbPage: "#064E3B", wbNight: "#022C22", wbChip: "#0A8F66", wbLine: "#8CF5CF", wbSoft: "#D1FAE5",
  advViolet: "#7C3AED", advGold: "#F5B700", advPage: "#3B1675", advNight: "#1E0A3C", advChip: "#5B21B6", advLine: "#FFD966", advSoft: "#EDE3FF",
  gloss: "rgba(255,255,255,0.22)", glint: "rgba(255,255,255,0.5)",
  glass: "rgba(255,255,255,0.12)", glassLine: "rgba(255,255,255,0.22)",
};

// The glittering border that runs round every Rapid Fire card: pink → gold → teal → sky → violet, and back to pink.
export const glitterColors = ["#FF5EDB", "#FFD75E", "#3EE6D0", "#7DB4FF", "#B57BFF", "#FF5EDB"] as const;
// The five colours that run round the Analysis pills and report card (pink, gold, aqua, blue, violet; deeper than the
// arena's so they read on a white page too). The first comes back at the end so the ring has no seam.
export const shineColors = ["#FF3D9A", "#FFB020", "#10C7A8", "#3B82F6", "#9B5CFF", "#FF3D9A"] as const;
// The three colours that run round each My Tests tab, taken from that tab's own family (the first comes back at the end):
// pink = rose, orchid, coral; yellow = tangerine, vermilion, gold; sky blue = azure, indigo, periwinkle;
// orange (the AITS Leaderboard's "Aas-paas" tab) = flame, magenta, amber.
export const tabEdges = {
  pink: ["#FF2D7A", "#B45CFF", "#FF8A6B", "#FF2D7A"],
  sun: ["#FF7A00", "#FF4F3A", "#FFB300", "#FF7A00"],
  sky: ["#0A84FF", "#4F46E5", "#8E7BFF", "#0A84FF"],
  orange: ["#FF5A1F", "#E11D74", "#FFC233", "#FF5A1F"],
  // Student Choice's subjects: red = ruby, flame, rose; amber = orange, vermilion, sun yellow; teal = teal, azure, lime.
  red: ["#FF2D4A", "#FF8A3D", "#FF7AA2", "#FF2D4A"],
  amber: ["#FF9500", "#FF5A1F", "#FFD60A", "#FF9500"],
  teal: ["#10B5A0", "#1E90FF", "#B5F23D", "#10B5A0"],
} as const;
// The three colours that run round Home's onyx-and-ruby All India card: ruby, gold, rose.
export const seriesEdge = ["#FF2D4A", "#FFC857", "#FF7A93", "#FF2D4A"] as const;
// The three colours that run round the streak flame and frame the Streak share picture: amber, flame, cream.
export const fireEdge = ["#FFC233", "#FF5A1F", "#FFF1D6", "#FFC233"] as const;
// Five colours that run round Misfire's sky-blue "Naya mock banao": aqua, teal, white, light peach, gold.
export const mockEdge = ["#5CE1E6", "#0FA3A3", "#FFFFFF", "#FFD3B6", "#FFC857"] as const;
// Four colours that run round JEE Main's baby-pink "High chance questions": rose, blood red, white, light gold.
export const hcEdge = ["#FF7A93", "#C1121F", "#FFFFFF", "#F6D58E", "#FF7A93"] as const;
// The gold that runs slowly round the Analysis report card's ruby folder: pale gold, gold, antique gold, light gold.
export const rubyGoldEdge = ["#FFF2B8", "#E9C46A", "#8A5806", "#FFE6A3", "#FFF2B8"] as const;
// All India Rapid: one fire world (blazing smoke behind a dark ridge, black silhouettes on it) for all five card scenes.
export const allIndia = {
  hot: "#FFE9C2", flame: "#FF6A1A", ember: "#FFB347", ink: "#080204", dust: "rgba(255,138,61,0.35)", star: "#FFF4E0",
};
// The stadium banner the Cheer Squad carries, per squad level: satin cloth (top → bottom), metallic foil for the letters,
// the trim on the border, poles and fringe (light → deep), the corner stripes, the letter outline, the name plate and the glitter.
const goldFoil = ["#FFF8D6", "#FFD75E", "#B8760C", "#FFE38A", "#FFF8D6"] as const, goldTrim = ["#FFF2B8", "#E2A82A", "#8A5806"] as const;
export const cheer = {
  1: { cloth: ["#E3203A", "#9A0B1D", "#4A030B"], foil: goldFoil, trim: goldTrim, stripe: "#FFD75E", ink: "#3A0610", plate: "#1A0307", glitter: ["#FFFFFF", "#FFE89A"] },
  2: { cloth: ["#3A2C14", "#140D04", "#000000"], foil: goldFoil, trim: goldTrim, stripe: "#FFD75E", ink: "#1A1204", plate: "#000000", glitter: ["#FFFFFF", "#FFD75E"] },
  3: { cloth: ["#3557E6", "#152686", "#060B36"], foil: ["#FFFFFF", "#E3EBF7", "#8794AC", "#F4F7FF", "#FFFFFF"], trim: ["#FFFFFF", "#B4BED0", "#5A6579"], stripe: "#DCE6F5", ink: "#050A2A", plate: "#040822", glitter: ["#FFFFFF", "#9EC3FF"] },
  4: { cloth: ["#5A1E3A", "#2A0A1E", "#0E0209"], foil: ["#FFF1EA", "#F4B9A4", "#B76E5D", "#FFD9CC", "#FFF1EA"], trim: ["#FFE7DC", "#D99682", "#87483B"], stripe: "#F4B9A4", ink: "#22051A", plate: "#160410", glitter: ["#FFFFFF", "#FFD1E8", "#9EF3E6"] },
} as const;

export const rapidColors = {
  ...dark,
  surface: "#100508", surfaceSecondary: "#1F0A0E", surfaceAlt: "#160709",
  surfaceTertiary: arena.panelHi, onSurfaceTertiary: arena.aqua,
  surfaceInverse: "#2A0509", onSurface: arena.text, onSurfaceInverse: arena.text, onSurfaceSecondary: arena.muted,
  brand: arena.teal, brandPrimary: arena.teal, brandText: arena.aqua, brandLine: arena.tealDeep, brandSecondary: "#0E8F81",
  brandTertiary: "#0E3A36", onBrandTertiary: arena.aqua,
  border: arena.rim, borderStrong: "#B8404F", divider: "#3A1219",
  muted: arena.muted, mutedSecondary: "#D9A5AE", info: arena.aqua, onInfo: arena.bgDeep,
  success: "#4ADE80", error: "#FF8A8A", warning: "#FFC857", custom_successSoft: "#0F3D2A", custom_errorSoft: "#5C1010",
  custom_gameBg: arena.bg, custom_gameCard: arena.panel, custom_gameCardHi: arena.panelHi,
  custom_gameLine: arena.rim, custom_gameMuted: arena.muted,
  custom_neonCyan: arena.aqua, custom_neonViolet: arena.tealHi, custom_neonMagenta: arena.teal,
  custom_neonAmber: arena.gold, custom_amber: arena.teal, custom_cyan: arena.aqua, custom_neonGreen: "#4ADE80", custom_neonRed: "#FF8A8A",
  custom_examBitsat: fx.fire, custom_examBitsatDeep: "#2A0509", custom_examJee: fx.crimson,
  custom_examJeeDeep: "#2A0509", custom_examComedkGold: arena.gold,
  custom_reading: "#23070D", custom_onReading: "#FFFFFF", custom_infoSoft: "#0E3A36",
  custom_subjectPhysics: "#7DE8DA", custom_subjectChemistry: arena.gold, custom_subjectMaths: "#FFB37A",
  custom_subjectEnglish: "#C9B6FF", custom_subjectReasoning: "#8FC8FF",
  custom_rarityRare: "#7DB4FF", custom_rarityEpic: arena.tealHi, custom_rarityLegendary: arena.gold,
  custom_overlay: arena.scrim,
};
export const rapidSubjectColor = (s?: string) => s === "Physics" ? rapidColors.custom_subjectPhysics
  : s === "Chemistry" ? rapidColors.custom_subjectChemistry : s === "English" ? rapidColors.custom_subjectEnglish
  : s === "Logical Reasoning" ? rapidColors.custom_subjectReasoning : s === "Biology" ? rapidColors.custom_subjectBiology
  : s === "Botany" ? wc.botanyGlow : s === "Zoology" ? wc.zoologyGlow : rapidColors.custom_subjectMaths;

export const fonts = {
  regular: "Figtree-400",
  medium: "Figtree-500",
  semibold: "Figtree-600",
  bold: "Figtree-700",
  heavy: "Figtree-800",
  mono: "RobotoMono-700",
  monoRegular: "RobotoMono-400",
};

export const space = { xs: 4, sm: 8, md: 12, lg: 16, xl: 24, xxl: 32, xxxl: 48 };
// Rounded search pills draw their own frame; drop the browser's rectangular focus outline.
export const noOutline = (Platform.OS === "web" ? { outlineStyle: "none" } : {}) as TextStyle;
export const radius = { sm: 6, md: 12, lg: 20, pill: 999 };

// Website learning-workspace.css segment tokens, scoped to academic screens.
// Labels accompany these colours; Rapid Fire keeps its existing semantic palette.
export const learningTones = {
  maroon: { line: colors.brandPrimary, soft: colors.brandTertiary, ink: colors.error },
  completed: { line: componentStyle("library.completed").borderTopColor, soft: colors.custom_successSoft, ink: colors.success },
  saved: { line: componentStyle("library.saved").borderTopColor, soft: colors.brandTertiary, ink: colors.brandText },
  active: { line: componentStyle("library.active").borderTopColor, soft: colors.custom_warningSoft, ink: colors.warning },
  error: { line: colors.error, soft: colors.custom_errorSoft, ink: colors.error },
};
export type LearningTone = keyof typeof learningTones;

// All India status pastels, shared by every series surface (Home card, hub, chips, map, graph).
export type SeriesTone = "today" | "done" | "upcoming" | "missed";
// `from` / `to` = the face; `title` = its big words; `ink` = small caps; `body` = sentences; `cta` = words on its black
// button; `tint` = the family's light colour for words on a dark card; `gloss` / `glint` = its shine.
// A finished day ("done") is royal blue with white words; the other three are soft colours with dark words.
const softShine = { title: light.custom_pastelInk, gloss: light.custom_seriesPastelGloss, glint: light.custom_seriesPastelGlint };
export const pastel: Record<SeriesTone, { from: string; to: string; title: string; ink: string; body: string; cta: string; tint: string; gloss: string; glint: string; label: string }> = {
  today: { from: light.custom_todayFrom, to: light.custom_todayTo, ink: light.custom_todayInk, body: light.custom_todayBody, cta: light.custom_todayCta, tint: light.custom_todayFrom, ...softShine, label: "Today" },
  done: { from: light.custom_seriesRoyal, to: light.custom_royalMid, title: light.custom_seriesRoyalInk, ink: light.custom_seriesRoyalInk, body: light.custom_seriesRoyalInk, cta: light.custom_royalInk,
    tint: light.custom_royalInk, gloss: light.custom_seriesRoyalGloss, glint: light.custom_seriesRoyalGlint, label: "Done" },
  upcoming: { from: light.custom_upFrom, to: light.custom_upSky, ink: light.custom_upInk, body: light.custom_upBody, cta: light.custom_upCta, tint: light.custom_upFrom, ...softShine, label: "Upcoming" },
  missed: { from: light.custom_missFrom, to: light.custom_missTo, ink: light.custom_missInk, body: light.custom_missBody, cta: light.custom_missCta, tint: light.custom_missFrom, ...softShine, label: "Missed" },
};
// The three colours that run round each Rank tool tile, chosen to sit well on the tile's own colour and on the black page
// (the first comes back at the end): maroon = rose, gold, blush; indigo = lavender, sky, pale lilac; teal = aqua, lime, mint;
// blood = gold, rose, pearl; gold = cream, tangerine, sun yellow; violet = lilac, pink, cyan.
export const toolEdges = {
  maroon: ["#FF7AA2", "#FFC857", "#FFD9E4", "#FF7AA2"],
  indigo: ["#9D8CFF", "#5CC8FF", "#E0DBFF", "#9D8CFF"],
  teal: ["#3DE0C8", "#B5F23D", "#D5FFF7", "#3DE0C8"],
  blood: ["#FFC857", "#FF8FA0", "#FFE1E5", "#FFC857"],
  champ: ["#FFF3C4", "#FF8A3D", "#FFD60A", "#FFF3C4"],
  violet: ["#C9A0FF", "#FF8AD8", "#7FE7FF", "#C9A0FF"],
} as const;
// The three colours that run round each Rank form, from the form's own colour family (the first comes back at the end):
// rank = rose, gold, blush; cutoff = aqua, sky blue, mint; target = lime, sun yellow, emerald; college = ruby, gold,
// rose; compare = sky blue, azure, lavender; dream = lilac, pink, cyan.
export const formEdges = {
  rank: ["#FF7AA2", "#FFC857", "#FFD9E4", "#FF7AA2"],
  cutoff: ["#2DE1C2", "#5CC8FF", "#D5FFF7", "#2DE1C2"],
  target: ["#B5F23D", "#FFE14D", "#22C55E", "#B5F23D"],
  college: ["#FF3B4E", "#FFC857", "#FF8FA0", "#FF3B4E"],
  compare: ["#4CC3FF", "#2F80FF", "#B9B0FF", "#4CC3FF"],
  dream: ["#B983FF", "#FF8AD8", "#7FE7FF", "#B983FF"],
} as const;
// Day chips: gold, rose and pearl run round a blood-red chip; sun yellow, emerald and lime round a parrot-green one; the
// chosen day wears a black edge with one gold light running round it.
export const chipEdges = {
  blood: ["#FFC857", "#FF5C7A", "#FFD9E0", "#FFC857"],
  parrot: ["#FFE14D", "#0B8A43", "#DFFF94", "#FFE14D"],
  chosen: ["#0F0F12", "#0F0F12", "#FFC857", "#0F0F12", "#0F0F12"],
} as const;
// The lights that run through a dotted rim (the first comes back at the end): Home's Misfire card = sun yellow, white and
// aqua (the opposite of its red); the Rank tab's details bar = rose, sun yellow, white and orchid.
export const dotEdges = {
  misfire: ["#FFD60A", "#FFFFFF", "#2DE1C2", "#FFD60A"],
  details: ["#FF2D7A", "#FFD60A", "#FFFFFF", "#B45CFF", "#FF2D7A"],
} as const;
// Round a Matched card: rose, violet (the opposite of its yellow) and white.
export const matchedEdge = ["#FF2E7E", "#6D4BFF", "#FFFFFF", "#FF2E7E"] as const;
// The three colours that run round a big series day card, from its status colour's own family (the first comes back at
// the end): today = coral, rose, gold; done (royal blue) = gold, sky blue, lavender; upcoming = teal, azure, lavender; missed = bronze, dusty rose, sand.
export const pastelEdges: Record<SeriesTone, readonly [string, string, string, string]> = {
  today: ["#FF6B4A", "#FF2D7A", "#FFB300", "#FF6B4A"],
  done: ["#FFC857", "#4CC3FF", "#E0DBFF", "#FFC857"],
  upcoming: ["#10B5A0", "#1E90FF", "#8E7BFF", "#10B5A0"],
  missed: ["#C08552", "#D4728C", "#E0B15C", "#C08552"],
};
export const subjectColor = (s?: string) =>
  s === "Botany" ? wc.botany : s === "Zoology" ? wc.zoology : s === "Physics" ? light.custom_subjectPhysics : s === "Chemistry" ? light.custom_subjectChemistry : s === "Mathematics" ? light.custom_subjectMaths : s === "Biology" ? light.custom_subjectBiology : light.custom_burgundy;

// Readable labels on both bright semantic colours and the dark primary button.
export function foregroundOn(background: string): string {
  if (!/^#[0-9a-f]{6}$/i.test(background)) return dark.onBrandPrimary;
  const channels = [1, 3, 5].map((i) => parseInt(background.slice(i, i + 2), 16) / 255)
    .map((c) => c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4);
  const luminance = channels[0] * 0.2126 + channels[1] * 0.7152 + channels[2] * 0.0722;
  return luminance > 0.179 ? dark.surface : dark.onBrandPrimary;
}

// Shared primitives read the palette from context: academic screens get `colors`,
// Rapid Fire screens wrap themselves in the rapid palette (see src/rapid/ui.tsx).
export const PaletteContext = createContext<ThemeColors>(light);
export function useTheme(): { scheme: ColorScheme; colors: ThemeColors } {
  const palette = useContext(PaletteContext);
  return { scheme: palette === light ? "light" : "dark", colors: palette };
}

type NamedStyles<T> = { [P in keyof T]: ViewStyle | TextStyle | ImageStyle };
export function makeStyles<T extends NamedStyles<T> | NamedStyles<any>>(
  factory: (colors: ThemeColors) => T & NamedStyles<any>,
): () => T {
  return function useStyles(): T {
    const { colors } = useTheme();
    return useMemo(() => StyleSheet.create(factory(colors)), [colors]);
  };
}

// Witcircle part 3: NEET Blue. When this run of the app is painted NEET (src/witcircle/paint.ts), each palette's brand
// reds are laid over with their sapphire (src/witcircle/neetPalette.ts, made from the palettes above by
// plan/witcircle/part3/tools/neet_palette.js) before any screen makes its styles. JEE is every palette exactly as above.
const PAINTABLE: Record<string, object> = { colors, rankColors, arena, tabEdges, seriesEdge, hcEdge, rapidColors, learningTones, pastel, toolEdges, formEdges, chipEdges, dotEdges, pastelEdges };
if (PAINT === "NEET") {
  for (const [name, changes] of Object.entries(NEET_PAINT)) {
    const target = PAINTABLE[name] as Record<string, any> | undefined;
    for (const [path, value] of Object.entries(changes)) {
      const keys = path.split(".");
      let at: Record<string, any> | undefined = target;
      for (const k of keys.slice(0, -1)) at = at?.[k];
      const last = keys[keys.length - 1];
      if (at && typeof at[last] === "string") at[last] = value;
    }
  }
  // NEET's Rank tab is night navy, not black: its panels, fields, chips and sheets take a blue-black glass.
  Object.assign(rankColors, {
    surface: "#060E22", onSurfaceInverse: "#060E22", custom_card: "#0A1530", custom_cardRaised: "#102049", custom_cardLine: "#1A2B57",
    custom_cardLineStrong: "#26407A", custom_barLine: "#142450", custom_rankBg: "#040B1A", custom_rankPanelSheen: "rgba(127,219,255,0.05)",
    muted: "#93A3C6", custom_dim: "#8293B8", custom_eyebrow: "#8FA6D6", custom_softText: "#C6D1EA",
  });
}

// The website's emblem draws its shield in three reds of its own (src/assets/brandLogo.ts); a NEET-painted run inks them
// in sapphire (src/components/BrandMark.tsx). JEE keeps the emblem exactly as the website has it.
export const logoInk: Record<string, string> = PAINT === "NEET"
  ? { "#EF3445": "#3D6FF2", "#E11C35": "#1F58E0", "#B81226": "#123FB0" } : {};
