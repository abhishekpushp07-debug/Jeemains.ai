// Phase 26 (REQ-655–658): the Home tile as a deck folder. 2–3 slim subject cards sit behind the tile's top edge.
// Dark: they peek out at rest. Light: hidden at rest (the approved light tile is unchanged) and seen
// only while pressed. A press lifts and fans them (spring ≈ 250 ms, transform + opacity on the UI thread); release
// settles them back. Reduce Motion / Smooth Mode: still, no fan.
import { LinearGradient } from "expo-linear-gradient";
import { StyleSheet, View } from "react-native";
import Animated, { interpolate, SharedValue, useAnimatedStyle } from "react-native-reanimated";

import { useTheme } from "@/src/theme";

const TINT: Record<string, "sapphire" | "emerald" | "gold" | "ruby"> = { physics: "sapphire", chemistry: "emerald", maths: "gold", mathematics: "gold", biology: "emerald", colleges: "ruby" };
// Each card: resting tilt and lift, and where the fan takes it.
const CARDS = [
  { left: "8%", width: "58%", rot: -5, y: 3, fanX: -10, fanRot: -11, fanY: -9 },
  { left: "30%", width: "56%", rot: 4, y: 4, fanX: 10, fanRot: 10, fanY: -8 },
  { left: "18%", width: "62%", rot: -1, y: 0, fanX: 0, fanRot: -1, fanY: -13 },
] as const;

/** Rgba from "#RRGGBB". */
const rgba = (hex: string, a: number) => `rgba(${parseInt(hex.slice(1, 3), 16)},${parseInt(hex.slice(3, 5), 16)},${parseInt(hex.slice(5, 7), 16)},${a})`;

export function DeckPeek({ id, lift, still }: { id: string; lift: SharedValue<number>; still: boolean }) {
  const { colors, scheme } = useTheme();
  const dark = scheme === "dark";
  const tint = colors[TINT[id] ?? "sapphire"];
  if (!dark && still) return null; // light at rest shows no cards; with motion off they never appear
  return (
    <View pointerEvents="none" style={styles.wrap} accessible={false} importantForAccessibility="no-hide-descendants">
      {CARDS.map((c, k) => <Card key={k} k={k} lift={lift} dark={dark} tint={tint} peek={colors.peek} rim={dark ? colors.rimBright : rgba(tint, 0.45)} hint={id} />)}
    </View>
  );
}

function Card({ k, lift, dark, tint, peek, rim, hint }: { k: number; lift: SharedValue<number>; dark: boolean; tint: string; peek: string | null; rim: string; hint: string }) {
  const c = CARDS[k];
  const a = useAnimatedStyle(() => {
    const t = lift.value;
    return {
      opacity: dark ? 1 : interpolate(t, [0, 0.35, 1], [0, 1, 1]),
      transform: [
        { translateY: interpolate(t, [0, 1], [dark ? c.y : 16, c.fanY]) },
        { translateX: interpolate(t, [0, 1], [0, c.fanX]) },
        { rotate: `${interpolate(t, [0, 1], [c.rot, c.fanRot])}deg` },
      ],
    };
  });
  return (
    <Animated.View style={[styles.card, { left: c.left, width: c.width, borderColor: rim }, a]}>
      {/* Royal Navy (Phase 29b): navy surface cards with a faint subject sheen; the other looks keep the tinted cards */}
      <LinearGradient colors={dark ? (peek ? [rgba(peek, 1), rgba(tint, 0.14)] : [rgba(tint, 0.42), rgba(tint, 0.16)]) : [rgba(tint, 0.34), "rgba(255,255,255,0.92)"]} style={StyleSheet.absoluteFill} />
      <Hint id={hint} k={k} color={rgba(tint, dark ? 0.75 : 0.6)} />
    </Animated.View>
  );
}

/** A faint hint of what is inside: a formula line, a diagram, or a college crest. Shapes only, no text. */
function Hint({ id, k, color }: { id: string; k: number; color: string }) {
  if (id === "colleges") return <View style={[styles.crest, { borderColor: color }]} />;
  if (k === 1) return <View style={[styles.ring, { borderColor: color }]} />;
  return <View style={styles.lines}><View style={[styles.line, { backgroundColor: color, width: "70%" }]} /><View style={[styles.line, { backgroundColor: color, width: "44%" }]} /></View>;
}

const styles = StyleSheet.create({
  // Only the part above the tile shows: the cards never sit visibly under the translucent front glass.
  wrap: { position: "absolute", top: -26, left: 0, right: 0, height: 28, overflow: "hidden" },
  card: { position: "absolute", top: 15, height: 36, borderRadius: 9, borderWidth: 1, overflow: "hidden", paddingHorizontal: 9, paddingTop: 5 },
  lines: { gap: 3 },
  line: { height: 2, borderRadius: 1 },
  ring: { width: 9, height: 9, borderRadius: 5, borderWidth: 1.2, alignSelf: "flex-end" },
  crest: { width: 9, height: 10, borderWidth: 1.2, borderBottomLeftRadius: 5, borderBottomRightRadius: 5, alignSelf: "center" },
});
