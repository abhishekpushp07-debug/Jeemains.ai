// The glass interaction kit: controls. Glossy toggle, liquid glow slider, glass stepper, glass search bar, tag chips
// and the plan picker. The glossy segmented lens is Segmented in src/glass/Glass.tsx. See MOTION_GUIDE.md.
import { useEffect } from "react";
import { Pressable, StyleSheet, TextInput, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { FadeIn, FadeOut, runOnJS, useAnimatedStyle, useSharedValue, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { tapFeedback, Track } from "@/src/glass/Glass";
import { DropletLens, LiquidMaterial, PressGlow, useLiquidPress } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { SPRING } from "@/src/kit/feedback";
import { useMotion } from "@/src/motion/MotionProvider";
import { type, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const spring = (animate: boolean, v: number) => (animate ? withSpring(v, SPRING) : v);

/** Glossy toggle: frosted track, glossy knob with a specular dot, ~250 ms spring; the track tint fades in on its own
 * layer (Phase 27b: transform + opacity only; still under Reduce Motion / Smooth Mode). */
export function GlossyToggle({ value, onChange, testID, label }: { value: boolean; onChange: (v: boolean) => void; testID: string; label: string }) {
  const { colors } = useTheme();
  const { animate, smoothLevel } = useMotion();
  const x = useSharedValue(value ? 1 : 0);
  useEffect(() => { x.value = spring(animate && smoothLevel === 0, value ? 1 : 0); }, [value, animate, smoothLevel, x]);
  // Phase 63a: a liquid knob, a pearl water droplet that stretches while it travels and settles round
  const knob = useAnimatedStyle(() => { const k = Math.sin(x.value * Math.PI); return { transform: [{ translateX: x.value * 20 }, { scaleX: 1 + 0.26 * k }, { scaleY: 1 - 0.08 * k }] }; });
  const tint = useAnimatedStyle(() => ({ opacity: x.value }));
  const fx = useLiquidPress();
  return (
    <Pressable testID={testID} accessibilityRole="switch" accessibilityLabel={label} accessibilityState={{ checked: value }} aria-checked={value} onPress={() => { tapFeedback(); onChange(!value); }} onPressIn={fx.onIn} onPressOut={fx.onOut} hitSlop={8} style={styles.hit}>
      <Animated.View style={[styles.track, fx.squish]}>
        <Track radius={15} />
        <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.tint, { backgroundColor: colors.sapphire, borderColor: colors.sapphire }, tint]} />
        <Animated.View style={[styles.knob, knob]}><DropletLens pearl radius={11} style={StyleSheet.absoluteFill} /><View style={styles.spec} /></Animated.View>
        <PressGlow style={fx.glow} radius={15} />
      </Animated.View>
    </Pressable>
  );
}

/** Liquid glow slider: a glowing accent fill that follows a glossy handle, in real time (UI thread). */
export function GlowSlider({ value, min, max, step = 1, onChange, testID, width = 260 }: { value: number; min: number; max: number; step?: number; onChange: (v: number) => void; testID: string; width?: number }) {
  const { colors } = useTheme();
  const f = useSharedValue((value - min) / (max - min));
  useEffect(() => { f.value = (value - min) / (max - min); }, [value, min, max, f]);
  const emit = (p: number) => onChange(Math.round((min + p * (max - min)) / step) * step);
  const pan = Gesture.Pan().minDistance(0).onUpdate((e) => {
    const p = Math.min(1, Math.max(0, e.x / width));
    f.set(p);
    runOnJS(emit)(p);
  });
  const fill = useAnimatedStyle(() => ({ width: f.value * width }));
  const knob = useAnimatedStyle(() => ({ transform: [{ translateX: f.value * width - 11 }] }));
  return (
    <GestureDetector gesture={pan}>
      <View testID={testID} accessibilityRole="adjustable" accessibilityValue={{ min, max, now: value }} style={[styles.slider, { width }]}>
        <View style={[styles.rail, { backgroundColor: colors.track, borderColor: colors.hairline }]} />
        <Animated.View style={[styles.rail, styles.glowFill, { backgroundColor: colors.sapphire, boxShadow: `0 0 10px ${colors.sapphire}` }, fill]} />
        <Animated.View style={[styles.handle, { backgroundColor: colors.lensTop, borderColor: colors.sapphire }, knob]}><View style={styles.spec} /></Animated.View>
      </View>
    </GestureDetector>
  );
}

/** Glass stepper with a glowing number that rolls on change. */
export function GlassStepper({ value, min, max, step = 1, onChange, testID }: { value: number; min: number; max: number; step?: number; onChange: (v: number) => void; testID: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  const y = useSharedValue(0);
  const roll = (d: number) => { const v = Math.min(max, Math.max(min, value + d)); if (v === value) return; tapFeedback(); if (animate) y.set(withSequence(withTiming(d > 0 ? 10 : -10, { duration: 0 }), withSpring(0, SPRING))); onChange(v); };
  const num = useAnimatedStyle(() => ({ transform: [{ translateY: y.value }], opacity: 1 - Math.abs(y.value) / 14 }));
  const btn = (d: number, icon: "minus" | "plus") => <StepBtn testID={`${testID}-${icon}`} icon={icon} onPress={() => roll(d)} />;
  return (
    <View testID={testID} style={styles.stepper}>
      <LiquidMaterial radius={26} />
      {btn(-step, "minus")}
      <Animated.View style={[styles.stepNum, num]}><T testID={`${testID}-value`} variant="title" style={{ color: colors.inputText }}>{value}</T></Animated.View>
      {btn(step, "plus")}
    </View>
  );
}

function StepBtn({ testID, icon, onPress }: { testID: string; icon: "minus" | "plus"; onPress: () => void }) {
  const { colors } = useTheme();
  const fx = useLiquidPress(0.92);
  return (
    <Pressable testID={testID} accessibilityRole="button" accessibilityLabel={icon === "plus" ? "More" : "Less"} onPress={onPress} onPressIn={fx.onIn} onPressOut={fx.onOut}>
      <Animated.View style={[styles.stepBtn, { borderColor: colors.hairline }, fx.squish]}>
        <T variant="headline" tone="secondary">{icon === "plus" ? "+" : "−"}</T>
        <PressGlow style={fx.glow} radius={22} />
      </Animated.View>
    </Pressable>
  );
}

/** Glass search bar: frosted, slightly inset; the × springs in with text and clears with a fade. */
export function GlassSearch({ value, onChange, placeholder, testID }: { value: string; onChange: (v: string) => void; placeholder: string; testID: string }) {
  const { colors } = useTheme();
  const { animate } = useMotion();
  return (
    <View style={styles.search}>
      {/* The recessed Liquid Glass track on its own layer: the field holding text carries no shadow (REQ-651). */}
      <Track radius={22} />
      <Icon name="target" size={16} color={colors.iconMuted} />
      <TextInput allowFontScaling={false} testID={testID} value={value} onChangeText={onChange} placeholder={placeholder} placeholderTextColor={colors.textTertiary}
        style={[type.callout, styles.input, { color: colors.inputText }]} returnKeyType="search" autoCorrect={false} />
      {value ? (
        <Animated.View entering={animate ? FadeIn.springify().damping(14) : undefined} exiting={animate ? FadeOut.duration(200) : undefined}>
          <Pressable testID={`${testID}-clear`} accessibilityLabel="Clear search" hitSlop={10} onPress={() => onChange("")}><Icon name="close" size={16} color={colors.textSecondary} /></Pressable>
        </Animated.View>
      ) : null}
    </View>
  );
}

/** Tag chip: selected ones glow in the accent with ×, others show +; a spring scale on toggle. 36 pt high. */
export function TagChip({ label, on, onPress, testID }: { label: string; on: boolean; onPress: () => void; testID: string }) {
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const s = useSharedValue(1);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  const fx = useLiquidPress();
  return (
    <Pressable testID={testID} accessibilityRole="checkbox" accessibilityState={{ checked: on }} onPressIn={fx.onIn} onPressOut={fx.onOut} onPress={() => { tapFeedback(); if (animate) s.set(withSequence(withTiming(0.9, { duration: 0 }), withSpring(1, SPRING))); onPress(); }}>
      <Animated.View style={fx.squish}><Animated.View style={[styles.chip, on ? { borderColor: colors.sapphire, backgroundColor: colors.sapphireFill } : colors.name === "dark" ? { borderColor: colors.hairline, backgroundColor: colors.glassTop } : styles.clear, on && scheme === "dark" && { boxShadow: `0 0 10px ${colors.sapphireFill}` }, st]}>
        {on || colors.name === "dark" ? null : <LiquidMaterial radius={18} shadow={false} />}
        <T variant="label" numberOfLines={1} style={{ color: on ? colors.text : colors.textSecondary }}>{label}</T>
        <T variant="label" style={{ color: on ? colors.sapphire : colors.textTertiary }}>{on ? "×" : "+"}</T>
        {colors.name === "dark" ? null : <PressGlow style={fx.glow} radius={18} />}
      </Animated.View></Animated.View>
    </Pressable>
  );
}

/** Plan picker: glass cards in a row; the selected one lifts and scales slightly. */
export function PlanPicker<V extends string | number>({ options, value, onChange, testID }: { options: { value: V; title: string; sub: string }[]; value: V; onChange: (v: V) => void; testID: string }) {
  return <View testID={testID} style={styles.plans}>{options.map((o) => <Plan key={String(o.value)} o={o} on={o.value === value} onPress={() => onChange(o.value)} testID={`${testID}-${o.value}`} />)}</View>;
}
function Plan({ o, on, onPress, testID }: { o: { title: string; sub: string }; on: boolean; onPress: () => void; testID: string }) {
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const lift = useSharedValue(on ? 1 : 0);
  useEffect(() => { lift.value = animate ? withSpring(on ? 1 : 0, SPRING) : on ? 1 : 0; }, [on, animate, lift]);
  const st = useAnimatedStyle(() => ({ transform: [{ translateY: -4 * lift.value }, { scale: 1 + 0.04 * lift.value }] }));
  return (
    <Pressable testID={testID} accessibilityRole="radio" accessibilityState={{ selected: on, checked: on }} accessibilityLabel={`${o.title} ${o.sub}`} onPress={() => { tapFeedback(); onPress(); }} style={{ flex: 1 }}>
      <Animated.View style={[styles.plan, { borderColor: on ? colors.gold : colors.hairline, backgroundColor: on ? colors.goldFill : colors.glassTop }, on && scheme === "dark" && { boxShadow: `0 6px 16px ${colors.shadow}` }, st]}>
        <T variant="section" style={{ color: on ? colors.textLarge : colors.textSecondary }}>{o.title}</T>
        <T variant="caption" tone="tertiary">{o.sub}</T>
      </Animated.View>
    </Pressable>
  );
}

export const kitTiming = (animate: boolean, v: number, ms = 200) => (animate ? withTiming(v, { duration: ms }) : v);

const styles = StyleSheet.create({
  hit: { minHeight: 44, minWidth: 50, justifyContent: "center" },
  track: { width: 50, height: 30, borderRadius: 15, padding: 4 },
  knob: { width: 22, height: 22, borderRadius: 11 },
  tint: { borderRadius: 15 },
  spec: { position: "absolute", top: 4, left: 6, width: 6, height: 4, borderRadius: 3, backgroundColor: "rgba(255,255,255,0.9)" },
  slider: { height: 36, justifyContent: "center" },
  rail: { position: "absolute", left: 0, right: 0, height: 6, borderRadius: 3, borderWidth: StyleSheet.hairlineWidth },
  glowFill: { right: undefined, borderWidth: 0 },
  handle: { position: "absolute", left: 0, width: 22, height: 22, borderRadius: 11, borderWidth: 1.5 },
  stepper: { flexDirection: "row", alignItems: "center", borderRadius: 26, padding: 5, alignSelf: "flex-start" },
  stepBtn: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  stepNum: { minWidth: 64, alignItems: "center" },
  search: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 44, borderRadius: 22, paddingHorizontal: 15 },
  input: { position: "relative", flex: 1, paddingVertical: 10 },
  clear: { borderColor: "transparent" },
  chip: { height: 36, flexDirection: "row", alignItems: "center", gap: 6, borderRadius: 18, borderWidth: 1, paddingHorizontal: 14 },
  plans: { flexDirection: "row", gap: 10, paddingTop: 4 },
  plan: { borderRadius: 18, borderWidth: 1, paddingVertical: 12, alignItems: "center", gap: 2 },
});
