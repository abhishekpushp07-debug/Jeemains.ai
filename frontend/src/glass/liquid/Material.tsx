// Phase 63a (REQ-6301..6305): the one Liquid Glass material. Every glass primitive draws it under its content:
//   backdrop  iOS 26+ native GlassView · older iOS expo-blur · Android 12+ expo-blur (SDK 31 blur of the focused tab
//             screen, see LiquidTarget) · web CSS backdrop-filter blur + saturate. Only `live` surfaces (bars, sheets)
//             blur; controls inside a screen stay code-drawn (Q-6301).
//   gloss     a fill tint, a top sheen, a bottom caustic, a 1 px light inner rim, the specular top-edge line, a darker
//             outer hairline and a soft drop shadow, so it reads as a water droplet on every platform.
//   fallback  no blur → a translucent tint with the same gloss (never opaque grey); Reduce Transparency → solid tint.
// Nothing here ever sets opacity on a GlassView or its parents.
import { BlurTargetView, BlurView } from "expo-blur";
import { GlassView } from "expo-glass-effect";
import { LinearGradient } from "@/src/kit/Gradient";
import { useIsFocused } from "expo-router";
import { type ComponentRef, createContext, memo, type ReactNode, type RefObject, useContext, useEffect, useMemo, useRef, useState } from "react";
import { Platform, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";
import { liquidBlur, liquidOf, useTheme } from "@/src/theme";
import { CAN_BLUR, NATIVE_GLASS, useLiquidFlags } from "./flags";

export type LiquidMode = "native" | "blur" | "tint" | "solid";
export type LiquidKind = "bar" | "sheet" | "control";

// ---- Android blur target: the focused tab screen is what the floating bar blurs ----
type Target = RefObject<ComponentRef<typeof View> | null>;
const TargetCtx = createContext<{ target: Target | null; setTarget: (r: Target) => void } | null>(null);
export function LiquidTargetProvider({ children }: { children: ReactNode }) {
  const [target, setTarget] = useState<Target | null>(null);
  const v = useMemo(() => ({ target, setTarget }), [target]);
  return <TargetCtx.Provider value={v}>{children}</TargetCtx.Provider>;
}
/** Wraps a tab screen (navigator screenLayout). Android: a BlurTargetView the bar's blur reads; elsewhere: nothing. */
export function LiquidTarget({ children }: { children: ReactNode }) {
  const ctx = useContext(TargetCtx);
  const ref = useRef<ComponentRef<typeof View>>(null);
  const focused = useIsFocused();
  const setTarget = ctx?.setTarget;
  useEffect(() => { if (focused && Platform.OS === "android") setTarget?.(ref); }, [focused, setTarget]);
  if (Platform.OS !== "android" || !CAN_BLUR) return <>{children}</>; // Phase 106: no live blur on Android, so no blur target either
  return <BlurTargetView ref={ref} style={styles.flex}>{children}</BlurTargetView>;
}

/** Which material this surface can draw right now. */
export function useLiquidMode(live: boolean): LiquidMode {
  const { reduceTransparency, dev } = useLiquidFlags();
  const { blur } = useMotion(); // Smooth Mode drops live blur first
  const ctx = useContext(TargetCtx);
  if (reduceTransparency || dev === "solid") return "solid";
  if (!live || !blur || dev === "noblur" || !CAN_BLUR) return "tint";
  if (NATIVE_GLASS) return "native";
  if (Platform.OS === "android" && !ctx?.target) return "tint";
  return "blur";
}

const webBlur = (px: number) => ({ backdropFilter: `blur(${px}px) saturate(${liquidBlur.saturate})`, WebkitBackdropFilter: `blur(${px}px) saturate(${liquidBlur.saturate})` }) as ViewStyle;

/** The specular top-edge line: a thin bright gradient that fades out towards both ends. */
export const Specular = memo(function Specular({ color, inset = "14%" }: { color: string; inset?: `${number}%` }) {
  return <LinearGradient pointerEvents="none" colors={["transparent", color, color, "transparent"]} locations={[0, 0.3, 0.7, 1]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }}
    style={[styles.spec, { left: inset, right: inset }]} />;
});

/** The thick curved specular arc that follows the top of the shape (a top-only border on the rounded box). */
export const SpecArc = memo(function SpecArc({ radius, color, width = 1.8, inset = 0 }: { radius: number; color: string; width?: number; inset?: number }) {
  return <View pointerEvents="none" style={[styles.arc, { left: inset, right: inset, borderTopLeftRadius: radius, borderTopRightRadius: radius, borderTopWidth: width, borderTopColor: color }]} />;
});

/** One diagonal light sweep across a glass surface when it first appears (750 ms; none under Reduce Motion /
 *  Reduce Transparency / Smooth Mode level 2). */
export const Sweep = memo(function Sweep({ delay = 250 }: { delay?: number }) {
  const { animate, decor } = useMotion();
  const { reduceTransparency, dev } = useLiquidFlags();
  const [w, setW] = useState(0);
  const p = useSharedValue(0);
  const on = animate && decor && !reduceTransparency && dev !== "solid";
  useEffect(() => { if (on && w > 0) p.set(withDelay(delay, withTiming(1, { duration: 750, easing: Easing.inOut(Easing.cubic) }))); }, [on, w, delay, p]);
  const st = useAnimatedStyle(() => ({ opacity: p.get() > 0 && p.get() < 1 ? 1 : 0, transform: [{ translateX: -w * 0.6 + p.get() * w * 1.9 }, { rotate: "18deg" }] }), [w]);
  if (!on) return null;
  return (
    <View pointerEvents="none" style={StyleSheet.absoluteFill} onLayout={(e) => setW(e.nativeEvent.layout.width)}>
      <Animated.View style={[styles.sweep, st]}>
        <LinearGradient colors={["rgba(255,255,255,0)", "rgba(255,255,255,0.32)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} />
      </Animated.View>
    </View>
  );
});

/** Phase 63c: the droplet gloss alone, laid over an existing coloured or glass surface (buttons, chips, panels): a top
 *  sheen, a top-left caustic, the refraction band, the top arc and specular line, a bottom caustic. Clipped to the
 *  shape; pointer events pass through. Nothing under Reduce Transparency (the surface stays solid). */
export const GlossOverlay = memo(function GlossOverlay({ radius, strong }: { radius: number; strong?: boolean }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  if (reduceTransparency || dev === "solid") return null;
  const a = strong ? 0.34 : 0.2;
  return (
    <View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius }, styles.clip]}>
      <LinearGradient colors={[`rgba(255,255,255,${a})`, "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.55 }} style={StyleSheet.absoluteFill} />
      <LinearGradient colors={["rgba(255,255,255,0)", `rgba(255,255,255,${a * 0.45})`, "rgba(255,255,255,0)"]} locations={[0.3, 0.46, 0.62]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      <LinearGradient colors={["rgba(255,255,255,0)", `rgba(255,255,255,${a * 0.6})`]} start={{ x: 0, y: 0.65 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
      <SpecArc radius={radius} color={strong ? "rgba(255,255,255,0.75)" : t.rimIn} width={strong ? 1.6 : 1.2} inset={Math.min(radius * 0.25, 8)} />
      <Specular color={strong ? "rgba(255,255,255,0.9)" : t.spec} />
    </View>
  );
});

type Props = { radius: number; live?: boolean; busy?: boolean; kind?: LiquidKind; fill?: string; shadow?: boolean; testID?: string; sweep?: boolean };

/** The material, drawn as an absolute-fill layer under a surface's content (pointer events pass through). */
export const LiquidMaterial = memo(function LiquidMaterial({ radius, live = false, busy = false, kind = "control", fill, shadow = true, testID, sweep }: Props) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const mode = useLiquidMode(live);
  const ctx = useContext(TargetCtx);
  // live surfaces that lost their blur get the denser fallback; code-drawn controls keep a clear-glass tint
  const base = mode === "solid" ? t.solid : mode === "native" ? t.nativeTint : mode === "blur" ? fill ?? (busy ? t.tintBusy : t.tint) : live ? t.fallback : fill ?? t.tintBusy;
  const r = { borderRadius: radius };
  return (
    <View pointerEvents="none" testID={testID} accessibilityElementsHidden importantForAccessibility="no-hide-descendants" style={[StyleSheet.absoluteFill, r]}>
      <View style={[StyleSheet.absoluteFill, r, { boxShadow: shadow ? `${busy ? t.shadowBusy : t.shadow}, 0 0 0 0.5px ${t.rimOut}` : `0 0 0 0.5px ${t.rimOut}` }]} />
      <View style={[StyleSheet.absoluteFill, r, styles.clip]}>
        {mode === "native" ? <GlassView glassEffectStyle="regular" colorScheme={t.scheme} tintColor={t.nativeTint} style={StyleSheet.absoluteFill} /> : null}
        {mode === "blur" ? (Platform.OS === "web" ? <View style={[StyleSheet.absoluteFill, webBlur(liquidBlur.web[kind])]} />
          : <BlurView intensity={liquidBlur[kind]} tint={t.scheme} blurMethod="dimezisBlurViewSdk31Plus" blurTarget={ctx?.target ?? undefined} blurReductionFactor={liquidBlur.androidReduction} style={StyleSheet.absoluteFill} />) : null}
        <View style={[StyleSheet.absoluteFill, { backgroundColor: base }]} />
        {mode !== "solid" ? <LinearGradient colors={[t.sheen, "transparent"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.56 }} style={StyleSheet.absoluteFill} /> : null}
        <LinearGradient colors={["transparent", t.caustic]} start={{ x: 0, y: 0.6 }} end={{ x: 0, y: 1 }} style={[StyleSheet.absoluteFill, styles.caustic]} />
        <View style={[StyleSheet.absoluteFill, r, styles.rim, { borderColor: t.rimIn }]} />
        {/* refraction: a soft diagonal band of light through the glass */}
        {mode !== "solid" ? <LinearGradient colors={["rgba(255,255,255,0)", t.sheen, "rgba(255,255,255,0)"]} locations={[0.3, 0.46, 0.62]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} /> : null}
        <SpecArc radius={radius} color={t.spec} width={kind === "control" ? 1.2 : 2} inset={kind === "control" ? 2 : 6} />
        <Specular color={t.spec} />
        {sweep ? <Sweep /> : null}
      </View>
    </View>
  );
});

const styles = StyleSheet.create({
  flex: { flex: 1 },
  clip: { overflow: "hidden" },
  rim: { borderWidth: 1 },
  caustic: { opacity: 0.7 },
  spec: { position: "absolute", top: 0.5, height: 1.2, borderRadius: 1 },
  arc: { position: "absolute", top: 0.5, height: "70%", borderColor: "transparent", opacity: 0.9 },
  sweep: { position: "absolute", top: "-40%", bottom: "-40%", left: 0, width: "34%" },
});
