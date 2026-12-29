// Glass surface kit (pocket e): card, blurred surface (bar / sheet), pill, segmented control with a lens,
// round icon button and a press-scale wrapper. Cards never blur: cheap translucent fills, a top highlight,
// a hairline rim and a soft shadow. Live blur is used only by GlassSurface (tab bar, note sheet).
import * as Haptics from "expo-haptics";
import { LinearGradient } from "@/src/kit/Gradient";
import { createContext, memo, useContext, useEffect, useRef, useState } from "react";
import { Platform, Pressable, PressableProps, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, SharedValue, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient as SvgGradient, Rect, Stop } from "react-native-svg";

import { Icon, IconName } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { type Hue, liquidOf, liquidRadius, pearl, radius as R, useTheme } from "@/src/theme";
import { DomeLens, DropletLens, LiquidMaterial, PressGlow, SpecArc, Specular, Sweep, useDroplet, useLiquidFlags, useLiquidPress } from "@/src/glass/liquid";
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
// Phase 63a: cards are content (REQ-6309): no live blur inside lists (Q-6301), the same lucid fill plus the Liquid Glass
// specular top edge; Reduce Transparency puts a solid surface under the fill.
export function GlassCard({ children, style, radius = R.xl, testID, blush, tint }: { children: React.ReactNode; style?: StyleProp<ViewStyle>; radius?: number; testID?: string; blush?: boolean; tint?: Hue }) {
  const { colors, scheme } = useTheme();
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  return (
    <View testID={testID} style={[{ borderRadius: radius }, style]}>
      <Under radius={radius} shadow={`0 22px 44px -18px ${colors.dropShadow}, 0 2px 8px -2px ${colors.shadow}`} />
      <View style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden" }]} pointerEvents="none">
        {solid ? <View style={[StyleSheet.absoluteFill, { backgroundColor: liquidOf(colors).solid }]} /> : null}
        {/* Phase 63a-WOW: clear-glass refraction band and a bright top arc (no live blur in rows) */}
        {solid ? null : <LinearGradient colors={["rgba(255,255,255,0)", liquidOf(colors).sheen, "rgba(255,255,255,0)"]} locations={[0.28, 0.44, 0.6]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}
        {solid ? null : <SpecArc radius={radius} color={liquidOf(colors).rimIn} width={1.4} inset={4} />}
        <LinearGradient colors={[colors.glassTop, colors.glassBottom]} start={{ x: 0.1, y: 0 }} end={{ x: 0.9, y: 1 }} style={StyleSheet.absoluteFill} />
        {blush ? <LinearGradient colors={["transparent", hexA(colors.blush, colors.blushFill)]} start={{ x: 0.2, y: 0.1 }} end={{ x: 0.95, y: 1 }} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={[colors.glassGloss, "transparent"]} locations={[0, 1]} start={{ x: 0, y: 0 }} end={{ x: 0.15, y: 0.42 }} style={StyleSheet.absoluteFill} />
        <View testID={tint ? "glass-tint" : undefined} style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: `inset 0 -14px 22px -14px ${colors.innerShade}, inset 0 1px 0 ${colors.innerLight}` },
          tint ? tintStyle(tint, scheme === "light", `inset 0 -14px 22px -14px ${colors.innerShade}, inset 0 1px 0 ${colors.innerLight}`) : null]} />
        <Specular color={liquidOf(colors).spec} inset="12%" />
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
export const Track = memo(function Track({ radius, segments }: { radius: number; segments?: number }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const light = colors.name === "light";
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  // Phase 63e (owner's tab reference): a raised frosted glass bar made of glass segments: a lighter top face, a darker
  // bottom bevel, a bright top-edge line, a dark hairline outline and thin bright seams between the segments
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, overflow: "hidden", backgroundColor: solid ? t.solid : light ? "rgba(255,255,255,0.62)" : "rgba(190,205,255,0.13)", borderWidth: 1, borderColor: light ? "rgba(30,50,110,0.22)" : "rgba(0,0,0,0.55)",
    boxShadow: light ? "inset 0 1px 0 #FFFFFF, inset 0 -2px 0 rgba(30,50,110,0.12), 0 2px 8px -2px rgba(30,50,110,0.18)" : "inset 0 1px 0 rgba(255,255,255,0.42), inset 0 -2px 0 rgba(0,0,0,0.32), 0 3px 10px -3px rgba(0,0,0,0.45)" }]}>
    {solid ? null : <LinearGradient colors={[light ? "rgba(255,255,255,0.7)" : "rgba(255,255,255,0.14)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.55 }} style={StyleSheet.absoluteFill} />}
    {solid || !segments ? null : Array.from({ length: segments - 1 }, (_, i) => <View key={i} style={[styles.seam, { left: `${((i + 1) / segments) * 100}%`, backgroundColor: light ? "rgba(255,255,255,1)" : "rgba(230,238,255,0.32)", boxShadow: light ? "1px 0 0 rgba(30,50,110,0.12)" : "1px 0 0 rgba(0,0,0,0.35)" }]} />)}
    {solid ? null : <SpecArc radius={radius} color={light ? "#FFFFFF" : "rgba(235,242,255,0.7)"} width={1.2} inset={3} />}
    {solid ? null : <Sweep delay={350} />}
  </View>;
});

function SegOption<V extends string>({ o, on, size, radius, ink, glow, onPick, iconOn, iconOff }: { o: Option<V>; on: boolean; size: "sm" | "md"; radius: number; ink: string; glow: string; onPick: () => void; iconOn: string; iconOff: string }) {
  const fx = useLiquidPress();
  const { scheme } = useTheme();
  // refraction: the label under the lens brightens (navy / dark: white with a soft glow; light: no text shadow, REQ-651)
  const lit = on && scheme !== "light" ? { color: ink, textShadowColor: glow, textShadowRadius: 8, textShadowOffset: { width: 0, height: 0 } } : null;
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
          {colors.name === "dark" ? <View style={[StyleSheet.absoluteFill, { borderRadius: size / 2, backgroundColor: colors.surfaceTertiary, borderWidth: 1, borderColor: colors.hairline, boxShadow: `inset 0 1px 0 ${colors.innerLight}, 0 4px 12px ${colors.shadow}` }]} />
            : <LiquidMaterial radius={size / 2} />}
          <Icon name={icon} size={19} color={colors.onSurface} />
          {colors.name === "dark" ? null : <PressGlow style={fx.glow} radius={size / 2} />}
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
  seam: { position: "absolute", top: "22%", bottom: "22%", width: 1 },
  rimBox: { position: "absolute", left: 0.5, top: 0.5, right: 0.5, bottom: 0.5 },
  rimSvg: { overflow: "visible" },
});
