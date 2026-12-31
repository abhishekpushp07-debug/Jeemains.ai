// Phase 63a (REQ-6307, REQ-6308): the press response of every glass control: a gentle squish (about 0.96) and a soft
// radial glow that blooms under the finger, then a spring back. UI thread. Reduce Motion: a simple dim fade, no glow.
import { memo } from "react";
import { type GestureResponderEvent } from "react-native";
import { ReduceMotion, useAnimatedStyle, useSharedValue, withSpring, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";

const G = 46; // where the (removed) glow centred under the finger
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

/** Phase 141: the press glow is gone (decoration); kept as a no-op so callers keep compiling. */
export const PressGlow = memo(function PressGlow(_: { style: ReturnType<typeof useAnimatedStyle>; radius: number }) { return null; });
