// Glass surface kit (pocket e): card, blurred surface (bar / sheet), pill, segmented control with a lens,
// round icon button and a press-scale wrapper. Cards never blur: cheap translucent fills, a top highlight,
// a hairline rim and a soft shadow. Live blur is used only by GlassSurface (tab bar, note sheet).
import { BlurView } from "expo-blur";
import * as Haptics from "expo-haptics";
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useRef, useState } from "react";
import { Platform, Pressable, PressableProps, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withSpring, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGradient, Rect, Stop } from "react-native-svg";

import { Icon, IconName } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { radius as R, useTheme } from "@/src/theme";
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

/** Bright 1 px gradient rim: strong at the top-left, fading to the bottom-right. Sized from layout. */
function GlassRim({ radius, blush }: { radius: number; blush?: boolean }) {
  const { colors, scheme } = useTheme();
  const [box, setBox] = useState<{ w: number; h: number } | null>(null);
  const id = `rim-${scheme}${blush ? "-blush" : ""}`;
  return (
    <View pointerEvents="none" style={StyleSheet.absoluteFill} onLayout={(e) => setBox({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height })}>
      {box ? (
        <Svg width={box.w} height={box.h}>
          <Defs>
            <SvgGradient id={id} x1="0" y1="0" x2="1" y2="1">
              <Stop offset="0" stopColor={colors.rimHi} />
              <Stop offset="0.45" stopColor={colors.rimLo} />
              <Stop offset="1" stopColor={blush ? colors.blush : colors.rimLo} stopOpacity={blush ? colors.blushRim : 1} />
            </SvgGradient>
          </Defs>
          <Rect x="0.5" y="0.5" width={Math.max(0, box.w - 1)} height={Math.max(0, box.h - 1)} rx={radius - 0.5} fill="none" stroke={`url(#${id})`} strokeWidth="1" />
        </Svg>
      ) : null}
    </View>
  );
}

/** Lucid glass card (Revision 3): see-through fill, frost (live blur on iOS / web; on Android the backdrop is already
 * blurred light), a glossy reflection band near the top, a soft inner shade at the bottom, a gradient rim and a wide
 * soft drop shadow. */
export function GlassCard({ children, style, radius = R.xl, testID, blush }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string; blush?: boolean }) {
  const { colors } = useTheme();
  const { blur } = useMotion();
  const live = blur && Platform.OS !== "android";
  return (
    <View testID={testID} style={[{ borderRadius: radius, boxShadow: `0 22px 44px -18px ${colors.dropShadow}, 0 2px 8px -2px ${colors.shadow}` }, style]}>
      <View style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden" }]} pointerEvents="none">
        {live ? <BlurView intensity={22} tint={colors.blurTint} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={[colors.glassTop, colors.glassBottom]} start={{ x: 0.1, y: 0 }} end={{ x: 0.9, y: 1 }} style={StyleSheet.absoluteFill} />
        {blush ? <LinearGradient colors={["transparent", hexA(colors.blush, colors.blushFill)]} start={{ x: 0.2, y: 0.1 }} end={{ x: 0.95, y: 1 }} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={[colors.glassGloss, "transparent"]} locations={[0, 1]} start={{ x: 0, y: 0 }} end={{ x: 0.15, y: 0.42 }} style={StyleSheet.absoluteFill} />
        <View style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: `inset 0 -14px 22px -14px ${colors.innerShade}, inset 0 1px 0 ${colors.innerLight}` }]} />
      </View>
      <GlassRim radius={radius} blush={blush} />
      {children}
    </View>
  );
}

/** Large glass surface with real blur (tab bar, sheets). Android and Smooth Mode get still glass. */
export function GlassSurface({ children, style, radius = R.pill, testID }: { children?: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string }) {
  const { colors } = useTheme();
  const { blur } = useMotion();
  const live = blur && Platform.OS !== "android";
  return (
    <View testID={testID} style={[{ borderRadius: radius, boxShadow: `0 12px 32px ${colors.shadow}` }, style]}>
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
    <View pointerEvents="none" style={[{ borderRadius: R.pill, boxShadow: `0 3px 10px ${colors.shadow}` }, style]}>
      <View style={[StyleSheet.absoluteFill, { borderRadius: R.pill, overflow: "hidden" }]}>
        <LinearGradient colors={[colors.lensTop, colors.lensBottom]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        <View style={[StyleSheet.absoluteFill, { borderRadius: R.pill, borderWidth: 1, borderColor: colors.lensRim, boxShadow: `inset 0 1px 0 ${colors.innerLight}` }]} />
      </View>
    </View>
  );
}

/** Slides a lens to `index` (glide, or jump under Reduce Motion). Returns the animated style. */
export function useLensSlide(index: number, step: number) {
  const { animate } = useMotion();
  const x = useSharedValue(index * step);
  const prevStep = useRef(step);
  useEffect(() => {
    const target = index * step;
    const firstLayout = prevStep.current !== step;
    prevStep.current = step;
    x.value = animate && !firstLayout ? withSpring(target, { damping: 24, stiffness: 280, mass: 0.8 }) : target;
  }, [index, step, animate, x]);
  return useAnimatedStyle(() => ({ transform: [{ translateX: x.value }] }));
}

type Option<V extends string> = { value: V; label: string; icon?: IconName; testID: string };

/** Glass segmented control with a lens on the selected option (ref 1's tab control). */
export function Segmented<V extends string>({ options, value, onChange, size = "md", testID, accessibilityLabel }: {
  options: Option<V>[]; value: V | null; onChange: (v: V) => void; size?: "sm" | "md"; testID?: string; accessibilityLabel?: string;
}) {
  const { colors } = useTheme();
  const [w, setW] = useState(0);
  const pad = 3;
  const h = size === "sm" ? 36 : 44;
  const step = w > 0 ? (w - pad * 2) / options.length : 0;
  const index = Math.max(0, options.findIndex((o) => o.value === value));
  const lensStyle = useLensSlide(index, step);
  return (
    <View
      testID={testID}
      accessibilityRole="tablist"
      accessibilityLabel={accessibilityLabel}
      onLayout={(e) => setW(e.nativeEvent.layout.width)}
      style={{ height: h, borderRadius: R.pill, padding: pad, flexDirection: "row", backgroundColor: colors.track, borderWidth: 1, borderColor: colors.hairline, boxShadow: `inset 0 1px 2px ${colors.shadow}` }}
    >
      {step > 0 && value !== null ? <Animated.View style={[{ position: "absolute", top: pad, left: pad, width: step, height: h - pad * 2 - 2 }, lensStyle]}><Lens style={StyleSheet.absoluteFill} /></Animated.View> : null}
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
    <View testID={testID} style={[{ flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "flex-start", paddingHorizontal: 14, paddingVertical: 7, minHeight: 34, maxWidth: "100%", borderRadius: R.pill, backgroundColor: colors.surfaceSecondary, borderWidth: 1, borderColor: colors.hairline, boxShadow: `inset 0 1px 0 ${colors.innerLight}` }, style]}>
      {children}
    </View>
  );
}
