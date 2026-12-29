// Phase 63a (REQ-6306, REQ-6308): the water-droplet selection lens and its liquid slide. The lens' leading edge runs
// ahead on a stiff spring while the trailing edge follows on a softer one, so the droplet stretches in the travel
// direction (capped), squashes slightly in height, overshoots a hair and settles. UI thread (Reanimated). Reduce Motion:
// the lens moves at once and fades in (no stretch, no bounce).
import { LinearGradient } from "@/src/kit/Gradient";
import { memo, useEffect, useRef } from "react";
import { Platform, StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";
import { Easing, ReduceMotion, useAnimatedStyle, useSharedValue, withSequence, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";
import { lab, liquidOf, useTheme } from "@/src/theme";
import { useLiquidFlags } from "./flags";
import { Specular } from "./Material";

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

/** The droplet lens: a brighter clear capsule with a top sheen, a specular edge, a bottom caustic (the light that
 *  gathers in a water drop), a light rim and a soft shadow. `pearl`: the white pearl drop of the water sheets. */
/** `deep`: a darker navy body so a coloured label on it keeps 4.5:1 (the Important tabs' blood red). */
export const DropletLens = memo(function DropletLens({ style, radius = 999, pearl, accent, glow, deep }: { style?: StyleProp<ViewStyle>; radius?: number; pearl?: boolean; accent?: string; glow?: string; deep?: boolean }) {
  const { colors } = useTheme();
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  const fill: [string, string] = deep && t.scheme === "dark" ? ["rgba(120,135,220,0.16)", "rgba(20,26,68,0)"] : pearl ? [lab.pearl.light, "rgba(240,246,255,0.96)"] : solid ? [t.solid, t.solid] : [t.lensTop, t.lensBottom];
  const r = { borderRadius: radius };
  return (
    <View pointerEvents="none" style={[r, style]}>
      <View style={[StyleSheet.absoluteFill, r, { boxShadow: glow ?? t.lensShadow }]} />
      {/* convex droplet: a faint rainbow refraction at its edge, then the lens body inset by 1.5 pt */}
      <View style={[StyleSheet.absoluteFill, r, styles.clip, solid ? { backgroundColor: t.lensRim } : css(RAINBOW)]}>
        {/* the body hides the rainbow so it shows only as a thin edge */}
        <View style={[styles.body, r, { backgroundColor: pearl || t.scheme === "light" ? "rgba(250,252,255,0.97)" : colors.name === "dark" ? "rgba(58,61,72,0.97)" : deep ? "#141A44" : "rgba(44,52,108,0.97)" }]}>
          <LinearGradient colors={fill} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
          <LinearGradient colors={["transparent", pearl ? "rgba(255,255,255,0.8)" : deep ? "rgba(255,255,255,0)" : t.caustic]} start={{ x: 0, y: 0.55 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
          {solid || deep ? null : <View style={[StyleSheet.absoluteFill, css(CAUSTIC)]} />}
          <View style={[StyleSheet.absoluteFill, r, styles.rim, { borderColor: accent ?? (pearl ? lab.pearlRim.light : t.lensRim), boxShadow: INNER }]} />
          <Specular color={pearl ? "#FFFFFF" : t.lensSpec} inset="18%" />
        </View>
      </View>
    </View>
  );
});

/** Phase 63e (owner's tab reference): the convex WATER-DROPLET DOME. Nearly clear glass that bulges a little above
 *  the track: a soft dark shadow on the track beneath it, brighter glass towards its rim (convex), chromatic fringing
 *  at its edges (cyan left, magenta right), a large specular arc at the top-left with a bright glint, and a curved
 *  blue caustic along the bottom. Light look: a clear dome with a soft blue caustic on the pearl track. Reduce
 *  Transparency: a solid lens. */
export const DomeLens = memo(function DomeLens({ style, onDeep }: { style?: StyleProp<ViewStyle>; onDeep?: boolean }) {
  const { colors } = useTheme();
  const light = colors.name === "light" && !onDeep; // onDeep: on a deep coloured sheet the dome stays clear (white label)
  const t = liquidOf(colors);
  const { reduceTransparency, dev } = useLiquidFlags();
  const solid = reduceTransparency || dev === "solid";
  return (
    <View pointerEvents="none" style={style}>
     <View style={styles.domeBox}>
      <View style={[StyleSheet.absoluteFill, styles.dome, { boxShadow: light ? "0 6px 14px -5px rgba(30,50,120,0.38), 0 0 0 0.5px rgba(30,50,120,0.18)" : "0 7px 16px -5px rgba(0,0,0,0.65), 0 0 0 0.5px rgba(0,0,0,0.45)" }]} />
      <View style={[StyleSheet.absoluteFill, styles.dome, styles.clip, solid ? { backgroundColor: t.solid } : css(light ? DOME_LIGHT : DOME_DARK), {
        boxShadow: `inset 2px 0 3px -1px rgba(70,225,255,${light ? 0.55 : 0.7}), inset -2px 0 3px -1px rgba(255,80,210,${light ? 0.5 : 0.65}), inset 0 -3px 6px -3px rgba(120,190,255,${light ? 0.6 : 0.8}), inset 0 2px 3px -1px rgba(255,255,255,${light ? 0.95 : 0.6})`,
      }]}>
        {solid ? null : <>
          <View style={[StyleSheet.absoluteFill, css(DOME_GLINT)]} />
          <View style={styles.domeArc} />
          <View style={[styles.domeCaustic, { borderBottomColor: light ? "rgba(90,150,255,0.75)" : "rgba(130,200,255,0.95)" }]} />
        </>}
        <View style={[StyleSheet.absoluteFill, styles.dome, styles.rim, { borderColor: light ? "rgba(255,255,255,0.95)" : "rgba(225,235,255,0.55)" }]} />
      </View>
     </View>
    </View>
  );
});
const DOME_DARK = "radial-gradient(120% 140% at 50% 40%, rgba(255,255,255,0.04) 0%, rgba(200,215,255,0.1) 55%, rgba(220,230,255,0.26) 100%)";
const DOME_LIGHT = "radial-gradient(120% 140% at 50% 40%, rgba(255,255,255,0.55) 0%, rgba(240,246,255,0.5) 55%, rgba(205,222,255,0.6) 100%)";
const DOME_GLINT = "radial-gradient(28% 34% at 24% 22%, rgba(255,255,255,0.85) 0%, rgba(255,255,255,0) 100%)";

// the bright caustic at the top-left, the soft inner shadow at the bottom-right, the rainbow edge
const CAUSTIC = "radial-gradient(60% 75% at 26% 16%, rgba(255,255,255,0.78) 0%, rgba(255,255,255,0.18) 42%, rgba(255,255,255,0) 70%)";
const INNER = "inset -3px -4px 9px -3px rgba(8,10,40,0.32), inset 2px 2px 4px -2px rgba(255,255,255,0.7)";
const RAINBOW = "linear-gradient(115deg, rgba(255,140,210,0.7) 0%, rgba(150,200,255,0.75) 30%, rgba(140,255,225,0.65) 55%, rgba(255,235,150,0.7) 80%, rgba(255,160,200,0.7) 100%)";
const css = (v: string) => (Platform.OS === "web" ? { backgroundImage: v } : { experimental_backgroundImage: v }) as ViewStyle;

const styles = StyleSheet.create({
  dome: { borderRadius: 999 },
  domeBox: { position: "absolute", left: "7%", right: "7%", top: 0, bottom: 0 }, // a rounder dome, centred in its segment
  domeArc: { position: "absolute", left: "9%", top: "8%", width: "46%", height: "52%", borderTopLeftRadius: 999, borderTopWidth: 3, borderLeftWidth: 2, borderColor: "transparent", borderTopColor: "rgba(255,255,255,0.8)", borderLeftColor: "rgba(255,255,255,0.4)" },
  domeCaustic: { position: "absolute", left: "26%", right: "26%", bottom: "8%", height: "45%", borderBottomLeftRadius: 999, borderBottomRightRadius: 999, borderBottomWidth: 2, borderColor: "transparent" },
  body: { position: "absolute", left: 1.5, top: 1.5, right: 1.5, bottom: 1.5, overflow: "hidden" },
  clip: { overflow: "hidden" },
  rim: { borderWidth: 1 },
});
