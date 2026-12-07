import React, { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, RadialGradient, Stop } from "react-native-svg";
import { useStill } from "@/src/motion";

// The two big soft lights that drift very slowly over a story's world (Stories 2.0, plan/plan.md "jewel-box"). Drawn,
// never a picture; they only move and never change size, so the page stays light. Still under Reduce Motion, on a phone
// that cannot keep up, while the viewer is not in front (useStill), or on a story that is not the one in front (rest).
const SIZE = 340, DRIFT_MS = 14000;

function Orb({ color, id, style, k }: { color: string; id: string; style: object; k: { get(): number } }) {
  const move = useAnimatedStyle(() => ({ transform: [{ translateX: (k.get() - 0.5) * 48 }, { translateY: (0.5 - k.get()) * 36 }] }));
  return (
    <Animated.View pointerEvents="none" style={[styles.orb, style, move]}>
      <Svg width={SIZE} height={SIZE}>
        <Defs>
          <RadialGradient id={id} cx="50%" cy="50%" r="50%">
            <Stop offset="0" stopColor={color} stopOpacity={0.42} />
            <Stop offset="1" stopColor={color} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Circle cx={SIZE / 2} cy={SIZE / 2} r={SIZE / 2} fill={`url(#${id})`} />
      </Svg>
    </Animated.View>
  );
}

export const Glow = React.memo(function Glow({ colors, id, rest }: { colors: readonly [string, string]; id: string; rest: boolean }) {
  const still = useStill() || rest;
  const a = useSharedValue(0.5), b = useSharedValue(0.5);
  useEffect(() => {
    if (still) { cancelAnimation(a); cancelAnimation(b); return; }
    a.set(withRepeat(withTiming(1, { duration: DRIFT_MS, easing: Easing.inOut(Easing.sin) }), -1, true));
    b.set(withRepeat(withTiming(0, { duration: DRIFT_MS * 1.3, easing: Easing.inOut(Easing.sin) }), -1, true));
    return () => { cancelAnimation(a); cancelAnimation(b); };
  }, [still, a, b]);
  return (
    <View testID="story-glow" pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={StyleSheet.absoluteFill}>
      <Orb color={colors[0]} id={`${id}-a`} style={styles.one} k={a} />
      <Orb color={colors[1]} id={`${id}-b`} style={styles.two} k={b} />
    </View>
  );
});

const styles = StyleSheet.create({
  orb: { position: "absolute", width: SIZE, height: SIZE },
  one: { top: -90, left: -120 },
  two: { bottom: -60, right: -140 },
});
