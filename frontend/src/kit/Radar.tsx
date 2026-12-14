// Radar sweep (kit): the "Finding a rival…" wait. A ring of pulses and a turning beam on the UI thread; still for
// Reduce Motion / Smooth Mode.
import { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";

import { useStill } from "@/src/rapid/Celebrate";
import { useTheme } from "@/src/theme";

export function Radar({ size = 180, testID = "radar" }: { size?: number; testID?: string }) {
  const { colors } = useTheme();
  const still = useStill();
  const turn = useSharedValue(0);
  const pulse = useSharedValue(0);
  useEffect(() => {
    if (still) return;
    turn.value = withRepeat(withTiming(1, { duration: 2400, easing: Easing.linear }), -1, false);
    pulse.value = withRepeat(withTiming(1, { duration: 1800, easing: Easing.out(Easing.quad) }), -1, false);
    return () => { cancelAnimation(turn); cancelAnimation(pulse); };
  }, [still, turn, pulse]);
  const beam = useAnimatedStyle(() => ({ transform: [{ rotate: `${turn.value * 360}deg` }] }));
  const ring = useAnimatedStyle(() => ({ opacity: 0.7 * (1 - pulse.value), transform: [{ scale: 0.3 + 0.7 * pulse.value }] }));
  const r = size / 2;
  return (
    <View testID={testID} style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      {[1, 0.66, 0.33].map((k) => (
        <View key={k} style={[styles.abs, { width: size * k, height: size * k, borderRadius: r * k, borderColor: colors.hairline, backgroundColor: k === 1 ? colors.sapphireFill : "transparent" }]} />
      ))}
      <Animated.View style={[styles.abs, { width: size, height: size, borderRadius: r, borderColor: colors.sapphire, borderWidth: 1.5 }, ring]} />
      <Animated.View style={[styles.abs, { width: size, height: size, borderWidth: 0 }, beam]}>
        <View style={{ position: "absolute", left: r - 1, top: 6, width: 2, height: r - 6, borderRadius: 1, backgroundColor: colors.sapphire }} />
        <View style={{ position: "absolute", left: r + 10, top: r * 0.35, width: 8, height: 8, borderRadius: 4, backgroundColor: colors.gold }} />
      </Animated.View>
      <View style={[styles.dot, { backgroundColor: colors.sapphire }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  abs: { position: "absolute", borderWidth: 1 },
  dot: { width: 12, height: 12, borderRadius: 6 },
});
