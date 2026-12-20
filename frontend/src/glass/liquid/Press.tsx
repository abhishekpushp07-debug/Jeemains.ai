// Phase 63a (REQ-6307, REQ-6308): the press response of every glass control: a gentle squish (about 0.96) and a soft
// radial glow that blooms under the finger, then a spring back. UI thread. Reduce Motion: a simple dim fade, no glow.
import { memo } from "react";
import { type GestureResponderEvent, Platform, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { ReduceMotion, useAnimatedStyle, useSharedValue, withSpring, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";
import { liquidOf, useTheme } from "@/src/theme";

const G = 46; // glow radius
const BACK = { damping: 15, stiffness: 280, mass: 0.7 };

export function useLiquidPress(scale = 0.96) {
  const { animate } = useMotion();
  const p = useSharedValue(0);
  const gx = useSharedValue(0);
  const gy = useSharedValue(0);
  const onIn = (e?: GestureResponderEvent) => {
    const n = e?.nativeEvent;
    gx.set(typeof n?.locationX === "number" ? n.locationX : 0);
    gy.set(typeof n?.locationY === "number" ? n.locationY : 0);
    p.set(withTiming(1, { duration: animate ? 110 : 90, reduceMotion: ReduceMotion.Never })); // Reduce Motion: this is the simple dim fade
  };
  const onOut = () => { p.set(animate ? withSpring(0, BACK) : withTiming(0, { duration: 140, reduceMotion: ReduceMotion.Never })); };
  const squish = useAnimatedStyle(() => (animate ? { transform: [{ scale: 1 - (1 - scale) * p.get() }] } : { opacity: 1 - 0.2 * Math.max(0, p.get()) }), [animate, scale]);
  const glow = useAnimatedStyle(() => ({
    opacity: animate ? Math.max(0, Math.min(1, p.get())) : 0,
    transform: [{ translateX: gx.get() - G }, { translateY: gy.get() - G }, { scale: 0.55 + 0.45 * Math.max(0, p.get()) }],
  }), [animate]);
  return { onIn, onOut, squish, glow };
}

const css = (v: string) => (Platform.OS === "web" ? { backgroundImage: v } : { experimental_backgroundImage: v }) as ViewStyle;

/** The glow layer, clipped to the control's shape. Put it last inside the pressed view. */
export const PressGlow = memo(function PressGlow({ style, radius }: { style: ReturnType<typeof useAnimatedStyle>; radius: number }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  return (
    <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden" }]}>
      <Animated.View style={[styles.glow, css(`radial-gradient(circle closest-side, ${t.glow} 0%, rgba(255,255,255,0) 100%)`), style]} />
    </View>
  );
});

const styles = StyleSheet.create({
  glow: { position: "absolute", left: 0, top: 0, width: G * 2, height: G * 2, borderRadius: G },
});
