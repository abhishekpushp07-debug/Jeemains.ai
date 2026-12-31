// Phase 63a (REQ-6306, REQ-6308): the water-droplet selection lens and its liquid slide. The lens' leading edge runs
// ahead on a stiff spring while the trailing edge follows on a softer one, so the droplet stretches in the travel
// direction (capped), squashes slightly in height, overshoots a hair and settles. UI thread (Reanimated). Reduce Motion:
// the lens moves at once and fades in (no stretch, no bounce).
import { memo, useEffect, useRef } from "react";
import { StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";
import { Easing, ReduceMotion, useAnimatedStyle, useSharedValue, withSequence, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";
import { liquidOf, useTheme } from "@/src/theme";
import { useLiquidFlags } from "./flags";

const MAX_STRETCH = 1.42;

/** Animated style for a lens of width `width` (default `step`) sitting at `index * step` (add your own left / top /
 *  size). */
export function useDroplet(index: number, step: number, width = step) {
  const { animate } = useMotion();
  const lead = useSharedValue(index * step);
  const trail = useSharedValue(index * step);
  const fade = useSharedValue(1);
  const prev = useRef({ index, step });
  useEffect(() => {
    const target = index * step;
    const p = prev.current;
    prev.current = { index, step };
    if (p.step !== step || p.index === index) { lead.set(target); trail.set(target); return; } // first layout / resize: no motion
    if (!animate) {
      lead.set(target); trail.set(target);
      // the fade is the Reduce Motion replacement, so it runs even though the system asks for reduced motion
      fade.set(withSequence(withTiming(0.35, { duration: 0, reduceMotion: ReduceMotion.Never }), withTiming(1, { duration: 180, reduceMotion: ReduceMotion.Never })));
      return;
    }
    lead.set(withTiming(target, { duration: 120, easing: Easing.out(Easing.cubic) })); // P133b: functional motion <= 150 ms
    trail.set(withTiming(target, { duration: 150, easing: Easing.out(Easing.cubic) }));
  }, [index, step, animate, lead, trail, fade]);
  return useAnimatedStyle(() => {
    const a = lead.get(), b = trail.get();
    if (width <= 0) return { opacity: fade.get() };
    const sx = Math.min(MAX_STRETCH, 1 + Math.abs(a - b) / width);
    const dir = a >= b ? 1 : -1;
    const leadingEdge = dir > 0 ? a + width : a; // the leading edge stays where the stiff spring has it
    const centre = leadingEdge - (dir * sx * width) / 2;
    return { opacity: fade.get(), transform: [{ translateX: centre - width / 2 }, { scaleX: sx }, { scaleY: 1 - (sx - 1) * 0.22 }] };
  }, [width]);
}

/** Phase 141: the selection lens is one clean glass view (fill + 1 hairline rim + 1 soft shadow). `pearl`: a white
 *  lens; `accent`: its rim in that colour; `glow`: its shadow; `deep`: a darker dark-mode body. */
export const DropletLens = memo(function DropletLens({ style, radius = 999, pearl, accent, glow, deep }: { style?: StyleProp<ViewStyle>; radius?: number; pearl?: boolean; accent?: string; glow?: string; deep?: boolean }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  const fill = pearl ? "#FFFFFF" : solid ? t.solid : deep && t.scheme === "dark" ? "rgba(255,255,255,0.08)" : t.lensTop;
  return <View pointerEvents="none" style={[{ borderRadius: radius, backgroundColor: fill, borderWidth: 1, borderColor: accent ?? t.lensRim, boxShadow: glow ?? t.lensShadow }, style]} />;
});

/** Phase 141: the segmented control's lens, the same one clean view, a little inset in its segment. */
export const DomeLens = memo(function DomeLens({ style, onDeep }: { style?: StyleProp<ViewStyle>; onDeep?: boolean }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  return (
    <View pointerEvents="none" style={style}>
      <View style={[styles.domeBox, { borderRadius: 999, backgroundColor: solid ? t.solid : onDeep ? "rgba(255,255,255,0.14)" : t.lensTop, borderWidth: 1, borderColor: t.lensRim, boxShadow: t.lensShadow }]} />
    </View>
  );
});

const styles = StyleSheet.create({
  domeBox: { position: "absolute", left: "4%", right: "4%", top: 5, bottom: 5 }, // centred in its segment, on the track
});
