// NEET's Rank Card: JEE's Rank Card (src/rank/MetalCard.tsx) as a pearl. White fading to ice blue with a lavender lustre,
// a hairline diamond watermark in sapphire half off its right side, water droplets and a pearl on its glass, a pearl edge
// running round it and a glass ray crossing it corner to corner. Navy serif numbers with sapphire glints that twinkle.
import React from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { neetRank as n, neetRankEdges, space } from "@/src/theme";
import type { CardRef } from "@/src/shareCard";
import { SERIF } from "@/src/rank/tones";
import { DiamondLine } from "@/src/rank/Diamond";
import { SerifBig } from "@/src/rank/MetalCard";
import { useWcSwitches } from "../exam";
import { Bead } from "./Droplets";

export function PearlCard({ badge, children, foot, testID, cardRef }: { badge: string; children: React.ReactNode; foot?: React.ReactNode; testID?: string; cardRef?: CardRef }) {
  const narrow = useWindowDimensions().width < 360; // small phones: the score above the № serial instead of beside it
  const brand = useWcSwitches().brand ? "WITCIRCLE" : "JEELIVE.AI";
  // The photo that is shared is taken of this outer view, so it carries the pearl edge too.
  return <View ref={cardRef} collapsable={false} testID={testID} style={st.glow}>
    <Shine radius={22} ring={1.5} edge={neetRankEdges.pearl} glint={n.pearlSheen} band={64} part={32} corner face={st.card} backdrop={<PearlFace />}>
      <View style={st.top}>
        <View style={st.brand}>
          <Bead size={14} pearl />
          <T w="bold" size={11} color={n.pearlAccent} style={st.track}>{brand}</T>
        </View>
        <T testID={testID ? `${testID}-badge` : undefined} w="bold" size={10.5} color={n.pearlAccent} style={[st.track, { flexShrink: 1 }]} numberOfLines={1}>{badge}</T>
      </View>
      {children}
      {foot ? <View style={[st.foot, narrow && st.footStack]}>{foot}</View> : null}
    </Shine>
  </View>;
}

function PearlFace() {
  return <>
    <LinearGradient pointerEvents="none" colors={[n.pearl0, n.pearl1, n.pearl2, n.pearl3]} locations={[0, 0.4, 0.7, 1]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    <DiamondLine size={300} color={n.pearlWater} opacity={0.12} style={st.watermark} />
    <LinearGradient pointerEvents="none" colors={[n.pearlClear, n.pearlSheen, n.pearlClear]} locations={[0.3, 0.48, 0.66]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    <Bead size={18} style={[st.at, { right: 24, top: 62 }]} />
    <Bead size={10} style={[st.at, { right: 52, top: 90 }]} />
    <Bead size={6} style={[st.at, { right: 16, top: 100 }]} />
    <Bead size={9} pearl style={[st.at, { right: 70, top: 56 }]} />
  </>;
}

export const PEyebrow = ({ children }: { children: React.ReactNode }) =>
  <T w="bold" size={10.5} color={n.pearlMuted} style={st.track}>{children}</T>;

export const PBig = ({ children, testID }: { children: string; testID?: string }) =>
  <SerifBig testID={testID} ink={n.pearlInk} spark={n.pearlSpark} halo={n.pearlHalo}>{children}</SerifBig>;

/** A sapphire hairline, then the label in sapphire tracked caps (tighter on small phones so numbers stay together). */
export const PRule = ({ label, testID }: { label: string; testID?: string }) => {
  const narrow = useWindowDimensions().width < 360;
  return <View style={st.ruleRow}>
    <LinearGradient colors={[n.pearlAccent, n.pearlRule]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={st.rule} />
    <T testID={testID} w="bold" size={11.5} color={n.pearlAccent} style={[st.track, narrow && st.trackTight, { flexShrink: 1 }]} numberOfLines={2}>{label}</T>
  </View>;
};

export const PSmall = ({ label, value, testID }: { label: string; value: string; testID?: string }) => <View style={st.small}>
  <PEyebrow>{label.toUpperCase()}</PEyebrow>
  <T testID={testID} color={n.pearlInk} numberOfLines={2} style={st.mid}>{value}</T>
</View>;

export const PCaps = ({ children, testID }: { children: string; testID?: string }) =>
  <T testID={testID} w="semibold" size={12.5} color={n.pearlInk} numberOfLines={3} style={st.caps}>{children.toUpperCase().replace(/-/g, "\u2011")}</T>;

/** "№ 37,700 / 19,99,895": sapphire №, navy serif numbers, bottom right of the card. */
export const PSerial = ({ value, of, testID }: { value: string; of?: string; testID?: string }) => <View testID={testID} style={st.serial}>
  <T color={n.pearlAccent} style={[st.serif, { fontSize: 13 }]}>№ </T>
  <T color={n.pearlInk} style={[st.serif, { fontSize: 24, lineHeight: 28 }]}>{value}</T>
  {of ? <T color={n.pearlMuted} style={[st.serif, { fontSize: 13 }]}> / {of}</T> : null}
</View>;

const st = StyleSheet.create({
  glow: { borderRadius: 22, shadowColor: n.pearlGlow, shadowOpacity: 0.55, shadowRadius: 22, shadowOffset: { width: 0, height: 8 }, elevation: 10, backgroundColor: n.pearl1 },
  card: { padding: space.xl, gap: space.lg },
  watermark: { position: "absolute", right: -120, top: -24 },
  at: { position: "absolute" },
  top: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  brand: { flexDirection: "row", alignItems: "center", gap: space.sm },
  track: { letterSpacing: 3 },
  trackTight: { letterSpacing: 1.4 },
  caps: { letterSpacing: 1.6 },
  serif: { fontFamily: SERIF },
  mid: { fontFamily: SERIF, fontSize: 17, lineHeight: 22 },
  ruleRow: { flexDirection: "row", alignItems: "center", gap: space.sm },
  rule: { width: 26, height: 1.5 },
  small: { flexGrow: 1, minWidth: "40%", gap: 2 },
  foot: { flexDirection: "row", alignItems: "flex-end", gap: space.md, borderTopWidth: 1, borderTopColor: n.pearlLine, paddingTop: space.md },
  footStack: { flexDirection: "column", alignItems: "stretch", gap: space.sm },
  serial: { flexDirection: "row", alignItems: "baseline" },
});
