// Glass surface kit (pocket e): card, blurred surface (bar / sheet), pill, segmented control with a lens,
// round icon button and a press-scale wrapper. Cards never blur: cheap translucent fills, a top highlight,
// a hairline rim and a soft shadow. Live blur is used only by GlassSurface (tab bar, note sheet).
import * as Haptics from "expo-haptics";
import { createContext, memo, useContext, useEffect, useRef, useState } from "react";
import { Platform, Pressable, PressableProps, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, SharedValue, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { Icon, IconName } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { type Hue, liquidOf, liquidRadius, radius as R, useTheme } from "@/src/theme";
import { DomeLens, DropletLens, LiquidMaterial, PressGlow, useDroplet, useLiquidFlags, useLiquidPress } from "@/src/glass/liquid";
import { T } from "@/src/type/Text";

/** true inside the story viewers (/stories/*, /chapter-stories/*): their presses keep the old 0.98 settle, no glass glow */
export const PressClassic = createContext(false);

export const tapFeedback = () => { if (Platform.OS !== "web") void Haptics.selectionAsync().catch(() => {}); };

/** Pressable with the Liquid Glass press response (Phase 63a): a gentle squish and, on rounded glass, a glow under the
 *  finger, then a spring back (a dim fade only under Reduce Motion). */
export function PressScale({ children, style, onPressIn, onPressOut, ...rest }: PressableProps & { style?: StyleProp<ViewStyle>; children: React.ReactNode }) {
  // Rank and Rapid Fire keep JEELIVE's fixed look (classic dark palette) and the story viewers stay as built (out of
  // 63a's scope): their old 0.98 settle, no glass glow
  // Phase 106: the story viewers say so through PressClassic (was usePathname() here: every route change re-rendered all
  // ~140 PressScales in every mounted screen, part of each navigation's long task)
  const inViewer = useContext(PressClassic);
  const classic = useTheme().colors.name === "dark" || inViewer;
  const fx = useLiquidPress(classic ? 0.98 : 0.97);
  const r = classic ? undefined : StyleSheet.flatten(style)?.borderRadius;
  return (
    <Pressable
      {...rest}
      onPressIn={(e) => { fx.onIn(e); onPressIn?.(e); }}
      onPressOut={(e) => { fx.onOut(); onPressOut?.(e); }}
    >
      <Animated.View style={[style, fx.squish]}>{children}{typeof r === "number" ? <PressGlow style={fx.glow} radius={r} /> : null}</Animated.View>
    </Pressable>
  );
}

/** The drop shadow on its own empty under-layer (REQ-651). A shadow or Android elevation on a translucent view that holds
 * text is drawn behind that text too (the owner's "shadow on Physics, Chemistry"), so text containers never carry one. */
export function Under({ radius, shadow }: { radius: number; shadow: string }) {
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: shadow }]} />;
}

/** Phase 141 (REQ-14102): the clean glass card. The card itself carries the translucent fill and ONE hairline rim; ONE
 *  soft shadow sits on its own empty under-layer (REQ-651: a shadow never on a view that holds text). No sheen, glow,
 *  inner highlight, coloured tint or gradient rim. `blush` and `tint` are accepted and ignored (no coloured tints).
 *  Reduce Transparency: an opaque fill. */
export function GlassCard({ children, style, radius = R.xl, testID }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string; blush?: boolean; tint?: Hue }) {
  const { colors } = useTheme();
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  return (
    <View testID={testID} style={[{ borderRadius: radius, borderWidth: 1, borderColor: colors.rim, backgroundColor: solid ? liquidOf(colors).solid : colors.glassTop }, style]}>
      <Under radius={radius} shadow={`0 10px 28px -14px ${colors.dropShadow}`} />
      {children}
    </View>
  );
}

/** Large Liquid Glass surface with real blur (tab bar, sheets, toasts): the shared material (Phase 63a). `busy`: it
 *  floats over scrolling content, so the tint and shadow are denser (REQ-6313). */
export function GlassSurface({ children, style, radius = R.pill, testID, busy, kind = "bar", sweep }: { children?: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string; busy?: boolean; kind?: "bar" | "sheet"; sweep?: boolean }) {
  return (
    <View testID={testID} style={[{ borderRadius: radius }, style]}>
      <LiquidMaterial radius={radius} live busy={busy} kind={kind} sweep={sweep} />
      {children}
    </View>
  );
}

/** The lens: the water-droplet capsule over the selected item (Phase 63a). */
export function Lens({ style }: { style?: StyleProp<ViewStyle> }) {
  return <DropletLens style={style} />;
}

/** Slides a lens to `index` (glide, or jump under Reduce Motion). Returns the animated style. Kept for older callers;
 *  the droplet stretch is useDroplet. */
export function useLensSlide(index: number, step: number, pop?: SharedValue<number>) {
  const { animate } = useMotion();
  const x = useSharedValue(index * step);
  const prevStep = useRef(step);
  useEffect(() => {
    const target = index * step;
    const firstLayout = prevStep.current !== step;
    prevStep.current = step;
    x.value = animate && !firstLayout ? withTiming(target, { duration: 150, easing: Easing.out(Easing.cubic) }) : target; // P133b: <= 150 ms
  }, [index, step, animate, x]);
  return useAnimatedStyle(() => {
    const p = pop ? pop.value : 1;
    return { transform: [{ translateX: x.value }, { scaleX: 2 - p }, { scaleY: p }] };
  });
}

type Option<V extends string> = { value: V; label: string; icon?: IconName; testID: string };

/** Liquid Glass segmented control: a clear-glass track and a water-droplet lens that slides to the selected option
 *  with a liquid stretch-and-settle; the label under the lens brightens (REQ-6306). */
export function Segmented<V extends string>({ options, value, onChange, size = "md", testID, accessibilityLabel, accent }: {
  options: Option<V>[]; value: V | null; onChange: (v: V) => void; size?: "sm" | "md"; testID?: string; accessibilityLabel?: string; accent?: string;
}) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const [w, setW] = useState(0);
  const pad = 3;
  const h = size === "sm" ? 36 : 44;
  const step = w > 0 ? (w - pad * 2) / options.length : 0;
  const index = Math.max(0, options.findIndex((o) => o.value === value));
  const lensStyle = useDroplet(index, step);
  return (
    <View
      testID={testID}
      accessibilityRole="tablist"
      accessibilityLabel={accessibilityLabel}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
      style={{ height: h, borderRadius: R.pill, padding: pad, flexDirection: "row" }}
    >
      <Track radius={h / 2} segments={options.length} />
      {/* the dome bulges a little above and below the track */}
      {step > 0 && value !== null ? <Animated.View testID={testID ? `${testID}-lens` : undefined} style={[{ position: "absolute", top: -5, left: pad, width: step, height: h + 10 }, lensStyle]}>
        <DomeLens style={StyleSheet.absoluteFill} />
        {accent ? <View testID={testID ? `${testID}-accent` : undefined} pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: R.pill, borderWidth: 1, borderColor: accent }]} /> : null}
      </Animated.View> : null}
      {options.map((o) => (
        <SegOption key={o.value} o={o} on={o.value === value} size={size} radius={(h - pad * 2) / 2} ink={t.lensInk} glow={t.lensGlow} onPick={() => onChange(o.value)} iconOn={colors.onSurface} iconOff={colors.iconMuted} />
      ))}
    </View>
  );
}

/** The recessed clear-glass track of a segmented control or switch. */
export const Track = memo(function Track({ radius }: { radius: number; segments?: number }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  // Phase 141: a plain recessed track: one fill and one hairline rim (no bevel, seams, arc or sweep)
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, backgroundColor: solid ? t.solid : t.track, borderWidth: 1, borderColor: t.trackRim }]} />;
});

function SegOption<V extends string>({ o, on, size, radius, ink, glow, onPick, iconOn, iconOff }: { o: Option<V>; on: boolean; size: "sm" | "md"; radius: number; ink: string; glow: string; onPick: () => void; iconOn: string; iconOff: string }) {
  const fx = useLiquidPress();
  const { scheme } = useTheme();
  // refraction: the label under the lens brightens (navy / dark: white with a soft glow; light: no text shadow, REQ-651)
  const lit = on && scheme !== "light" ? { color: ink } : null; // Phase 141: no glow under the label
  void glow;
  return (
    <Pressable
      testID={o.testID}
      hitSlop={{ top: 4, bottom: 4 }} // Phase 109 (REQ-10911): 38-pt option, 44-pt touch target (the track is 44)
      accessibilityRole="tab"
      accessibilityState={{ selected: on }}
      aria-selected={on}
      onPressIn={fx.onIn}
      onPressOut={fx.onOut}
      onPress={() => { if (!on) { tapFeedback(); onPick(); } }}
      style={{ flex: 1, ...(size === "sm" ? { marginVertical: -8, paddingVertical: 8 } : null) }}
    >
      <Animated.View style={[{ flex: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, paddingHorizontal: size === "sm" ? 10 : 8, borderRadius: radius }, fx.squish]}>
        {/* the droplet magnifies what sits under it */}
        <View style={[styles.under, on && styles.magnify]}>
          {o.icon ? <Icon name={o.icon} size={16} color={on ? iconOn : iconOff} /> : null}
          <T variant={size === "sm" ? "caption" : "label"} tone={on ? "primary" : "secondary"} style={[size === "sm" ? { fontSize: 13, letterSpacing: 0.3 } : undefined, lit]}>{o.label}</T>
        </View>
        <PressGlow style={fx.glow} radius={radius} />
      </Animated.View>
    </Pressable>
  );
}

/** Round Liquid Glass icon button: a 38–40pt droplet inside a 44pt touch area. */
export function RoundButton({ icon, onPress, testID, accessibilityLabel, size = 40 }: { icon: IconName; onPress: () => void; testID: string; accessibilityLabel: string; size?: number }) {
  const { colors } = useTheme();
  const fx = useLiquidPress();
  return (
    <View style={{ margin: -(44 - size) / 2 }}>
      <Pressable testID={testID} accessibilityRole="button" accessibilityLabel={accessibilityLabel} onPress={onPress} onPressIn={fx.onIn} onPressOut={fx.onOut} style={{ padding: (44 - size) / 2 }}>
        <Animated.View style={[{ width: size, height: size, borderRadius: size / 2, alignItems: "center", justifyContent: "center" }, fx.squish]}>
          <LiquidMaterial radius={size / 2} />
          <Icon name={icon} size={19} color={colors.onSurface} />
        </Animated.View>
      </Pressable>
    </View>
  );
}

/** Small quiet Liquid Glass pill (notes, tags). */
export function GlassPill({ children, style, testID }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; testID?: string }) {
  return (
    <View testID={testID} style={[{ flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "flex-start", paddingHorizontal: 14, paddingVertical: 7, minHeight: 34, maxWidth: "100%", borderRadius: liquidRadius.control }, style]}>
      <LiquidMaterial radius={liquidRadius.control} shadow={false} />
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  under: { flexDirection: "row", alignItems: "center", gap: 6 },
  magnify: { transform: [{ scale: 1.1 }] },
});
