// Phase 36a follow-up / 36b: the one story ring, matched to JEELIVE's Home (design_refs/jeelive_home ref1–3).
// A smooth gradient band (purple → magenta → orange-red → warm gold) turning in one continuous circle (4 s) around a
// deep, rich face; every few seconds a glossy light shine crosses one ring diagonally, then the next ring, and so on
// along the row. A seen ring is calm grey and still (no turn, no shine). Web: CSS keyframes on plain Views (Reanimated's
// Animated.View drops them); native: the UI thread. Still under Reduce Motion / Smooth Mode and while the app is away.
// The same language frames rounded shapes (RingFrame: the streak pill, the Dream card).
import { LinearGradient as Wash } from "@/src/kit/Gradient";
import { useEffect, useState } from "react";
import { Platform, StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withTiming } from "react-native-reanimated";

import { useMotion } from "@/src/motion/MotionProvider";
import { storyRing as K, useTheme } from "@/src/theme";

const WEB = Platform.OS === "web";
const SPIN_MS = 4000; // JEELIVE: one turn of the band
const SLOT_MS = 1600; // the shine visits one ring per slot
const CROSS_MS = 900; // and takes this long to cross it
export const BAND = 3;

/** Which ring of the row this is, so the shine moves from ring to ring. */
export type Slot = { i: number; n: number };

const css = (s: object) => s as ViewStyle; // react-native-web's CSS animation props are not in the native style types
// react-native-web compiles keyframes only in StyleSheet.create
const spinCss = StyleSheet.create({
  turn: css({ animationKeyframes: [{ "0%": { transform: "rotate(0deg)" }, "100%": { transform: "rotate(360deg)" } }], animationDuration: `${SPIN_MS}ms`, animationIterationCount: "infinite", animationTimingFunction: "linear" }),
});
const shineCss = new Map<number, ViewStyle>(); // one keyframe set per row length
function shineFor(n: number) {
  let s = shineCss.get(n);
  if (!s) {
    const f = Math.min(99, (CROSS_MS / (n * SLOT_MS)) * 100);
    s = StyleSheet.create({ s: css({
      animationKeyframes: [{ "0%": { transform: "translate(-100%,-100%)", opacity: 1 }, [`${f}%`]: { transform: "translate(100%,100%)", opacity: 1 },
        [`${f + 0.01}%`]: { transform: "translate(100%,100%)", opacity: 0 }, "100%": { transform: "translate(100%,100%)", opacity: 0 } }],
      animationDuration: `${n * SLOT_MS}ms`, animationIterationCount: "infinite", animationTimingFunction: "ease-in-out" }) }).s;
    shineCss.set(n, s);
  }
  return s;
}

function useRun(running: boolean, seen: boolean) {
  const { decor, appActive } = useMotion();
  return running && decor && appActive && !seen;
}

/** The band's colours: JEELIVE's ring by default, calm grey once seen. */
function useBand(seen: boolean, colorsOf?: readonly string[]) {
  const { colors } = useTheme();
  return (seen ? [colors.muted, colors.muted] : colorsOf ?? K.band) as [string, string, ...string[]];
}

/** The gradient disc turning behind the face (only its edge shows). */
function Spinning({ run, d, left, top, colors }: { run: boolean; d: number; left: number; top: number; colors: [string, string, ...string[]] }) {
  const turn = useSharedValue(0);
  useEffect(() => {
    if (run && !WEB) {
      const from = turn.value % 1;
      turn.value = from;
      turn.value = withRepeat(withTiming(from + 1, { duration: SPIN_MS, easing: Easing.linear }), -1, false);
    } else cancelAnimation(turn);
    return () => cancelAnimation(turn);
  }, [run, turn]);
  const spin = useAnimatedStyle(() => ({ transform: [{ rotate: `${turn.value * 360}deg` }] }));
  const box = { position: "absolute" as const, width: d, height: d, left, top };
  const wash = <Wash colors={colors} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} />;
  if (WEB) return <View testID="ring-band" pointerEvents="none" style={[box, run && spinCss.turn]}>{wash}</View>;
  return <Animated.View testID="ring-band" pointerEvents="none" style={[box, spin]}>{wash}</Animated.View>;
}

/** The diagonal light that crosses the shape once per round of the row. */
function Shine({ run, slot, w, h }: { run: boolean; slot: Slot; w: number; h: number }) {
  const v = useSharedValue(0);
  const n = Math.max(1, slot.n);
  useEffect(() => {
    if (run && !WEB) { v.value = 0; v.value = withDelay(slot.i * SLOT_MS, withRepeat(withTiming(1, { duration: n * SLOT_MS, easing: Easing.linear }), -1, false)); }
    else { cancelAnimation(v); v.value = 0; }
    return () => cancelAnimation(v);
  }, [run, v, slot.i, n]);
  const ray = useAnimatedStyle(() => {
    const p = (v.value * n * SLOT_MS) / CROSS_MS;
    const on = v.value > 0 && p < 1;
    const k = -1 + 2 * Math.min(p, 1);
    return { opacity: on ? 1 : 0, transform: [{ translateX: k * w }, { translateY: k * h }] };
  });
  const light = <Wash colors={[K.clear, K.ray, K.clear]} locations={[0.4, 0.5, 0.6]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />;
  if (!run) return null;
  if (WEB) return <View testID="ring-shine" pointerEvents="none" style={[StyleSheet.absoluteFill, styles.dark, shineFor(n), css({ animationDelay: `${slot.i * SLOT_MS}ms` })]}>{light}</View>;
  return <Animated.View testID="ring-shine" pointerEvents="none" style={[StyleSheet.absoluteFill, ray]}>{light}</Animated.View>;
}

/** A round story ring: the turning band, the deep face (`face`: its two colours, top-left to bottom-right) with the
 *  children in its middle, a soft gloss on the face, and the passing shine. */
/** Phase 141 revision 2 (REQ-14113, JRN-14108): a clean thin ring around the owner's colourful face art - the original
 *  band colours (calm grey once seen), drawn static: no turn, shine, sheen or glow; a thin gap of the page between the
 *  ring and the face, and one soft shadow under it. */
export function StoryRing({ size, seen = false, colorsOf, band = 2.5, testID, children }: {
  size: number; face?: readonly [string, string]; pearl?: string; seen?: boolean; running?: boolean; slot?: Slot; colorsOf?: readonly string[];
  band?: number; testID?: string; children?: React.ReactNode;
}) {
  const { colors } = useTheme();
  const ring = useBand(seen, colorsOf);
  const gap = 2.5;
  const inner = size - (band + gap) * 2;
  return (
    <View testID={testID} style={{ width: size, height: size, borderRadius: size / 2, overflow: "hidden", alignItems: "center", justifyContent: "center", boxShadow: `0 6px 16px -10px ${colors.dropShadow}` }}>
      <Wash testID="ring-band" pointerEvents="none" colors={ring} start={{ x: 0, y: 1 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} />
      <View style={{ width: size - band * 2, height: size - band * 2, borderRadius: size / 2, backgroundColor: colors.surface, alignItems: "center", justifyContent: "center" }}>
        <View style={{ width: inner, height: inner, borderRadius: inner / 2, overflow: "hidden", alignItems: "center", justifyContent: "center", backgroundColor: colors.glassTop }}>
          {children}
        </View>
      </View>
    </View>
  );
}

const bg = (layers: string) => (WEB ? { backgroundImage: layers } : { experimental_backgroundImage: layers }) as ViewStyle;
const tintA = (c: string, a: number) => c.replace(/[\d.]+\)$/, `${a})`);

/** Phase 36a2: the glossy pearl water-droplet face (under the icon): a translucent pearl body with a faint subject tint
 *  pooled low, a gentle lower reflection and the droplet's soft inner edge. Light: pearl-white; navy: lucent glass. */
function Droplet({ tint }: { tint: string }) {
  const { colors, scheme } = useTheme();
  const p = K.pearl[scheme === "light" ? "light" : "dark"];
  const layers = [
    `radial-gradient(58% 20% at 55% 90%, ${p.reflect} 0%, rgba(255,255,255,0) 100%)`,
    `radial-gradient(85% 75% at 68% 78%, ${tintA(tint, p.tint)} 0%, ${tintA(tint, 0)} 100%)`,
    `linear-gradient(160deg, ${p.top} 0%, ${p.bottom} 100%)`,
  ].join(", ");
  // on a solid base of the page's surface, so the turning band never shows through the face
  return <View pointerEvents="none" testID="ring-pearl" style={[StyleSheet.absoluteFill, { backgroundColor: colors.surface }, bg(layers), { boxShadow: `inset 0 -4px 9px -3px ${p.edge}, inset 0 1px 1px ${p.spec}` }]} />;
}

/** The droplet's specular highlight, over the icon (top-left, soft). */
function Specular() {
  const { scheme } = useTheme();
  const p = K.pearl[scheme === "light" ? "light" : "dark"];
  return <View pointerEvents="none" style={[StyleSheet.absoluteFill, bg(`radial-gradient(34% 24% at 32% 22%, ${p.spec} 0%, rgba(255,255,255,0) 100%)`)]} />;
}

/** The same ring language framing a rounded shape. `fill` (opaque) covers all but the `band`-wide edge. */
export function RingFrame({ w: fw, h: fh, r, fill, running = true, seen = false, colorsOf, band = BAND, slot, style, inner, testID, children }: {
  w?: number; h?: number; r: number; fill: string; running?: boolean; seen?: boolean; colorsOf?: readonly string[]; band?: number; slot?: Slot;
  style?: StyleProp<ViewStyle>; inner?: StyleProp<ViewStyle>; testID?: string; children?: React.ReactNode;
}) {
  const run = useRun(running, seen);
  const colors = useBand(seen, colorsOf);
  const [box, setBox] = useState({ w: fw ?? 0, h: fh ?? 0 }); // measured when the size comes from the layout
  const { w, h } = box;
  const d = Math.ceil(Math.hypot(w, h)); // covers the frame at every angle
  return (
    <View testID={testID} onLayout={fw == null ? (e) => setBox({ w: e.nativeEvent.layout.width, h: e.nativeEvent.layout.height }) : undefined}
      style={[{ width: fw, height: fh, borderRadius: r, overflow: "hidden", padding: band }, style]}>
      {w ? <Spinning run={run} d={d} left={(w - d) / 2} top={(h - d) / 2} colors={colors} /> : null}
      <View style={[{ flex: 1, borderRadius: Math.max(0, r - band), overflow: "hidden", backgroundColor: fill }, inner]}>{children}</View>
      {slot ? <Shine run={run} slot={slot} w={w} h={h} /> : null}
    </View>
  );
}

const styles = StyleSheet.create({ dark: { opacity: 0 } }); // the web shine is invisible until its keyframes run
