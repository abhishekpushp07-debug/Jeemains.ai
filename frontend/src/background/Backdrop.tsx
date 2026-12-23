// Luminous backgrounds (pocket g, Revision 3 r3-e): a calm vertical gradient plus a few large, very soft light orbs
// that drift slowly, so the glass always has light behind it. The orbs are already fully blurred light, which is also
// what Android's glass shows through (no live blur needed there). Still under Reduce Motion and Smooth Mode.
import { useEffect, useState } from "react";
import { Platform, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { cancelAnimation, css, cubicBezier, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient, RadialGradient, Rect, Stop } from "react-native-svg";

import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";

type OrbSpec = { key: "orbA" | "orbB" | "orbC"; x: number; y: number; r: number; dx: number; dy: number; ms: number; k: number };
// Positions as fractions of the screen; r as a fraction of the screen width; k scales the opacity.
const ORBS: OrbSpec[] = [
  { key: "orbA", x: 0.85, y: 0.12, r: 0.95, dx: -26, dy: 34, ms: 23000, k: 1 },
  { key: "orbB", x: 0.05, y: 0.48, r: 0.85, dx: 30, dy: -28, ms: 29000, k: 0.8 },
  { key: "orbC", x: 0.9, y: 0.86, r: 0.8, dx: -32, dy: -22, ms: 26000, k: 0.7 },
];

// Phase 102 part 2 (P5, Match frames): on web the drift is a CSS animation - the browser moves the orb on its compositor
// (no JS each frame, no repaint of the big gradient), where the worklet path wrote three transforms from JS every frame
// at 60 fps. Same path, same period, same back-and-forth, the sine ease as its cubic-bezier; held still while covered.
// Native keeps the worklet, which already runs on the UI thread.
const WEB_DRIFT = Object.fromEntries(ORBS.map((o) => [o.key, css.keyframes({ from: { transform: [{ translateX: 0 }, { translateY: 0 }] }, to: { transform: [{ translateX: o.dx }, { translateY: o.dy }] } })]));
const SINE = cubicBezier(0.37, 0, 0.63, 1);

// Phase 43c (Q-426, measured): an opaque full-screen page (a college's page and its stories) hides the root backdrop,
// yet its 3 drifting orbs kept running every frame under it (3 animation callbacks + a repaint per frame). Such a page
// calls useCoverBackdrop(); the orbs hold still where they are while it is open and drift on when it closes.
let covered = 0;
const coverLs = new Set<() => void>();
export function useCoverBackdrop() {
  useEffect(() => {
    covered++; coverLs.forEach((f) => f());
    return () => { covered--; coverLs.forEach((f) => f()); };
  }, []);
}
function useCovered() {
  const [c, set] = useState(covered > 0);
  useEffect(() => { const f = () => set(covered > 0); coverLs.add(f); f(); return () => { coverLs.delete(f); }; }, []);
  return c;
}

function Orb({ spec, w, h, live }: { spec: OrbSpec; w: number; h: number; live: boolean }) {
  const { colors } = useTheme();
  const { decor } = useMotion();
  const t = useSharedValue(0);
  const hidden = useCovered();
  const move = live && decor && !hidden;
  useEffect(() => {
    if (Platform.OS === "web") return;
    if (move) t.value = withRepeat(withTiming(t.value < 0.5 ? 1 : 0, { duration: spec.ms, easing: Easing.inOut(Easing.sin) }), -1, true);
    else { cancelAnimation(t); if (!decor || !live) t.value = 0; } // covered: hold still where it is
    return () => cancelAnimation(t);
  }, [move, decor, live, spec.ms, t]);
  const drift = useAnimatedStyle(() => ({ transform: [{ translateX: spec.dx * t.value }, { translateY: spec.dy * t.value }] }));
  const size = spec.r * w * 2;
  const id = `orb-${colors.name}-${spec.key}`;
  return (
    <Animated.View pointerEvents="none" style={[{ position: "absolute", left: spec.x * w - size / 2, top: spec.y * h - size / 2, width: size, height: size },
      Platform.OS !== "web" ? drift : live && decor ? { animationName: WEB_DRIFT[spec.key], animationDuration: spec.ms, animationIterationCount: "infinite",
        animationDirection: "alternate", animationTimingFunction: SINE, animationPlayState: hidden ? "paused" : "running" } : null]}>
      <Svg width={size} height={size}>
        <Defs>
          <RadialGradient id={id} cx="0.5" cy="0.5" r="0.5">
            <Stop offset="0" stopColor={colors[spec.key]} stopOpacity={colors.orbOpacity * spec.k} />
            <Stop offset="0.45" stopColor={colors[spec.key]} stopOpacity={colors.orbOpacity * spec.k * 0.5} />
            <Stop offset="1" stopColor={colors[spec.key]} stopOpacity={0} />
          </RadialGradient>
        </Defs>
        <Rect x="0" y="0" width={size} height={size} fill={`url(#${id})`} />
      </Svg>
    </Animated.View>
  );
}

/** `live`: the orbs may drift (one live backdrop at the root; pushed pages draw a still copy). */
export function Backdrop({ live = false }: { live?: boolean }) {
  const { colors } = useTheme();
  const { width, height } = useWindowDimensions();
  return (
    <View pointerEvents="none" style={[StyleSheet.absoluteFill, { overflow: "hidden" }]}>
      <Svg width="100%" height="100%" preserveAspectRatio="none" style={StyleSheet.absoluteFill}>
        <Defs>
          <LinearGradient id={`bg-${colors.name}`} x1="0" y1="0" x2={colors.bgDiagonal ? "1" : "0"} y2="1">
            <Stop offset="0" stopColor={colors.bgTop} />
            <Stop offset="0.5" stopColor={colors.bgMid} />
            <Stop offset="1" stopColor={colors.bgBottom} />
          </LinearGradient>
        </Defs>
        <Rect x="0" y="0" width="100%" height="100%" fill={`url(#bg-${colors.name})`} />
      </Svg>
      {ORBS.map((o) => <Orb key={o.key} spec={o} w={width} h={height} live={live} />)}
    </View>
  );
}
