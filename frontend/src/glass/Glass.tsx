// Glass surface kit (pocket e): card, blurred surface (bar / sheet), pill, segmented control with a lens,
// round icon button and a press-scale wrapper. Cards never blur: cheap translucent fills, a top highlight,
// a hairline rim and a soft shadow. Live blur is used only by GlassSurface (tab bar, note sheet).
import { BlurView } from "expo-blur";
import * as Haptics from "expo-haptics";
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useRef, useState } from "react";
import { Platform, Pressable, PressableProps, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { SharedValue, useAnimatedStyle, useSharedValue, withSequence, withSpring, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGradient, Rect, Stop } from "react-native-svg";

import { Icon, IconName } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { type Hue, pearl, radius as R, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const tapFeedback = () => { if (Platform.OS !== "web") void Haptics.selectionAsync().catch(() => {}); };

/** Pressable that settles to 0.98 on press (opacity only under Reduce Motion). */
export function PressScale({ children, style, onPressIn, onPressOut, ...rest }: PressableProps & { style?: StyleProp<ViewStyle>; children: React.ReactNode }) {
  const { animate } = useMotion();
  const s = useSharedValue(1);
  const a = useAnimatedStyle(() => ({ transform: [{ scale: s.value }], opacity: animate ? 1 : s.value < 1 ? 0.75 : 1 }));
  return (
    <Pressable
      {...rest}
      onPressIn={(e) => { s.set(animate ? withTiming(0.98, { duration: 90 }) : 0.97); onPressIn?.(e); }}
      onPressOut={(e) => { s.set(animate ? withSpring(1, { damping: 18, stiffness: 320 }) : 1); onPressOut?.(e); }}
    >
      <Animated.View style={[style, a]}>{children}</Animated.View>
    </Pressable>
  );
}

/** "#RRGGBB" + alpha → rgba() */
const hexA = (hex: string, a: number) => `rgba(${parseInt(hex.slice(1, 3), 16)},${parseInt(hex.slice(3, 5), 16)},${parseInt(hex.slice(5, 7), 16)},${a})`;

/** Bright 1 px gradient rim: strong at the top-left, fading to the bottom-right. Phase 27b (REQ-703): drawn at 100 % of a
 * box inset by half a pixel with the stroke spilling out by that half, which is the same picture as the old measured rect
 * but needs no layout pass; it still joins one frame after mount. */
function GlassRim({ radius, blush }: { radius: number; blush?: boolean }) {
  const { colors } = useTheme();
  const id = `rim-${colors.name}${blush ? "-blush" : ""}`;
  // Joins one frame after the card mounts (as the measured rim always did), so a screen's or list's mount frame stays light.
  const [on, setOn] = useState(false);
  useEffect(() => { const f = requestAnimationFrame(() => setOn(true)); return () => cancelAnimationFrame(f); }, []);
  if (!on) return null;
  return (
    <View pointerEvents="none" style={styles.rimBox}>
      <Svg width="100%" height="100%" style={styles.rimSvg}>
        <Defs>
          <SvgGradient id={id} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor={colors.rimHi} />
            <Stop offset="0.45" stopColor={colors.rimLo} />
            <Stop offset="1" stopColor={blush ? colors.blush : colors.rimLo} stopOpacity={blush ? colors.blushRim : 1} />
          </SvgGradient>
        </Defs>
        <Rect x="0" y="0" width="100%" height="100%" rx={radius - 0.5} fill="none" stroke={`url(#${id})`} strokeWidth="1" />
      </Svg>
    </View>
  );
}

/** The drop shadow on its own empty under-layer (REQ-651). A shadow or Android elevation on a translucent view that holds
 * text is drawn behind that text too (the owner's "shadow on Physics, Chemistry"), so text containers never carry one. */
export function Under({ radius, shadow }: { radius: number; shadow: string }) {
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: shadow }]} />;
}

/** Lucid glass card (Revision 3): see-through fill, frost (live blur on iOS / web; on Android the backdrop is already
 * blurred light), a glossy reflection band near the top, a soft inner shade at the bottom, a gradient rim and a wide
 * soft drop shadow. */
export function GlassCard({ children, style, radius = R.xl, testID, blush, tint }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string; blush?: boolean; tint?: Hue }) {
  const { colors, scheme } = useTheme();
  const { blur } = useMotion();
  const live = blur && Platform.OS !== "android";
  return (
    <View testID={testID} style={[{ borderRadius: radius }, style]}>
      <Under radius={radius} shadow={`0 22px 44px -18px ${colors.dropShadow}, 0 2px 8px -2px ${colors.shadow}`} />
      <View style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden" }]} pointerEvents="none">
        {live ? <BlurView intensity={22} tint={colors.blurTint} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={[colors.glassTop, colors.glassBottom]} start={{ x: 0.1, y: 0 }} end={{ x: 0.9, y: 1 }} style={StyleSheet.absoluteFill} />
        {blush ? <LinearGradient colors={["transparent", hexA(colors.blush, colors.blushFill)]} start={{ x: 0.2, y: 0.1 }} end={{ x: 0.95, y: 1 }} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={[colors.glassGloss, "transparent"]} locations={[0, 1]} start={{ x: 0, y: 0 }} end={{ x: 0.15, y: 0.42 }} style={StyleSheet.absoluteFill} />
        <View testID={tint ? "glass-tint" : undefined} style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: `inset 0 -14px 22px -14px ${colors.innerShade}, inset 0 1px 0 ${colors.innerLight}` },
          tint ? tintStyle(tint, scheme === "light", `inset 0 -14px 22px -14px ${colors.innerShade}, inset 0 1px 0 ${colors.innerLight}`) : null]} />
      </View>
      <GlassRim radius={radius} blush={blush} />
      {children}
    </View>
  );
}

/** Phase 34c: a whisper of colour inside the glass, on the card's own inner-light layer (no extra view): a faint wash
 *  of the hue from the top-left corner, the luminous hairline rim of the hue, a gentle inner glow of it and a pearl
 *  sheen (white, then a blush) along the top edge. Only on surfaces given a `tint`. */
function tintStyle(tint: Hue, light: boolean, base: string): ViewStyle {
  const a = (v: number) => tint.wash.replace(/[\d.]+\)$/, `${v})`);
  const p = light ? pearl.light : pearl.dark;
  const wash = `linear-gradient(135deg, ${tint.wash} 0%, rgba(255,255,255,0) 85%)`;
  return {
    borderWidth: 1, borderColor: a(light ? 0.28 : 0.24),
    boxShadow: `${base}, inset 0 0 18px -8px ${a(0.35)}, inset 0 1px 0 ${p.top}, inset 0 2.5px 2px -1px ${p.blush}`,
    ...((Platform.OS === "web" ? { backgroundImage: wash } : { experimental_backgroundImage: wash }) as ViewStyle),
  };
}

/** Large glass surface with real blur (tab bar, sheets). Android and Smooth Mode get still glass. */
export function GlassSurface({ children, style, radius = R.pill, testID }: { children?: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string }) {
  const { colors } = useTheme();
  const { blur } = useMotion();
  const live = blur && Platform.OS !== "android";
  return (
    <View testID={testID} style={[{ borderRadius: radius }, style]}>
      <Under radius={radius} shadow={`0 12px 32px ${colors.shadow}`} />
      <View style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden" }]} pointerEvents="none">
        {live ? <BlurView intensity={40} tint={colors.blurTint} style={StyleSheet.absoluteFill} /> : null}
        <View style={[StyleSheet.absoluteFill, { backgroundColor: live ? colors.barFill : colors.barFillStill }]} />
        <LinearGradient colors={[colors.glassHighlight, "transparent"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.6 }} style={StyleSheet.absoluteFill} />
        <View style={[StyleSheet.absoluteFill, { borderRadius: radius, borderWidth: 1, borderColor: colors.rim, boxShadow: `inset 0 1px 0 ${colors.innerLight}` }]} />
      </View>
      {children}
    </View>
  );
}

/** The lens: a brighter glass capsule that sits over the selected item. */
export function Lens({ style }: { style?: StyleProp<ViewStyle> }) {
  const { colors } = useTheme();
  return (
    <View pointerEvents="none" style={[{ borderRadius: R.pill }, style]}>
      <Under radius={R.pill} shadow={`0 3px 10px ${colors.shadow}`} />
      <View style={[StyleSheet.absoluteFill, { borderRadius: R.pill, overflow: "hidden" }]}>
        <LinearGradient colors={[colors.lensTop, colors.lensBottom]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        <View style={[StyleSheet.absoluteFill, { borderRadius: R.pill, borderWidth: 1, borderColor: colors.lensRim, boxShadow: `inset 0 1px 0 ${colors.innerLight}` }]} />
      </View>
    </View>
  );
}

/** Slides a lens to `index` (glide, or jump under Reduce Motion). Returns the animated style. */
export function useLensSlide(index: number, step: number, pop?: SharedValue<number>) {
  const { animate } = useMotion();
  const x = useSharedValue(index * step);
  const prevStep = useRef(step);
  useEffect(() => {
    const target = index * step;
    const firstLayout = prevStep.current !== step;
    prevStep.current = step;
    x.value = animate && !firstLayout ? withSpring(target, { damping: 24, stiffness: 280, mass: 0.8 }) : target;
  }, [index, step, animate, x]);
  return useAnimatedStyle(() => {
    const p = pop ? pop.value : 1;
    return { transform: [{ translateX: x.value }, { scaleX: 2 - p }, { scaleY: p }] };
  });
}

type Option<V extends string> = { value: V; label: string; icon?: IconName; testID: string };

/** Glass segmented control with a lens on the selected option (ref 1's tab control). */
export function Segmented<V extends string>({ options, value, onChange, size = "md", testID, accessibilityLabel, accent }: {
  options: Option<V>[]; value: V | null; onChange: (v: V) => void; size?: "sm" | "md"; testID?: string; accessibilityLabel?: string; accent?: string;
}) {
  const { colors } = useTheme();
  const [w, setW] = useState(0);
  const pad = 3;
  const h = size === "sm" ? 36 : 44;
  const step = w > 0 ? (w - pad * 2) / options.length : 0;
  const index = Math.max(0, options.findIndex((o) => o.value === value));
  // Phase 27b (n2): the raised pill glides to the tapped segment with a small pop; still under Reduce Motion / Smooth Mode.
  const { animate, smoothLevel } = useMotion();
  const pop = useSharedValue(1);
  const last = useRef(index);
  useEffect(() => {
    if (last.current === index) return;
    last.current = index;
    if (animate && smoothLevel === 0) pop.value = withSequence(withTiming(0.94, { duration: 90 }), withSpring(1, { damping: 12, stiffness: 320, mass: 0.6 }));
  }, [index, animate, smoothLevel, pop]);
  const lensStyle = useLensSlide(index, step, pop);
  return (
    <View
      testID={testID}
      accessibilityRole="tablist"
      accessibilityLabel={accessibilityLabel}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
      style={{ height: h, borderRadius: R.pill, padding: pad, flexDirection: "row", backgroundColor: colors.track, borderWidth: 1, borderColor: colors.hairline }}
    >
      <Under radius={R.pill} shadow={`inset 0 1px 2px ${colors.shadow}`} />
      {step > 0 && value !== null ? <Animated.View style={[{ position: "absolute", top: pad, left: pad, width: step, height: h - pad * 2 - 2 }, lensStyle]}><Lens style={StyleSheet.absoluteFill} />{accent ? <View testID={testID ? `${testID}-accent` : undefined} pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: R.pill, borderWidth: 1, borderColor: accent }]} /> : null}</Animated.View> : null}
      {options.map((o) => {
        const on = o.value === value;
        return (
          <Pressable
            key={o.value}
            testID={o.testID}
            accessibilityRole="tab"
            accessibilityState={{ selected: on }}
            aria-selected={on}
            onPress={() => { if (!on) { tapFeedback(); onChange(o.value); } }}
            style={{ flex: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, paddingHorizontal: size === "sm" ? 10 : 8, ...(size === "sm" ? { marginVertical: -8, paddingVertical: 8 } : null) }}
          >
            {o.icon ? <Icon name={o.icon} size={16} color={on ? colors.onSurface : colors.iconMuted} /> : null}
            <T variant={size === "sm" ? "caption" : "label"} tone={on ? "primary" : "secondary"} style={size === "sm" ? { fontSize: 13, letterSpacing: 0.3 } : undefined}>{o.label}</T>
          </Pressable>
        );
      })}
    </View>
  );
}

/** Round glass icon button: a 38–40pt circle inside a 44pt touch area. */
export function RoundButton({ icon, onPress, testID, accessibilityLabel, size = 40 }: { icon: IconName; onPress: () => void; testID: string; accessibilityLabel: string; size?: number }) {
  const { colors } = useTheme();
  return (
    <View style={{ margin: -(44 - size) / 2 }}>
      <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={accessibilityLabel} onPress={onPress} style={{ padding: (44 - size) / 2 }}>
        <View style={{ width: size, height: size, borderRadius: size / 2, alignItems: "center", justifyContent: "center", backgroundColor: colors.surfaceTertiary, borderWidth: 1, borderColor: colors.hairline, boxShadow: `inset 0 1px 0 ${colors.innerLight}, 0 4px 12px ${colors.shadow}` }}>
          <Icon name={icon} size={19} color={colors.onSurface} />
        </View>
      </PressScale>
    </View>
  );
}

/** Small quiet glass pill (notes, tags). */
export function GlassPill({ children, style, testID }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; testID?: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={[{ flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "flex-start", paddingHorizontal: 14, paddingVertical: 7, minHeight: 34, maxWidth: "100%", borderRadius: R.pill, backgroundColor: colors.surfaceSecondary, borderWidth: 1, borderColor: colors.hairline }, style]}>
      <Under radius={R.pill} shadow={`inset 0 1px 0 ${colors.innerLight}`} />
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  rimBox: { position: "absolute", left: 0.5, top: 0.5, right: 0.5, bottom: 0.5 },
  rimSvg: { overflow: "visible" },
});
