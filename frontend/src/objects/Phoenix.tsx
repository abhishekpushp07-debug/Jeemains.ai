// The Phoenix (Revisions 3–4): the raised middle key of the bar, named "Quiz".
// - The bird is traced from the owner's reference and split into body + tail and two wings (src/objects/tracedArt.ts).
// - Revision 4 inverts the key so it contrasts with its bar: on dark smoked glass a light pearl glossy disc with a
//   graphite bird; on light pearl glass a smoked graphite glossy disc with a pearl bird (drawn by rendering the key
//   with the opposite theme's palette).
// - Motion (UI thread only): the wings flap a few degrees about their shoulders in a slow ease-in-out loop, the body
//   stays steady, and an asymmetric rim light turns once every 10 s. Still under Reduce Motion / Smooth Mode, and paused
//   when the app is in the background or the bar is covered (`running`).
import { useEffect, useId } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, SharedValue, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import Svg, { Defs, LinearGradient, Path, Stop } from "react-native-svg";

import { useMotion } from "@/src/motion/MotionProvider";
import { GlassBubble } from "@/src/objects/GlassObjects";
import { PHOENIX_BODY_D, PHOENIX_PIVOT_L, PHOENIX_PIVOT_R, PHOENIX_WING_L_D, PHOENIX_WING_R_D } from "@/src/objects/tracedArt";
import { palettes, ThemeContext, useTheme } from "@/src/theme";

const FLAP_MS = 1250; // one way; a full beat ≈ 2.5 s
const TURN_MS = 10000;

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

function Wing({ d, size, pivot, flap, dir }: { d: string; size: number; pivot: { x: number; y: number }; flap: SharedValue<number>; dir: 1 | -1 }) {
  // flap 0 → 1: the wing lifts ~5° and settles ~2° below rest; the right wing mirrors the left.
  const style = useAnimatedStyle(() => ({ transform: [{ rotate: `${dir * (-2 + 7 * flap.value)}deg` }] }));
  return (
    <Animated.View style={[StyleSheet.absoluteFill, { transformOrigin: `${pivot.x}% ${pivot.y}%` }, style]}>
      <Part d={d} size={size} />
    </Animated.View>
  );
}

export function PhoenixArt({ size, flap }: { size: number; flap: SharedValue<number> }) {
  return (
    <View style={{ width: size, height: size }} accessibilityLabel="Phoenix">
      <Wing d={PHOENIX_WING_L_D} size={size} pivot={PHOENIX_PIVOT_L} flap={flap} dir={1} />
      <Wing d={PHOENIX_WING_R_D} size={size} pivot={PHOENIX_PIVOT_R} flap={flap} dir={-1} />
      <View style={StyleSheet.absoluteFill}><Part d={PHOENIX_BODY_D} size={size} /></View>
    </View>
  );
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

function useLoop(run: boolean, ms: number, reverse: boolean) {
  const v = useSharedValue(0);
  useEffect(() => {
    if (run) v.value = withRepeat(withTiming(1, { duration: ms, easing: reverse ? Easing.inOut(Easing.sin) : Easing.linear }), -1, reverse);
    else cancelAnimation(v); // rests where it is when paused (no jump); still from the start under Reduce Motion
    return () => cancelAnimation(v);
  }, [run, ms, reverse, v]);
  return v;
}

/** The raised glossy bubble that carries the bird, in the opposite theme from the bar. */
export function PhoenixKey({ size, active, running }: { size: number; active: boolean; running: boolean }) {
  const { scheme } = useTheme();
  const { decor, appActive } = useMotion();
  const run = decor && appActive && running;
  const flap = useLoop(run, FLAP_MS, true);
  const turn = useLoop(run, TURN_MS, false);
  const inverse = scheme === "dark" ? "light" : "dark";
  const colors = palettes[inverse];
  return (
    <ThemeContext.Provider value={{ scheme: inverse, colors }}>
      <View testID="phoenix-key" style={{ width: size, height: size }}>
        <GlassBubble size={size} base={colors.keyFill} active={active}>
          <PhoenixArt size={Math.round(size * 0.74)} flap={flap} />
        </GlassBubble>
        <RimLight size={size} turn={turn} />
      </View>
    </ThemeContext.Provider>
  );
}
