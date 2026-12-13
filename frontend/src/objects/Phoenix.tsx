// The Phoenix (Revisions 3–4): the raised middle key of the bar, named "Quiz".
// - The bird is traced from the owner's reference and split into body + tail and two wings (src/objects/tracedArt.ts).
// - Revision 4 inverts the key so it contrasts with its bar: on dark smoked glass a light pearl glossy disc with a
//   graphite bird; on light pearl glass a smoked graphite glossy disc with a pearl bird (drawn by rendering the key
//   with the opposite theme's palette).
// - Motion (Phase 34g; UI thread on native, CSS animations on the web, no JS work per frame): the wings really flap
//   about their shoulders (a quick lift to ~22°, a downstroke below rest, settle; one beat 1.7 s) with a tiny body bob,
//   and the rim is a slowly turning fire boundary (ember red → gold → rose, one turn in 6 s, soft glow). Paused when the
//   app is in the background or the bar is covered (`running`). Under Reduce Motion / Smooth Mode: the old still look
//   (wings at rest, the plain rim light), pixel for pixel.
import { useEffect, useId } from "react";
import { Platform, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, SharedValue, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, LinearGradient, Path, Stop } from "react-native-svg";

import { useMotion } from "@/src/motion/MotionProvider";
import { GlassBubble } from "@/src/objects/GlassObjects";
import { PHOENIX_BODY_D, PHOENIX_PIVOT_L, PHOENIX_PIVOT_R, PHOENIX_WING_L_D, PHOENIX_WING_R_D } from "@/src/objects/tracedArt";
import { palettes, ThemeContext, useTheme } from "@/src/theme";

const WEB = Platform.OS === "web";
// One wing beat (1.7 s): lift to f = 1 (~22°), downstroke past rest to f = -0.45, settle back to rest (f = 0, -2°).
const LIFT_MS = 700, DOWN_MS = 600, SETTLE_MS = 400, BEAT_MS = LIFT_MS + DOWN_MS + SETTLE_MS;
const AMP = 24, BOB = 1.2; // degrees per unit of f; body bob in pt per unit of f
const FIRE_MS = 6000;
const FIRE = { ember: "#E2412B", gold: "#F6B23C", rose: "#F0679A" }; // Rapid Fire's fire colours, the same in both themes
const wingAt = (dir: 1 | -1, f: number) => `rotate(${dir * (-2 + AMP * f)}deg)`;
const css = (s: object) => s as ViewStyle; // react-native-web's CSS animation props are not in the native style types
const beatKeys = (at: (f: number) => string) => [{ "0%": { transform: at(0) }, "41%": { transform: at(1) }, "76%": { transform: at(-0.45) }, "100%": { transform: at(0) } }];
const loop = (keys: object[], ms: number, ease: string) => css({ animationKeyframes: keys, animationDuration: `${ms}ms`, animationIterationCount: "infinite", animationTimingFunction: ease });
// react-native-web compiles keyframes only in StyleSheet.create; the play state stays inline.
const webAnim = StyleSheet.create({
  wingL: loop(beatKeys((f) => wingAt(1, f)), BEAT_MS, "ease-in-out"),
  wingR: loop(beatKeys((f) => wingAt(-1, f)), BEAT_MS, "ease-in-out"),
  body: loop(beatKeys((f) => `translateY(${-BOB * f}px)`), BEAT_MS, "ease-in-out"),
  fire: loop([{ "0%": { transform: "rotate(0deg)" }, "100%": { transform: "rotate(360deg)" } }], FIRE_MS, "linear"),
});
const play = (run: boolean) => css({ animationPlayState: run ? "running" : "paused" });

function Part({ d, size }: { d: string; size: number }) {
  const { scheme } = useTheme();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const dk = scheme === "dark"; // the bird's own (inverted) theme
  return (
    <Svg width={size} height={size} viewBox="0 0 100 100">
      <Defs>
        <LinearGradient id={`${id}s`} x1="0.2" y1="0" x2="0.8" y2="1">
          <Stop offset="0" stopColor={dk ? "#FFFFFF" : "#15161B"} />
          <Stop offset="0.55" stopColor={dk ? "#EEF1F7" : "#1D2030"} />
          <Stop offset="1" stopColor={dk ? "#BFD0FF" : "#3A4775"} />
        </LinearGradient>
      </Defs>
      <Path d={d} fill={`url(#${id}s)`} fillRule="evenodd" />
    </Svg>
  );
}

type Beat = { flap: SharedValue<number>; live: boolean; run: boolean }; // live: animated look; run: playing now

function Wing({ d, size, pivot, beat, dir }: { d: string; size: number; pivot: { x: number; y: number }; beat: Beat; dir: 1 | -1 }) {
  // f = 0 is rest (-2°, the still look); the right wing mirrors the left.
  const style = useAnimatedStyle(() => ({ transform: [{ rotate: `${dir * (-2 + AMP * beat.flap.value)}deg` }] }));
  const origin = { transformOrigin: `${pivot.x}% ${pivot.y}%` };
  if (WEB && beat.live) {
    return <View style={[StyleSheet.absoluteFill, origin, { transform: [{ rotate: `${dir * -2}deg` }] }, dir === 1 ? webAnim.wingL : webAnim.wingR, play(beat.run)]}><Part d={d} size={size} /></View>;
  }
  return (
    <Animated.View style={[StyleSheet.absoluteFill, origin, style]}>
      <Part d={d} size={size} />
    </Animated.View>
  );
}

/** The body + tail, with the tiny bob of the beat (none at rest). */
function Body({ size, beat }: { size: number; beat: Beat }) {
  const style = useAnimatedStyle(() => ({ transform: [{ translateY: -BOB * beat.flap.value }] }));
  if (!beat.live) return <View style={StyleSheet.absoluteFill}><Part d={PHOENIX_BODY_D} size={size} /></View>;
  if (WEB) return <View style={[StyleSheet.absoluteFill, webAnim.body, play(beat.run)]}><Part d={PHOENIX_BODY_D} size={size} /></View>;
  return <Animated.View style={[StyleSheet.absoluteFill, style]}><Part d={PHOENIX_BODY_D} size={size} /></Animated.View>;
}

export function PhoenixArt({ size, flap, live = false, run = false }: { size: number; flap: SharedValue<number>; live?: boolean; run?: boolean }) {
  const beat = { flap, live, run };
  return (
    <View style={{ width: size, height: size }} accessibilityLabel="Phoenix">
      <Wing d={PHOENIX_WING_L_D} size={size} pivot={PHOENIX_PIVOT_L} beat={beat} dir={1} />
      <Wing d={PHOENIX_WING_R_D} size={size} pivot={PHOENIX_PIVOT_R} beat={beat} dir={-1} />
      <Body size={size} beat={beat} />
    </View>
  );
}

/** Phase 34g: the turning fire boundary, a gradient ring (ember → gold → rose) with a soft glow, one turn in 6 s. */
function FireRim({ size, turn, run }: { size: number; turn: SharedValue<number>; run: boolean }) {
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const style = useAnimatedStyle(() => ({ transform: [{ rotate: `${turn.value * 360}deg` }] }));
  const ring = (
    <Svg width={size} height={size} viewBox="0 0 100 100">
      <Defs>
        <LinearGradient id={`${id}f`} x1="0" y1="0" x2="1" y2="1">
          <Stop offset="0" stopColor={FIRE.ember} />
          <Stop offset="0.5" stopColor={FIRE.gold} />
          <Stop offset="1" stopColor={FIRE.rose} />
        </LinearGradient>
      </Defs>
      <Circle cx="50" cy="50" r="45.5" stroke={`url(#${id}f)`} strokeWidth="6" strokeOpacity={0.22} fill="none" />
      <Circle cx="50" cy="50" r="45.5" stroke={`url(#${id}f)`} strokeWidth="2.6" fill="none" />
    </Svg>
  );
  if (WEB) return <View testID="phoenix-fire" pointerEvents="none" style={[StyleSheet.absoluteFill, webAnim.fire, play(run)]}>{ring}</View>;
  return <Animated.View testID="phoenix-fire" pointerEvents="none" style={[StyleSheet.absoluteFill, style]}>{ring}</Animated.View>;
}

/** The turning rim light: a bright arc fading to nothing, round the edge of the disc. */
function RimLight({ size, turn }: { size: number; turn: SharedValue<number> }) {
  const { scheme } = useTheme();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const style = useAnimatedStyle(() => ({ transform: [{ rotate: `${turn.value * 360}deg` }] }));
  const light = scheme === "dark" ? "#FFFFFF" : "#5D78EA";
  return (
    <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, style]}>
      <Svg width={size} height={size} viewBox="0 0 100 100">
        <Defs>
          <LinearGradient id={`${id}l`} x1="0" y1="0" x2="1" y2="0">
            <Stop offset="0" stopColor={light} stopOpacity={0} />
            <Stop offset="1" stopColor={light} stopOpacity={scheme === "dark" ? 0.95 : 0.9} />
          </LinearGradient>
        </Defs>
        <Path d="M4.5 50 A45.5 45.5 0 0 1 50 4.5" stroke={`url(#${id}l)`} strokeWidth="2.6" strokeLinecap="round" fill="none" />
      </Svg>
    </Animated.View>
  );
}

/** The fire's turn: 0 → 1 linear, again and again (native; the web turns by CSS). Rests where it is when paused. */
function useTurn(run: boolean) {
  const v = useSharedValue(0);
  useEffect(() => {
    if (run && !WEB) v.value = withRepeat(withTiming(1, { duration: FIRE_MS, easing: Easing.linear }), -1, false);
    else cancelAnimation(v);
    return () => cancelAnimation(v);
  }, [run, v]);
  return v;
}

/** The wing beat (native; the web beats by CSS). Paused: settles back to rest. */
function useBeat(run: boolean) {
  const v = useSharedValue(0);
  useEffect(() => {
    if (run && !WEB) {
      v.value = withRepeat(withSequence(
        withTiming(1, { duration: LIFT_MS, easing: Easing.out(Easing.sin) }),
        withTiming(-0.45, { duration: DOWN_MS, easing: Easing.inOut(Easing.quad) }),
        withTiming(0, { duration: SETTLE_MS, easing: Easing.out(Easing.quad) }),
      ), -1, false);
    } else { cancelAnimation(v); v.value = withTiming(0, { duration: 200 }); }
    return () => cancelAnimation(v);
  }, [run, v]);
  return v;
}

/** The raised glossy bubble that carries the bird, in the opposite theme from the bar. */
export function PhoenixKey({ size, active, running }: { size: number; active: boolean; running: boolean }) {
  const { scheme } = useTheme();
  const { decor, appActive } = useMotion();
  const run = decor && appActive && running;
  const flap = useBeat(run);
  const turn = useTurn(run);
  const inverse = scheme === "dark" ? "light" : "dark";
  const colors = palettes[inverse];
  return (
    <ThemeContext.Provider value={{ scheme: inverse, colors }}>
      <View testID="phoenix-key" style={{ width: size, height: size }}>
        <GlassBubble size={size} base={colors.keyFill} active={active}>
          <PhoenixArt size={Math.round(size * 0.74)} flap={flap} live={decor} run={run} />
        </GlassBubble>
        {decor ? <FireRim size={size} turn={turn} run={run} /> : <RimLight size={size} turn={turn} />}
      </View>
    </ThemeContext.Provider>
  );
}
