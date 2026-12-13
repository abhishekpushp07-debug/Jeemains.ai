// NEET's five college tools (Cut off, Target marks, College world, College compare, Dream college) open together, once
// MCC's All India rounds and every state's and UT's state-quota rounds for 2024–2026 are in, each from its official
// allotment list (the owner's choice, Dec 2026). Until then each tool's form says what it will do and what is coming.
import React from "react";
import { StyleSheet, View } from "react-native";
import { T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { rankColors as colors, space } from "@/src/theme";
import { Strip } from "@/src/rank/controls";
import { useAccent } from "@/src/rank/accent";
import type { Tool } from "@/src/rank/ToolGrid";
import { Droplets } from "./Droplets";

export type CollegeTool = Exclude<Tool, "rank">;
const WHAT: Record<CollegeTool, { title: string; line: string }> = {
  cutoff: { title: "College aur course ka cut off", line: "Koi bhi college, MBBS ya BDS, quota aur category chuno: har round ka closing rank, aur utne rank ke marks." },
  target: { title: "College ke liye target marks", line: "Jis college ka sapna hai, wahan tak pahunchne ke liye kitne marks chahiye, 2024–2026 ke closing rank se." },
  college: { title: "Aapke rank par colleges", line: "Aapke rank, category aur state par MBBS / BDS colleges, har ek par safe, likely ya borderline." },
  compare: { title: "Colleges side by side", line: "Do-teen colleges ke closing rank, quota aur round ek saath, taaki choice saaf ho." },
  dream: { title: "Dream college kitne marks door", line: "Apne dream colleges chuno: har ek kitne marks door hai, aur har mock ke baad kitna paas aaye." },
};
const COMING = ["MCC All India 15%", "AIIMS · JIPMER", "Deemed · Central · ESIC", "36 states / UTs: state quota"];

export function CollegeSoon({ tool }: { tool: CollegeTool }) {
  const a = useAccent();
  const w = WHAT[tool];
  return <Strip form title={w.title} testID={`nr-soon-${tool}`}>
    <View style={st.row}>
      <View style={[st.icon, a && { backgroundColor: a.soft, borderColor: a.line }]}>
        <Glyph name="database-search-outline" size={18} color={a?.text ?? colors.brandText} stroke={1.6} />
      </View>
      <T size={13.5} color={colors.custom_softText} style={{ flex: 1 }}>{w.line}</T>
      <Droplets style={st.drops} />
    </View>
    <View style={st.chips}>
      {COMING.map(c => <View key={c} style={[st.chip, a && { borderColor: a.line, backgroundColor: a.soft }]}>
        <T w="semibold" size={12} color={a?.text ?? colors.onSurface} numberOfLines={1}>{c}</T>
      </View>)}
    </View>
    <T testID={`nr-soon-${tool}-note`} size={12} color={colors.muted}>
      MCC aur saare 36 states / UTs ka 2024–2026 ke har round ka closing rank, unki official allotment list se, ek saath yahan khulega.
    </T>
  </Strip>;
}

const st = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
  icon: { width: 38, height: 38, borderRadius: 19, borderWidth: 1, alignItems: "center", justifyContent: "center", borderColor: colors.custom_cardLineStrong },
  drops: { position: "absolute", right: -4, top: -6 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  chip: { borderRadius: 999, borderWidth: 1, borderColor: colors.custom_cardLineStrong, paddingHorizontal: 10, paddingVertical: 5 },
});
