// Phase 34b: the two big soft lights that drift very slowly over a story (reference: frontend/src/stories/Glow.tsx).
// Drawn, never a picture; they only move and never change size. Still under Reduce Motion / Smooth Mode, while the app
// is in the background, or on a story that is not the one in front (rest).
import React, { useEffect } from "react";
import { Platform, StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming, type SharedValue } from "react-native-reanimated";
import Svg, { Circle, Defs, RadialGradient, Stop } from "react-native-svg";

import { useMotion } from "@/src/motion/MotionProvider";

const SIZE = 340, DRIFT_MS = 14000;

// Phase 105 (pocket 5): on the web the drift is a CSS keyframe loop (the compositor), held (paused) where it is when still,
// like the cancelled worklet; native keeps Reanimated.
const WEB = Platform.OS === "web";
// web: a plain View carries the CSS keyframes (Reanimated's Animated.View takes animation* props for its own CSS system)
const OrbView = WEB ? View : Animated.View;
const drift = StyleSheet.create({
  a: { animationKeyframes: [{ "0%": { transform: "translateX(0px) translateY(0px)" }, "100%": { transform: "translateX(24px) translateY(-18px)" } }], animationDuration: `${DRIFT_MS}ms` } as object,
  b: { animationKeyframes: [{ "0%": { transform: "translateX(0px) translateY(0px)" }, "100%": { transform: "translateX(-24px) translateY(18px)" } }], animationDuration: `${DRIFT_MS * 1.3}ms` } as object,
  loop: { animationTimingFunction: "cubic-bezier(0.37, 0, 0.63, 1)", animationIterationCount: "infinite", animationDirection: "alternate" } as object,
});

function Orb({ color, id, style, k, web }: { color: string; id: string; style: object; k: SharedValue<number>; web?: object }) {
  const anim = useAnimatedStyle(() => ({ transform: [{ translateX: (k.value - 0.5) * 48 }, { translateY: (0.5 - k.value) * 36 }] }));
  const move = WEB ? web : anim;
  return (
    <OrbView pointerEvents="none" style={[styles.orb, style, move]}>
      <Svg width={SIZE} height={SIZE}>
        <Defs>
          <RadialGradient id={id} cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor={color} stopOpacity={0.42} />
            <Stop offset="1" stopColor={color} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Circle cx={SIZE / 2} cy={SIZE / 2} r={SIZE / 2} fill={`url(#${id})`} />
      </Svg>
    </OrbView>
  );
}

export const Glow = React.memo(function Glow({ colors, id, rest }: { colors: readonly [string, string]; id: string; rest: boolean }) {
  const { decor, appActive } = useMotion();
  const still = !decor || !appActive || rest;
  const a = useSharedValue(0.5), b = useSharedValue(0.5);
  useEffect(() => {
    if (still || WEB) { cancelAnimation(a); cancelAnimation(b); return; } // web: CSS keyframes
    a.value = withRepeat(withTiming(1, { duration: DRIFT_MS, easing: Easing.inOut(Easing.sin) }), -1, true);
    b.value = withRepeat(withTiming(0, { duration: DRIFT_MS * 1.3, easing: Easing.inOut(Easing.sin) }), -1, true);
    return () => { cancelAnimation(a); cancelAnimation(b); };
  }, [still, a, b]);
  return (
    <View testID="story-glow" pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={StyleSheet.absoluteFill}>
      <Orb color={colors[0]} id={`${id}-a`} style={styles.one} k={a} web={[drift.a, drift.loop, still ? { animationPlayState: "paused" } : null]} />
      <Orb color={colors[1]} id={`${id}-b`} style={styles.two} k={b} web={[drift.b, drift.loop, still ? { animationPlayState: "paused" } : null]} />
    </View>
  );
});

const styles = StyleSheet.create({
  orb: { position: "absolute", width: SIZE, height: SIZE },
  one: { top: -90, left: -120 },
  two: { bottom: -60, right: -140 },
});
