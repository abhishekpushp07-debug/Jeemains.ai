// Score 200 page's background, "Raktbhoomi" (the owner, 2 Dec 2026): blood red at the top fading to near black, two
// pairs of crossed swords as faint steel shadows behind, and embers rising slowly. It stays put while the page scrolls.
// The embers rest (and hide) with reduced motion, while another screen covers this one, or on a phone that cannot keep up.
import React from "react";
import { StyleSheet, View, useWindowDimensions } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import Animated, { css } from "react-native-reanimated";
import Svg, { Defs, Ellipse, G, Path, RadialGradient, Stop } from "react-native-svg";
import { useStill } from "@/src/motion";
import { colors } from "@/src/theme";

/** One sword pointing up, drawn on a 20 × 200 box: blade, cross-guard, grip and pommel. */
const SWORD = "M10 0 L13 14 L13 140 L22 140 L22 146 L13 146 L13 172 L15 172 L15 176 L13 176 L13 186 Q10 196 7 186 L7 176 L5 176 L5 172 L7 172 L7 146 L-2 146 L-2 140 L7 140 L7 14 Z";

function CrossedSwords({ x, y, size, tilt = 0 }: { x: number; y: number; size: number; tilt?: number }) {
  const k = size / 200;
  const one = (deg: number) => <G transform={`translate(${x} ${y}) rotate(${deg + tilt}) scale(${k}) translate(-10 -100)`}><Path d={SWORD} fill={colors.custom_warBlade} /></G>;
  return <G>{one(-34)}{one(34)}</G>;
}

// Embers: [left %, size px, rise ms, delay ms, hot]. They start low and rise most of the screen while fading.
const EMBERS = [
  [8, 3, 9000, 0, 0], [17, 2, 11500, 2600, 1], [26, 3.5, 10200, 5200, 0], [35, 2, 12600, 1400, 0], [44, 3, 9600, 7000, 1],
  [53, 2.5, 11000, 3800, 0], [62, 3, 12200, 900, 0], [71, 2, 9800, 6100, 1], [80, 3.5, 10800, 2100, 0], [89, 2.5, 12000, 4600, 0],
  [12, 2, 13000, 8200, 0], [67, 2.5, 13400, 9400, 1],
] as const;

export function WarBackground() {
  const still = useStill();
  const { width: W, height: H } = useWindowDimensions();
  const rise = Math.round(H * 0.8);
  const RISE = React.useMemo(() => css.keyframes({
    "0%": { opacity: 0, transform: [{ translateY: 0 }, { translateX: 0 }] },
    "12%": { opacity: 0.9, transform: [{ translateY: -rise * 0.12 }, { translateX: 4 }] },
    "60%": { opacity: 0.6, transform: [{ translateY: -rise * 0.6 }, { translateX: -6 }] },
    "100%": { opacity: 0, transform: [{ translateY: -rise }, { translateX: 3 }] },
  }), [rise]);
  return <View testID="s200-war-bg" pointerEvents="none" style={StyleSheet.absoluteFill}>
    <LinearGradient colors={[colors.custom_warTop, colors.custom_warMid, colors.custom_warBottom]} locations={[0, 0.45, 1]} style={StyleSheet.absoluteFill} />
    <Svg width={W} height={H} style={StyleSheet.absoluteFill}>
      <Defs><RadialGradient id="warSky" cx="50%" cy="0%" r="70%">
        <Stop offset="0" stopColor={colors.custom_warGlow} /><Stop offset="1" stopColor={colors.custom_warGlow} stopOpacity={0} />
      </RadialGradient></Defs>
      {/* The red sky over the field. */}
      <Ellipse cx={W / 2} cy={0} rx={W * 0.9} ry={H * 0.32} fill="url(#warSky)" />
      {/* Steel shadows: a big pair behind the top right, a smaller pair low on the left. */}
      <CrossedSwords x={W * 0.82} y={H * 0.2} size={Math.min(W * 0.7, 300)} tilt={6} />
      <CrossedSwords x={W * 0.14} y={H * 0.82} size={Math.min(W * 0.5, 220)} tilt={-8} />
    </Svg>
    {still ? null : EMBERS.map(([left, size, ms, delay, hot], i) => <Animated.View key={i} style={[styles.ember, {
      left: `${left}%`, bottom: H * 0.04, width: size, height: size, borderRadius: size, backgroundColor: hot ? colors.custom_warEmberHot : colors.custom_warEmber,
      animationName: RISE, animationDuration: ms, animationDelay: delay, animationIterationCount: "infinite", animationTimingFunction: "linear",
    }]} />)}
  </View>;
}

const styles = StyleSheet.create({
  ember: { position: "absolute", opacity: 0 },
});
