// NEET's Rank tiles and forms: the JEE Rank tab's six tools (src/rank/ToolGrid.tsx) as NEET Blue stones (sapphire, aqua,
// ice pearl, cobalt, periwinkle, violet), each with a pearl lustre, the same diamond in its corner and water droplets on its
// glass. The tile keeps JEE's gloss, running edge and corner-to-corner glass ray; the form below wears the tile's colour.
import React from "react";
import { StyleSheet } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { neetRank as n, neetRankEdges as e } from "@/src/theme";
import type { Tile, Tool, ToolLook } from "@/src/rank/ToolGrid";
import type { Tone } from "@/src/rank/JewelFace";
import type { Accent } from "@/src/rank/accent";
import { Diamond } from "@/src/rank/Diamond";
import { Droplets } from "./Droplets";

const deep = { ink: n.tileInk, gloss: n.tileGloss, glint: n.tileGlint };
const NEET_TONES: Record<Tool, Tone> = {
  rank: { ...deep, from: n.rank, to: n.rankDeep, soft: n.rankSoft, chip: n.rankChip, line: n.rankLine, badge: n.rankDeep, edge: e.rank },
  cutoff: { ...deep, from: n.cutoff, to: n.cutoffDeep, soft: n.cutoffSoft, chip: n.cutoffChip, line: n.cutoffLine, badge: n.cutoffDeep, edge: e.cutoff },
  // Ice pearl is the light stone: near-navy words and a stronger shine, like JEE's gold tile.
  target: { from: n.target, to: n.targetDeep, ink: n.targetInk, soft: n.targetSoft, chip: n.targetChip, line: n.targetLine, badge: n.targetInk,
    edge: e.target, gloss: n.lightGloss, glint: n.lightGlint },
  college: { ...deep, from: n.college, to: n.collegeDeep, soft: n.collegeSoft, chip: n.collegeChip, line: n.collegeLine, badge: n.collegeDeep, edge: e.college },
  compare: { ...deep, from: n.compare, to: n.compareDeep, soft: n.compareSoft, chip: n.compareChip, line: n.compareLine, badge: n.compareDeep, edge: e.compare },
  dream: { ...deep, from: n.dream, to: n.dreamDeep, soft: n.dreamSoft, chip: n.dreamChip, line: n.dreamLine, badge: n.dreamDeep, edge: e.dream },
};

// A light header band carries navy words and the strong shine; a deep one white words and the soft shine (as on JEE).
const light = { on: n.fOn, gloss: n.fGloss, glint: n.fGlint };
const dark = { on: n.tileInk, gloss: n.fDeepGloss, glint: n.fDeepGlint };
export const NEET_ACCENTS: Record<Tool, Accent> = {
  rank: { ink: n.fRank, soft: n.fRankSoft, line: n.fRankLine, ...dark, edge: e.rank, text: n.fRankText, name: "Rank world", icon: "podium" },
  cutoff: { ink: n.fCutoff, soft: n.fCutoffSoft, line: n.fCutoffLine, ...light, edge: e.cutoff, text: n.fCutoffText, name: "Cut off", icon: "format-list-checks" },
  target: { ink: n.fTarget, soft: n.fTargetSoft, line: n.fTargetLine, ...light, edge: e.target, text: n.fTarget, name: "Target marks", icon: "bullseye-arrow" },
  college: { ink: n.fCollege, soft: n.fCollegeSoft, line: n.fCollegeLine, ...dark, edge: e.college, text: n.fCollegeText, name: "College world", icon: "school-outline",
    bar: { from: n.barFrom, to: n.barTo, glow: n.barGlow, hint: n.barHint, chip: n.barChip } },
  compare: { ink: n.fCompare, soft: n.fCompareSoft, line: n.fCompareLine, ...dark, edge: e.compare, text: n.fCompareText, name: "College compare", icon: "compare-horizontal" },
  dream: { ink: n.fDream, soft: n.fDreamSoft, line: n.fDreamLine, ...dark, edge: e.dream, text: n.fDreamText, name: "Dream college", icon: "star-shooting-outline" },
};

// While the owner's tools switch is off the five college tools wear SOON (./CollegeSoon.tsx); once open, NEW.
const rows = (badge: string): Tile[][] => [
  [{ key: "rank", icon: "podium", title: "RANK WORLD", value: "marks se rank" },
   { key: "cutoff", icon: "format-list-checks", title: "CUT OFF", value: "college / course", badge }],
  [{ key: "target", icon: "bullseye-arrow", title: "TARGET MARKS", value: "college ke liye", badge },
   { key: "college", icon: "school-outline", title: "COLLEGE WORLD", value: "MBBS · BDS", badge }],
  [{ key: "compare", icon: "compare-horizontal", title: "COLLEGE COMPARE", value: "side by side", badge },
   { key: "dream", icon: "star-shooting-outline", title: "DREAM COLLEGE", value: "kitne marks door", badge }],
];

/** A tile's face: its stone corner to corner, a lavender pearl lustre from the top right, the diamond and the droplets. */
function NeetFace({ tool, on }: { tool: Tool; on: boolean }) {
  const j = NEET_TONES[tool], pale = tool === "target";
  return <>
    <LinearGradient pointerEvents="none" colors={[j.from, j.to]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    <LinearGradient pointerEvents="none" colors={[n.lustre, n.lustreClear]} start={{ x: 1, y: 0 }} end={{ x: 0.35, y: 0.9 }} style={StyleSheet.absoluteFill} />
    <Diamond width={46} tint={pale ? n.targetLine : n.tileInk} sparkle={on} opacity={on ? 0.8 : pale ? 0.7 : 0.45} style={st.gem} />
    <Droplets pearl={pale} style={st.drops} />
  </>;
}

const face = (t: Tool, on: boolean) => <NeetFace tool={t} on={on} />;
export const NEET_LOOK: ToolLook = { tones: NEET_TONES, accents: NEET_ACCENTS, rows: rows("SOON"), face };
export const NEET_LOOK_OPEN: ToolLook = { ...NEET_LOOK, rows: rows("NEW") };

const st = StyleSheet.create({
  gem: { position: "absolute", right: -8, bottom: -9 },
  drops: { position: "absolute", right: 7, top: 5 },
});
