// The Formula Quiz key on the main tab bar (it opens Rapid Fire): a round ember with a fire that really burns inside it,
// and the arena's own logo (the Phoenix Diamond, small) standing in that fire, rising out of the dock (the owner,
// 1 Dec 2026; it took the blue diamond's place). Three flames sway and flicker each at its own pace, sparks rise, the
// halo breathes. CSS animation (UI thread on phones, plain CSS on the web); with reduced motion, or while another screen
// covers the tabs, it rests in its best pose.
import React from "react";
import { StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { css } from "react-native-reanimated";
import Svg, { Circle, Defs, Ellipse, LinearGradient, Path, RadialGradient, Stop } from "react-native-svg";
import { useStill } from "@/src/motion";
import { allIndia, arena, fx } from "@/src/theme";
import { PhoenixDiamond } from "@/src/rapid/Art";

type Ease = "linear" | "ease-in-out" | "ease-out";
const loop = (still: boolean, name: any, ms: number, o: { delay?: number; ease?: Ease; alt?: boolean } = {}) => (still ? null : {
  animationName: name, animationDuration: ms, animationDelay: o.delay || 0, animationIterationCount: "infinite" as const,
  animationTimingFunction: o.ease || "ease-in-out", animationDirection: o.alt ? ("alternate" as const) : ("normal" as const),
});
const pose = (sx: number, sy: number, r: number) => ({ transform: [{ scaleX: sx }, { scaleY: sy }, { rotate: `${r}deg` }] });

// Each flame leans and stretches from its base, never in step with the others.
const SWAY = css.keyframes({ "0%": pose(1, 1, 0), "25%": pose(0.93, 1.09, -4), "50%": pose(1.05, 0.95, 3), "75%": pose(0.96, 1.06, -2), "100%": pose(1, 1, 0) });
const LICK = css.keyframes({ "0%": pose(1, 1, 0), "30%": pose(1.06, 0.92, 4), "60%": pose(0.92, 1.12, -3), "100%": pose(1, 1, 0) });
const CORE = css.keyframes({ from: { opacity: 0.78, ...pose(1.08, 0.88, 0) }, to: { opacity: 1, ...pose(0.94, 1.1, 0) } });
const HALO = css.keyframes({ from: { opacity: 0.4, transform: [{ scale: 0.94 }] }, to: { opacity: 1, transform: [{ scale: 1.06 }] } });
const RISE = css.keyframes({
  "0%": { opacity: 0, transform: [{ translateY: 0 }, { translateX: 0 }, { scale: 1 }] },
  "20%": { opacity: 1, transform: [{ translateY: -6 }, { translateX: -1 }, { scale: 1 }] },
  "100%": { opacity: 0, transform: [{ translateY: -28 }, { translateX: 3 }, { scale: 0.4 }] },
});
const SPARKS = [
  { left: "36%", size: 3, color: fx.ember, ms: 1700, delay: 0 },
  { left: "58%", size: 2.5, color: arena.gold, ms: 2100, delay: 650 },
  { left: "47%", size: 2, color: allIndia.hot, ms: 1500, delay: 1250 },
] as const;

// Drawn on a 100 × 100 square; every flame stands on the same base (50, 90).
const OUTER = "M50 8 C60 26 80 40 80 63 C80 81 67 92 50 92 C33 92 20 81 20 63 C20 49 28 41 34 31 C36 41 40 47 45 49 C42 35 44 20 50 8 Z";
const MIDDLE = "M51 30 C58 42 69 52 69 68 C69 82 61 91 50 91 C39 91 31 82 31 68 C31 58 37 52 41 46 C43 54 46 57 49 58 C47 50 47 40 51 30 Z";
const INNER = "M50 52 C55 60 61 66 61 76 C61 86 56 91 50 91 C44 91 39 86 39 76 C39 69 45 63 50 52 Z";

function Flame({ d, id, stops }: { d: string; id: string; stops: [string, string, string] }) {
  return <Svg width="100%" height="100%" viewBox="0 0 100 100">
    <Defs><LinearGradient id={id} x1="0" y1="0" x2="0" y2="1">
      <Stop offset="0" stopColor={stops[0]} stopOpacity={0.85} /><Stop offset="0.5" stopColor={stops[1]} /><Stop offset="1" stopColor={stops[2]} />
    </LinearGradient></Defs>
    <Path d={d} fill={`url(#${id})`} />
  </Svg>;
}

export function FireCircle({ size, style, testID = "tab-rapid-fire" }: { size: number; style?: StyleProp<ViewStyle>; testID?: string }) {
  const still = useStill();
  const ring = { width: size, height: size, borderRadius: size / 2 };
  return <View testID={testID} accessible={false} style={[{ width: size, height: size }, style]}>
    {/* The warm light round the circle. */}
    <Animated.View pointerEvents="none" style={[styles.halo, { width: size + 16, height: size + 16, left: -8, top: -8 }, loop(still, HALO, 1600, { alt: true })]}>
      <Svg width="100%" height="100%" viewBox="0 0 100 100">
        <Defs><RadialGradient id="fqHalo" cx="50%" cy="50%" r="50%">
          <Stop offset="0.6" stopColor={fx.fire} stopOpacity={0.55} /><Stop offset="1" stopColor={fx.fire} stopOpacity={0} />
        </RadialGradient></Defs>
        <Circle cx={50} cy={50} r={50} fill="url(#fqHalo)" />
      </Svg>
    </Animated.View>
    <View style={[styles.circle, ring]}>
      {/* A dark hearth, glowing where the fire stands. */}
      <Svg style={StyleSheet.absoluteFill} width="100%" height="100%" viewBox="0 0 100 100">
        <Defs><RadialGradient id="fqHearth" cx="50%" cy="78%" r="70%">
          <Stop offset="0" stopColor={allIndia.flame} stopOpacity={0.75} /><Stop offset="0.5" stopColor={arena.bgDeep} /><Stop offset="1" stopColor={allIndia.ink} />
        </RadialGradient></Defs>
        <Circle cx={50} cy={50} r={50} fill="url(#fqHearth)" />
      </Svg>
      <Animated.View style={[styles.flame, loop(still, SWAY, 1150)]}><Flame d={OUTER} id="fqOuter" stops={[fx.crimson, allIndia.flame, fx.fire]} /></Animated.View>
      <Animated.View style={[styles.flame, loop(still, LICK, 820, { delay: 180 })]}><Flame d={MIDDLE} id="fqMiddle" stops={[allIndia.flame, allIndia.ember, arena.gold]} /></Animated.View>
      <Animated.View style={[styles.flame, loop(still, CORE, 480, { alt: true })]}><Flame d={INNER} id="fqInner" stops={[arena.gold, allIndia.hot, fx.white]} /></Animated.View>
      {/* The arena's logo, the same Phoenix Diamond as its bar, small, a little below the middle so the flames rise over it. */}
      <View testID={`${testID}-logo`} pointerEvents="none" style={[styles.logo, { paddingTop: Math.round(size * 0.14) }]}>
        <PhoenixDiamond width={Math.round(size * 0.84)} breathe />
      </View>
      {still ? null : SPARKS.map((s, i) => <Animated.View key={i} pointerEvents="none"
        style={[styles.spark, { left: s.left, width: s.size, height: s.size, borderRadius: s.size, backgroundColor: s.color }, loop(false, RISE, s.ms, { delay: s.delay, ease: "ease-out" })]} />)}
      {/* The glassy top of the circle. */}
      <Svg pointerEvents="none" style={StyleSheet.absoluteFill} width="100%" height="100%" viewBox="0 0 100 100">
        <Ellipse cx={50} cy={22} rx={30} ry={13} fill={fx.white} opacity={0.14} />
      </Svg>
    </View>
  </View>;
}

const styles = StyleSheet.create({
  halo: { position: "absolute" },
  circle: { overflow: "hidden", borderWidth: 2, borderColor: arena.gold, backgroundColor: allIndia.ink },
  // Every flame grows from its base, near the bottom of the circle.
  flame: { position: "absolute", left: "8%", top: "10%", width: "84%", height: "84%", transformOrigin: "50% 90%" },
  spark: { position: "absolute", bottom: "30%" },
  logo: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0, alignItems: "center", justifyContent: "center" },
});
