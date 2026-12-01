// The Quiz key on the main tab bar (it opens Rapid Fire): the owner's PCM badge (π, atom, flask, gold wings), rising
// out of the dock (1 Dec 2026; it took the fire circle's place). A warm gold light breathes behind it and the badge
// gently swells with it, so the eye finds it. CSS animation (UI thread on phones, plain CSS on the web); with reduced
// motion, or while another screen covers the tabs, it rests.
import React from "react";
import { Image, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { css } from "react-native-reanimated";
import Svg, { Circle, Defs, RadialGradient, Stop } from "react-native-svg";
import { useStill } from "@/src/motion";
import { arena } from "@/src/theme";

// 180 × 180, transparent, cut from the owner's upload (its soft outer haze taken off so the dark dock stays clean).
const BADGE = require("../../assets/images/pcm-quiz.webp");

const loop = (still: boolean, name: any, ms: number) => (still ? null : {
  animationName: name, animationDuration: ms, animationIterationCount: "infinite" as const,
  animationTimingFunction: "ease-in-out" as const, animationDirection: "alternate" as const,
});
const HALO = css.keyframes({ from: { opacity: 0.35, transform: [{ scale: 0.92 }] }, to: { opacity: 1, transform: [{ scale: 1.08 }] } });
const SWELL = css.keyframes({ from: { transform: [{ scale: 1 }] }, to: { transform: [{ scale: 1.05 }] } });

export function QuizBadge({ size, style, testID = "tab-rapid-badge" }: { size: number; style?: StyleProp<ViewStyle>; testID?: string }) {
  const still = useStill();
  return <View testID={testID} accessible={false} style={[{ width: size, height: size }, style]}>
    <Animated.View pointerEvents="none" style={[styles.halo, { width: size + 18, height: size + 18, left: -9, top: -9 }, loop(still, HALO, 1700)]}>
      <Svg width="100%" height="100%" viewBox="0 0 100 100">
        <Defs><RadialGradient id="pcmHalo" cx="50%" cy="50%" r="50%">
          <Stop offset="0.55" stopColor={arena.gold} stopOpacity={0.5} /><Stop offset="1" stopColor={arena.gold} stopOpacity={0} />
        </RadialGradient></Defs>
        <Circle cx={50} cy={50} r={50} fill="url(#pcmHalo)" />
      </Svg>
    </Animated.View>
    <Animated.View style={[styles.fill, loop(still, SWELL, 1700)]}>
      {/* Explicit size: web otherwise gives a required image its natural size. */}
      <Image source={BADGE} resizeMode="contain" style={styles.fill} />
    </Animated.View>
  </View>;
}

const styles = StyleSheet.create({
  halo: { position: "absolute" },
  fill: { width: "100%", height: "100%" },
});
