// Water droplets and pearls on NEET's Rank glass: a clear bead with a bright catch-light at its top left, a soft white rim
// and a faint shade along its lower edge; `pearl` is a solid pearl with a white, ice-blue and lavender lustre. SVG only,
// so they cost nothing in app size and never move.
import React, { useId } from "react";
import { StyleProp, View, ViewStyle } from "react-native";
import Svg, { Circle, Defs, Path, RadialGradient, Stop } from "react-native-svg";
import { neetRank as n } from "@/src/theme";

export function Bead({ size, pearl, style }: { size: number; pearl?: boolean; style?: StyleProp<ViewStyle> }) {
  // Gradient ids are shared by the whole page on the web, so every bead has its own.
  const id = `wcb${useId().replace(/[^a-zA-Z0-9]/g, "")}`;
  return <View pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={[{ width: size, height: size }, style]}>
    <Svg width={size} height={size} viewBox="0 0 20 20">
      <Defs>
        {pearl ? <RadialGradient id={id} cx="36%" cy="30%" r="72%">
          <Stop offset="0" stopColor={n.pearl0} />
          <Stop offset="0.45" stopColor={n.pearl1} />
          <Stop offset="0.75" stopColor={n.pearlBead} />
          <Stop offset="1" stopColor={n.pearlBeadDeep} />
        </RadialGradient> : <RadialGradient id={id} cx="36%" cy="30%" r="72%">
          <Stop offset="0" stopColor={n.drop} stopOpacity={0.75} />
          <Stop offset="0.5" stopColor={n.dropMid} stopOpacity={0.22} />
          <Stop offset="1" stopColor={n.drop} stopOpacity={0.06} />
        </RadialGradient>}
      </Defs>
      <Circle cx={10} cy={10} r={9} fill={`url(#${id})`} stroke={n.drop} strokeOpacity={pearl ? 0.9 : 0.6} strokeWidth={0.8} />
      <Path d="M4.2 13.2 A7 7 0 0 0 15.8 13.2" fill="none" stroke={n.dropShade} strokeOpacity={pearl ? 0.18 : 0.3} strokeWidth={1.3} strokeLinecap="round" />
      <Circle cx={7} cy={6.4} r={2.1} fill={n.drop} fillOpacity={0.95} />
      <Circle cx={12.6} cy={14} r={0.9} fill={n.drop} fillOpacity={0.6} />
    </Svg>
  </View>;
}

/** A small cluster for a tile's top right corner: one bead with two smaller ones beside it (pearls on a light tile). */
export function Droplets({ style, pearl }: { style?: StyleProp<ViewStyle>; pearl?: boolean }) {
  return <View pointerEvents="none" style={[{ width: 26, height: 22 }, style]}>
    <Bead size={9} pearl={pearl} style={{ position: "absolute", right: 0, top: 2 }} />
    <Bead size={5} pearl={pearl} style={{ position: "absolute", right: 11, top: 0 }} />
    <Bead size={4} pearl={pearl} style={{ position: "absolute", right: 6, top: 13 }} />
  </View>;
}
