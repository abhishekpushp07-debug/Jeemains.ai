// Phase 36a follow-up: the Quiz key, matched to JEELIVE's Home (design_refs/jeelive_home ref1–3; reference RapidGem):
// a sapphire-blue faceted diamond (JEELIVE's own artwork) in a dark round disc with a royal-blue light inside and a
// thin glowing blue-lavender rim. Phase 36a2 (owner): one flat, steady clockwise turn every 12 s (no tilt or rock);
// its facets shimmer and a white glint winks; a tiny warm flame flickers at its heart.
// UI thread on native, CSS on the web (no JS per frame); paused when the app is away or the bar is covered; still
// under Reduce Motion / Smooth Mode (the diamond at rest with its still ember).
import { useEffect, useId } from "react";
import { Image, Platform, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, Path, RadialGradient, Stop } from "react-native-svg";

import { useMotion } from "@/src/motion/MotionProvider";
import { quizKey as Q } from "@/src/theme";

const WEB = Platform.OS === "web";
const TURN_MS = 12000, FLAME_MS = 1620, SHIMMER_MS = 2800, CORE_MS = 1100;
const css = (s: object) => s as ViewStyle; // react-native-web's CSS animation props are not in the native style types
const loop = (keys: object, ms: number, ease: string) => css({ animationKeyframes: [keys], animationDuration: `${ms}ms`, animationIterationCount: "infinite", animationTimingFunction: ease });
// react-native-web compiles keyframes only in StyleSheet.create
const webAnim = StyleSheet.create({
  turn: loop({ "0%": { transform: "rotate(0deg)" }, "100%": { transform: "rotate(360deg)" } }, TURN_MS, "linear"),
  flame: loop({ "0%": { opacity: 0 }, "26%": { opacity: 0.9 }, "44%": { opacity: 0.3 }, "68%": { opacity: 0.75 }, "100%": { opacity: 0 } }, FLAME_MS, "ease-in-out"),
  shimmer: loop({ "0%": { opacity: 0 }, "45%": { opacity: 0 }, "60%": { opacity: 0.28 }, "75%": { opacity: 0 }, "100%": { opacity: 0 } }, SHIMMER_MS, "ease-in-out"),
  glint: loop({ "0%": { opacity: 0, transform: "scale(0.4)" }, "55%": { opacity: 0, transform: "scale(0.4)" }, "66%": { opacity: 1, transform: "scale(1)" }, "80%": { opacity: 0, transform: "scale(0.5)" }, "100%": { opacity: 0, transform: "scale(0.4)" } }, SHIMMER_MS, "ease-in-out"),
  core: loop({ "0%": { opacity: 0.75, transform: "scale(0.85)" }, "35%": { opacity: 1, transform: "scale(1.12)" }, "60%": { opacity: 0.6, transform: "scale(0.9)" }, "100%": { opacity: 0.75, transform: "scale(0.85)" } }, CORE_MS, "ease-in-out"),
});

const GEM = require("../../assets/images/rapid-gem.webp");
const GEM_FLICKER = require("../../assets/images/rapid-gem-flicker.webp"); // the same diamond, a differently shaped flame

/** The tiny warm flame at the diamond's heart: a cream core with an orange edge. */
function Core({ size }: { size: number }) {
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100">
      <Defs>
        <RadialGradient id={`${id}c`} cx="50%" cy="56%" r="50%">
          <Stop offset="0" stopColor={Q.core} stopOpacity={1} />
          <Stop offset="0.45" stopColor={Q.coreEdge} stopOpacity={0.85} />
          <Stop offset="1" stopColor={Q.coreEdge} stopOpacity={0} />
        </RadialGradient>
      </Defs>
      <Path d="M50 12 C62 34 76 46 72 66 C69 82 58 90 50 90 C42 90 31 82 28 66 C25 48 40 40 50 12 Z" fill={`url(#${id}c)`} />
    </Svg>
  );
}

/** A four-point white glint on an upper facet. */
function Glint({ size }: { size: number }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100">
      <Path d="M50 0 L58 42 L100 50 L58 58 L50 100 L42 58 L0 50 L42 42 Z" fill={Q.glint} />
    </Svg>
  );
}

function useNativeLoops(run: boolean) {
  const turn = useSharedValue(0), flame = useSharedValue(0), shim = useSharedValue(0), core = useSharedValue(0);
  useEffect(() => {
    const all = [turn, flame, shim, core];
    if (run && !WEB) {
      const step = (to: number, ms: number, e = Easing.inOut(Easing.quad)) => withTiming(to, { duration: ms, easing: e });
      const from = turn.value % 1; // resume where it stopped: one steady clockwise turn per TURN_MS, no jump
      turn.value = from;
      turn.value = withRepeat(withTiming(from + 1, { duration: TURN_MS, easing: Easing.linear }), -1, false);
      flame.value = withRepeat(withSequence(step(0.9, 420), step(0.3, 300), step(0.75, 380), step(0, 520)), -1, false);
      shim.value = withRepeat(withSequence(step(0, SHIMMER_MS * 0.45), step(1, SHIMMER_MS * 0.15), step(0, SHIMMER_MS * 0.15), step(0, SHIMMER_MS * 0.25)), -1, false);
      core.value = withRepeat(withSequence(step(1, CORE_MS * 0.35), step(0.3, CORE_MS * 0.25), step(0.5, CORE_MS * 0.4)), -1, false);
    } else all.forEach((v) => cancelAnimation(v));
    return () => all.forEach((v) => cancelAnimation(v));
  }, [run, turn, flame, shim, core]);
  return { turn, flame, shim, core };
}

/** JEELIVE's diamond, turning flat and steady, shimmering, with its flame. */
function Diamond({ size, live, run }: { size: number; live: boolean; run: boolean }) {
  const v = useNativeLoops(run);
  const spin = useAnimatedStyle(() => ({ transform: [{ rotate: `${v.turn.value * 360}deg` }] }));
  const flicker = useAnimatedStyle(() => ({ opacity: v.flame.value }));
  const shimmer = useAnimatedStyle(() => ({ opacity: v.shim.value * 0.28 }));
  const glint = useAnimatedStyle(() => ({ opacity: v.shim.value, transform: [{ scale: 0.4 + 0.6 * v.shim.value }] }));
  const core = useAnimatedStyle(() => ({ opacity: 0.6 + 0.4 * v.core.value, transform: [{ scale: 0.85 + 0.27 * v.core.value }] }));
  // The artwork is 190×224; small enough that its tips clear the disc as it turns.
  const gem = { width: Math.round(size * 0.66), height: Math.round(size * 0.66 * 224 / 190) };
  const c = Math.round(size * 0.2), g = Math.round(size * 0.2);
  const coreBox = { position: "absolute" as const, width: c, height: c, left: (gem.width - c) / 2, top: gem.height * 0.5 - c / 2 };
  const glintBox = { position: "absolute" as const, width: g, height: g, left: gem.width * 0.56, top: gem.height * 0.2 };
  const w = WEB && live;
  const A = w ? View : Animated.View;
  const play = css({ animationPlayState: run ? "running" : "paused" });
  const on = (webStyle: ViewStyle, nativeStyle: object) => (w ? [webStyle, play] : live ? nativeStyle : null);
  return (
    <A testID="quiz-diamond" style={[gem, on(webAnim.turn, spin)]}>
      <View style={StyleSheet.absoluteFill}>
        <Image source={GEM} resizeMode="contain" style={styles.layer} />
        {live ? <A style={[styles.layer, w ? styles.hidden : null, on(webAnim.flame, flicker)]}><Image source={GEM_FLICKER} resizeMode="contain" style={styles.layer} /></A> : null}
        {live ? <A pointerEvents="none" style={[styles.layer, styles.hidden, on(webAnim.shimmer, shimmer)]}><Image source={GEM} resizeMode="contain" tintColor={Q.glint} style={styles.layer} /></A> : null}
        <A pointerEvents="none" style={[coreBox, live ? on(webAnim.core, core) : null]}><Core size={c} /></A>
        {live ? <A pointerEvents="none" style={[glintBox, styles.hidden, on(webAnim.glint, glint)]}><Glint size={g} /></A> : null}
      </View>
    </A>
  );
}

/** The Quiz key: the dark disc with its blue light and glowing rim, the diamond inside. */
export function DiamondKey({ size, active, running }: { size: number; active: boolean; running: boolean }) {
  const { decor, appActive } = useMotion();
  const run = decor && appActive && running;
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  return (
    <View testID="quiz-disc" style={[styles.halo, { width: size, height: size, borderRadius: size / 2 }, active && styles.on]}>
      <View style={[styles.disc, { width: size, height: size, borderRadius: size / 2 }]}>
        <Svg style={StyleSheet.absoluteFill} viewBox="0 0 100 100">
          <Defs>
            <RadialGradient id={`${id}g`} cx="50%" cy="50%" r="50%">
              <Stop offset="0" stopColor={Q.glow} stopOpacity={0.55} />
              <Stop offset="1" stopColor={Q.disc} stopOpacity={1} />
            </RadialGradient>
          </Defs>
          <Circle cx={50} cy={50} r={50} fill={`url(#${id}g)`} />
        </Svg>
        <Diamond size={size} live={decor} run={run} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  halo: { boxShadow: `0 0 8px ${Q.rimGlow}` } as ViewStyle,
  disc: { alignItems: "center", justifyContent: "center", overflow: "hidden", borderWidth: 2, borderColor: Q.rim, backgroundColor: Q.disc },
  on: { transform: [{ scale: 1.06 }] },
  layer: { position: "absolute", top: 0, left: 0, width: "100%", height: "100%" }, // explicit: web otherwise uses the image's own size
  hidden: { opacity: 0 },
});
