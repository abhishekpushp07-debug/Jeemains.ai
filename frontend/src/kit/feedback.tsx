// The glass interaction kit (owner's 3 videos, design_refs/videos/MOTION_GUIDE.md): feedback pieces. Reanimated on the
// UI thread; still under Reduce Motion and Smooth Mode (useMotion().animate); never louder than Home.
// Pieces here: glossy primary CTA (press spring + highlight sweep) with the Continue → Done morph, skeleton shimmer,
// star bounce, badge pop, step track, and the breath arc (CardClock urgency). The toast is src/note/Note.tsx.
import { LinearGradient } from "@/src/kit/Gradient";
import { useEffect } from "react";
import { ActivityIndicator, Pressable, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, interpolate, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { LOOPS, useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const SPRING = { damping: 16, stiffness: 320, mass: 0.7 }; // ~150–250 ms with a small overshoot

/** Glossy primary CTA: deep fill, a highlight that sweeps across once on press, scale 0.95 spring. `done` morphs the
 *  label into a check with a soft emerald glow (~300 ms). */
export function GlossyCTA({ testID, label: text, onPress, icon, busy, done, doneLabel = "Done", disabled, style }: {
  testID: string; label: string; onPress: () => void; icon?: IconName; busy?: boolean; done?: boolean; doneLabel?: string; disabled?: boolean; style?: StyleProp<ViewStyle>;
}) {
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const s = useSharedValue(1), sweep = useSharedValue(-1), d = useSharedValue(done ? 1 : 0);
  useEffect(() => { d.value = animate ? withTiming(done ? 1 : 0, { duration: 300 }) : done ? 1 : 0; }, [done, animate, d]);
  const press = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  const shine = useAnimatedStyle(() => ({ transform: [{ translateX: interpolate(sweep.value, [-1, 1], [-160, 420]) }, { rotate: "18deg" }], opacity: sweep.value > -1 && sweep.value < 1 ? 0.35 : 0 }));
  const face = useAnimatedStyle(() => ({ opacity: Math.max(0, 1 - d.value * 2.5), transform: [{ scale: 1 - d.value * 0.1 }] })); // gone before the check shows: never two labels at once
  const check = useAnimatedStyle(() => ({ opacity: Math.max(0, (d.value - 0.4) / 0.6), transform: [{ scale: 0.8 + d.value * 0.2 }] }));
  const glow = useAnimatedStyle(() => ({ opacity: d.value }));
  const off = disabled || busy;
  // Active: luminous sapphire glass with a bright rim (dark) / solid royal blue (light). Disabled in dark: a plain
  // frosted plate with a hairline and quiet text, so the two never look alike. A busy button keeps its active look.
  const flat = disabled && !busy && scheme === "dark";
  const label = flat ? colors.textTertiary : colors.ctaLabel;
  return (
    <Pressable testID={testID} accessibilityRole="button" accessibilityState={{ disabled: !!off, busy: !!busy }} disabled={off || done}
      onPressIn={() => { if (animate) s.set(withSpring(0.95, SPRING)); }}
      onPressOut={() => { s.set(animate ? withSpring(1, SPRING) : 1); }}
      onPress={() => { tapFeedback(); if (animate) sweep.set(withSequence(withTiming(-1, { duration: 0 }), withTiming(1, { duration: 520, easing: Easing.out(Easing.quad) }))); onPress(); }}
      style={style}>
      <Animated.View style={[styles.cta, flat ? { backgroundColor: colors.glassTop, borderColor: colors.hairline, borderWidth: 1 }
        : { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim, borderWidth: scheme === "dark" ? 1.5 : 0, boxShadow: scheme === "dark" ? `0 0 18px ${colors.ctaGlow}` : undefined, /* light: no glow (REQ-650) */ opacity: off && scheme !== "dark" ? 0.55 : 1 }, press]}>
        {flat ? null : <LinearGradient pointerEvents="none" colors={[colors.ctaFillTop, colors.ctaFill]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={[StyleSheet.absoluteFill, styles.round]} />}
        <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.round, { backgroundColor: colors.surface }, glow]}>
          <View style={[StyleSheet.absoluteFill, styles.round, { backgroundColor: colors.emeraldFill, borderColor: colors.emerald, borderWidth: 1 }]} />
        </Animated.View>
        {flat ? null : <LinearGradient pointerEvents="none" colors={[scheme === "dark" ? "rgba(255,255,255,0.10)" : "rgba(255,255,255,0.28)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={[StyleSheet.absoluteFill, styles.round, { height: scheme === "dark" ? "28%" : "55%" }]} />}
        <Animated.View pointerEvents="none" style={[styles.sweep, shine]} />
        <Animated.View style={[styles.row, face]}>
          {busy ? <ActivityIndicator color={label} /> : icon ? <Icon name={icon} size={17} color={label} strokeWidth={1.8} /> : null}
          <T variant="headline" numberOfLines={2} style={{ color: label, textAlign: "center", flexShrink: 1 }}>{text}</T>
        </Animated.View>
        <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.row, check]}>
          <Icon name="check" size={18} color={colors.emerald} strokeWidth={2.4} />
          <T variant="headline" style={{ color: colors.emerald }}>{doneLabel}</T>
        </Animated.View>
      </Animated.View>
    </Pressable>
  );
}

/** Skeleton shimmer: glass placeholders with a soft light sweep. */
export function Skeleton({ rows = 4, height = 56, testID = "skeleton" }: { rows?: number; height?: number; testID?: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const x = useSharedValue(0);
  useEffect(() => { if (animate && LOOPS) x.value = withRepeat(withTiming(1, { duration: 1300, easing: Easing.inOut(Easing.quad) }), -1, false); }, [animate, x]); // P133b: no shimmer
  const sweep = useAnimatedStyle(() => ({ transform: [{ translateX: interpolate(x.value, [0, 1], [-220, 520]) }] }));
  return (
    <View testID={testID} accessibilityLabel="Loading" style={{ gap: 10 }}>
      {Array.from({ length: rows }, (_, i) => (
        <View key={i} style={[styles.bone, { height, backgroundColor: colors.glassTop, borderColor: colors.hairline }]}>
          <Animated.View style={[styles.shimmer, sweep]}>
            <LinearGradient colors={["rgba(255,255,255,0)", colors.glassGloss, "rgba(255,255,255,0)"]} start={{ x: 0, y: 0.5 }} end={{ x: 1, y: 0.5 }} style={StyleSheet.absoluteFill} />
          </Animated.View>
        </View>
      ))}
    </View>
  );
}

/** Star bounce: 1 → 1.25 → 1 with a spring and a tiny glow burst whenever `on` turns true. */
export function BounceIcon({ on, children }: { on: boolean; children: React.ReactNode }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const s = useSharedValue(1), g = useSharedValue(0);
  useEffect(() => {
    if (!on || !animate) return;
    s.value = withSequence(withSpring(1.25, SPRING), withSpring(1, SPRING));
    g.value = withSequence(withTiming(1, { duration: 90 }), withTiming(0, { duration: 380 }));
  }, [on, animate, s, g]);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  const burst = useAnimatedStyle(() => ({ opacity: g.value * 0.6, transform: [{ scale: 0.6 + g.value * 0.9 }] }));
  return (
    <View style={styles.center}>
      <Animated.View pointerEvents="none" style={[styles.burst, { backgroundColor: colors.goldFill, borderColor: colors.gold }, burst]} />
      <Animated.View style={st}>{children}</Animated.View>
    </View>
  );
}

/** Badge pop: a small accent badge that pops in with a bounce. */
export function BadgePop({ count, testID }: { count: number; testID?: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const s = useSharedValue(count ? 1 : 0);
  useEffect(() => { s.value = count ? (animate ? withSequence(withTiming(0.4, { duration: 0 }), withSpring(1, { damping: 9, stiffness: 300 })) : 1) : 0; }, [count, animate, s]);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }], opacity: s.value > 0.05 ? 1 : 0 }));
  return <Animated.View testID={testID} style={[styles.badge, { backgroundColor: colors.ruby }, st]}><T variant="caption" style={{ color: colors.onBrand, fontSize: 10, lineHeight: 12 }}>{count > 99 ? "99+" : count}</T></Animated.View>;
}

/** Step track: a glowing marker that moves along a glass track (sprint progress). */
export function StepTrack({ index, total, testID = "step-track" }: { index: number; total: number; testID?: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const p = useSharedValue(0);
  const f = total > 1 ? index / (total - 1) : 1;
  useEffect(() => { p.value = animate ? withSpring(f, { damping: 20, stiffness: 180 }) : f; }, [f, animate, p]);
  const fill = useAnimatedStyle(() => ({ width: `${p.value * 100}%` }));
  return (
    <View testID={testID} accessibilityRole="progressbar" accessibilityValue={{ min: 1, max: total, now: index + 1 }} style={[styles.track, { backgroundColor: colors.track, borderColor: colors.hairline }]}>
      <Animated.View style={[styles.fill, { backgroundColor: colors.sapphire }, fill]}>
        <View style={[styles.marker, { backgroundColor: colors.sapphire, boxShadow: `0 0 8px ${colors.sapphire}` }]} />
      </Animated.View>
    </View>
  );
}

/** Breath arc: a ring that slowly swells and fades (used by CardClock in the last 5 s). */
export function Breath({ on, size, color }: { on: boolean; size: number; color: string }) {
  const { animate } = useMotion();
  const b = useSharedValue(0);
  useEffect(() => { b.value = on && animate ? withDelay(0, withRepeat(withTiming(1, { duration: 900, easing: Easing.out(Easing.quad) }), -1, false)) : 0; }, [on, animate, b]);
  const st = useAnimatedStyle(() => ({ opacity: on ? (1 - b.value) * 0.55 : 0, transform: [{ scale: 1 + b.value * 0.35 }] }));
  return <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: size / 2, borderWidth: 2, borderColor: color }, st]} />;
}

const styles = StyleSheet.create({
  cta: { minHeight: 52, borderRadius: 26, overflow: "hidden", justifyContent: "center", paddingHorizontal: 18, paddingVertical: 12 },
  round: { borderRadius: 26 },
  row: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8 },
  sweep: { position: "absolute", top: -20, bottom: -20, width: 26, backgroundColor: "rgba(255,255,255,0.35)" },
  bone: { borderRadius: 18, borderWidth: StyleSheet.hairlineWidth, overflow: "hidden" },
  shimmer: { position: "absolute", top: 0, bottom: 0, width: 200 },
  center: { alignItems: "center", justifyContent: "center" },
  burst: { position: "absolute", width: 30, height: 30, borderRadius: 15, borderWidth: 1 },
  badge: { minWidth: 18, height: 18, borderRadius: 9, paddingHorizontal: 4, alignItems: "center", justifyContent: "center" },
  track: { height: 6, borderRadius: 3, borderWidth: StyleSheet.hairlineWidth, overflow: "visible" },
  fill: { height: "100%", borderRadius: 3, justifyContent: "center", alignItems: "flex-end", minWidth: 6 },
  marker: { width: 10, height: 10, borderRadius: 5, marginRight: -3 },
});
