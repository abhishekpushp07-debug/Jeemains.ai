import React, { useEffect } from "react";
import { Image, StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, cancelAnimation, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, RadialGradient, Stop } from "react-native-svg";
import { useStill } from "@/src/motion";
import { colors, gemColors } from "@/src/theme";
import { WC_EXAM } from "@/src/witcircle/shown";

// The dock colour: the ring's light fades into it, on the tab bar as on the sign-in screen.
const BAR = colors.custom_dock;
// Each artwork, then the same artwork with a differently shaped flame (or a brighter bullseye); cross-fading the two
// makes the fire flicker. The red diamond is the blue one with only its blue turned ruby. Rank's mark is a powerful
// arrow board, a golden arrow in its glowing bullseye (the owner, 19 Dec 2026), its bullseye flaring in the same rhythm.
const GEMS = {
  blue: [require("../../assets/images/rapid-gem.webp"), require("../../assets/images/rapid-gem-flicker.webp")],
  red: [require("../../assets/images/rank-gem.webp"), require("../../assets/images/rank-gem-flicker.webp")],
  target: [require("../../assets/images/rank-target.webp"), require("../../assets/images/rank-target-flicker.webp")],
} as const;
export type GemTone = keyof typeof GEMS;
const RING: Record<GemTone, string> = { blue: gemColors.blue, red: gemColors.red, target: colors.custom_targetTeal };
/** Rapid Fire's diamond: blue for JEE, red for NEET (the owner, 18 Dec 2026: "NEET Rapid Fire red diamond, everything same"). */
export const QUIZ_TONE: GemTone = WC_EXAM === "NEET" ? "red" : "blue";

// One slow clockwise turn of the diamond, again and again, so the eye finds Quiz (the owner, 1 Dec 2026). The arrow
// board does not turn: it beats, a little bigger and back, in the same time.
const TURN_MS = 8000;

/** The diamond with its flickering fire, turning slowly, inside a round light (the owner, 1 Dec 2026: the same diamond
 *  as before, in a circle). The circle stands still; only the diamond turns, and its tips always stay inside the ring.
 *  The Quiz key of the tab bar, and the same key on the sign-in screen (owner, 7 Dec 2026: "100% same"); `target` is
 *  Rank's arrow board on the sign-in screen's Rank portal. */
export function RapidGem({ size, style, testID = "tab-rapid-gem", tone = QUIZ_TONE }: { size: number; style?: StyleProp<ViewStyle>; testID?: string; tone?: GemTone }) {
  const reduced = useStill();
  const flame = useSharedValue(0);
  const turn = useSharedValue(0);
  useEffect(() => {
    if (reduced) return;
    const step = (to: number, ms: number) => withTiming(to, { duration: ms, easing: Easing.inOut(Easing.quad) });
    flame.value = 0;
    flame.value = withRepeat(withSequence(step(0.9, 420), step(0.3, 300), step(0.75, 380), step(0, 520)), -1, false);
    turn.value = 0;
    turn.value = withRepeat(withTiming(1, { duration: TURN_MS, easing: Easing.linear }), -1, false);
    return () => { cancelAnimation(flame); cancelAnimation(turn); };
  }, [reduced, flame, turn]);
  const flicker = useAnimatedStyle(() => ({ opacity: flame.value }));
  const beat = tone === "target";
  const spin = useAnimatedStyle(() => (beat ? { transform: [{ scale: 1 + 0.045 * (1 - Math.cos(turn.value * Math.PI * 4)) / 2 }] }
    : { transform: [{ rotate: `${turn.value * 360}deg` }] }));
  // The artwork is 190×224 (rhombus, or the round board); keep that ratio, small enough that its tips clear the ring as it
  // turns. The board does not turn, so it stands bigger (its beat still stays inside the ring).
  const k = beat ? 0.82 : 0.7;
  const gem = { width: Math.round(size * k), height: Math.round(size * k * 224 / 190) };
  return (
    <View testID={testID} accessible={false} style={[styles.gemCircle, tone === "red" && styles.gemRed, beat && styles.gemTarget, { width: size, height: size, borderRadius: size / 2 }, style]}>
      <Svg style={StyleSheet.absoluteFill} viewBox="0 0 100 100">
        {/* One ring id per colour: on the web two diamonds' gradients share the page. */}
        <Defs><RadialGradient id={`gemRing-${tone}`} cx="50%" cy="50%" r="50%">
          <Stop offset="0" stopColor={RING[tone]} stopOpacity={0.55} /><Stop offset="1" stopColor={BAR} />
        </RadialGradient></Defs>
        <Circle cx={50} cy={50} r={50} fill={`url(#gemRing-${tone})`} />
      </Svg>
      <Animated.View testID={`${testID}-spin`} style={[gem, spin]}>
        <Image source={GEMS[tone][0]} resizeMode="contain" style={styles.gemLayer} />
        <Animated.Image source={GEMS[tone][1]} resizeMode="contain" style={[styles.gemLayer, flicker]} />
      </Animated.View>
    </View>
  );
}

const styles = StyleSheet.create({
  gemCircle: { alignItems: "center", justifyContent: "center", overflow: "hidden", borderWidth: 2, borderColor: colors.custom_gemBlue, backgroundColor: colors.custom_dock },
  gemRed: { borderColor: colors.custom_gemRed },
  gemTarget: { borderColor: colors.custom_targetTealLight },
  // Explicit size: web otherwise gives a required image its natural 265×240 size.
  gemLayer: { position: "absolute", top: 0, left: 0, width: "100%", height: "100%" },
});
