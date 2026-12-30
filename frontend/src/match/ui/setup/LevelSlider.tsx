// Phase 94a (REQ-9406): the level droplet slider, 1-100. A glass groove with the quiet accent's liquid filling it, a
// water droplet to drag (or tap anywhere on the groove), tick marks at the tier edges and the five tier names under
// their own fifth of the groove (each tier is 20 levels). On the UI thread; the value reaches JS only when it changes.
// Screen readers: an adjustable control ("Level, 65, Advanced"), swipe up / down for +1 / -1.
import { LinearGradient } from "@/src/kit/Gradient";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { runOnJS, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { DropletLens } from "@/src/glass/liquid";
import { LEVEL_MAX, LEVEL_MIN } from "@/src/match/state/levels";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { tierOf, TIERS } from "./subjects";

const THUMB = 30, PAD = THUMB / 2, EDGE = 6, SPAN = LEVEL_MAX - LEVEL_MIN; // EDGE: the groove reaches 6 pt past the droplet's end positions
const frac = (v: number) => {
  "worklet"; // Phase 137 (JRN-13710): onFinalize calls it on the UI thread; a plain JS function there throws on Android (release: crash)
  return (v - LEVEL_MIN) / SPAN;
};

export function LevelSlider({ value, onChange, testID = "match-level" }: { value: number; onChange: (v: number) => void; testID?: string }) {
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const [w, setW] = useState(0);
  const pos = useSharedValue(frac(value)), last = useSharedValue(value), drag = useSharedValue(false);
  useEffect(() => {
    last.set(value);
    if (!drag.get()) pos.set(animate ? withTiming(frac(value), { duration: 180 }) : frac(value));
  }, [value, animate, pos, last, drag]);
  const inner = Math.max(1, w - 2 * PAD);
  const at = (x: number) => {
    "worklet";
    const p = Math.min(1, Math.max(0, (x - PAD) / inner));
    pos.set(p);
    const v = Math.round(LEVEL_MIN + p * SPAN);
    if (v !== last.get()) { last.set(v); runOnJS(onChange)(v); }
  };
  const pan = Gesture.Pan().minDistance(0).hitSlop({ vertical: 10 })
    .onBegin((e) => { drag.set(true); at(e.x); })
    .onUpdate((e) => { at(e.x); })
    .onFinalize(() => { drag.set(false); pos.set(withTiming(frac(last.get()), { duration: 120 })); });
  const thumb = useAnimatedStyle(() => ({ transform: [{ translateX: pos.get() * inner }] }));
  const fill = useAnimatedStyle(() => ({ width: EDGE + pos.get() * inner })); // to the droplet's centre
  const light = scheme === "light";
  const tier = tierOf(value);
  return (
    <View>
      <GestureDetector gesture={pan}>
        <View testID={testID} collapsable={false} onLayout={(e) => setW(e.nativeEvent.layout.width)} style={styles.hit}
          accessible accessibilityRole="adjustable" accessibilityLabel="Level"
          accessibilityValue={{ min: LEVEL_MIN, max: LEVEL_MAX, now: value, text: `${value}, ${tier.name}` }}
          aria-valuemin={LEVEL_MIN} aria-valuemax={LEVEL_MAX} aria-valuenow={value} aria-valuetext={`${value}, ${tier.name}`}
          accessibilityActions={[{ name: "increment" }, { name: "decrement" }]}
          onAccessibilityAction={(e) => onChange(Math.min(LEVEL_MAX, Math.max(LEVEL_MIN, value + (e.nativeEvent.actionName === "increment" ? 1 : -1))))}>
          <View pointerEvents="none" style={[styles.groove, { backgroundColor: light ? "rgba(35,65,176,0.08)" : "rgba(200,210,255,0.08)", borderColor: light ? "rgba(35,65,176,0.14)" : "rgba(200,210,255,0.16)",
            boxShadow: light ? "inset 0 1px 2px rgba(28,44,96,0.18)" : "inset 0 1px 3px rgba(0,0,20,0.55)" }]}>
            <Animated.View style={[styles.fill, fill]}>
              <LinearGradient colors={light ? ["#7E96F2", colors.ctaFill] : ["#5A86FF", "#A9BCFF"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} />
              <View style={styles.sheen} />
            </Animated.View>
            {TIERS.slice(1).map((t) => <View key={t.name} style={[styles.tick, { left: EDGE + frac(t.from - 0.5) * inner, backgroundColor: light ? "rgba(35,65,176,0.28)" : "rgba(255,255,255,0.3)" }]} />)}
          </View>
          {w ? <Animated.View pointerEvents="none" style={[styles.thumb, thumb]}>
            <DropletLens style={StyleSheet.absoluteFill} pearl={light} accent={light ? colors.ctaFill : "#A9BCFF"} glow={light ? "0 3px 10px rgba(35,65,176,0.3)" : "0 0 14px rgba(110,140,255,0.55), 0 3px 8px rgba(0,0,20,0.5)"} />
          </Animated.View> : null}
        </View>
      </GestureDetector>
      <View pointerEvents="none" style={[styles.names, { paddingHorizontal: PAD }]}>
        {TIERS.map((t) => (
          <T key={t.name} testID={`match-tier-${t.name.toLowerCase()}`} variant="caption" numberOfLines={1}
            style={[styles.name, t.name === tier.name ? { color: colors.text, fontFamily: "Geist-600" } : { color: colors.textTertiary }]}>{t.name}</T>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  hit: { height: 44, justifyContent: "center" },
  groove: { marginHorizontal: PAD - EDGE, height: 12, borderRadius: 6, borderWidth: 1, overflow: "hidden" },
  fill: { position: "absolute", left: 0, top: 0, bottom: 0, borderRadius: 6, overflow: "hidden" },
  sheen: { position: "absolute", left: 0, right: 0, top: 1, height: 3, borderRadius: 2, backgroundColor: "rgba(255,255,255,0.45)" },
  tick: { position: "absolute", top: 2, bottom: 2, width: 1.5, marginLeft: -0.75, borderRadius: 1 },
  thumb: { position: "absolute", left: 0, top: (44 - THUMB) / 2, width: THUMB, height: THUMB },
  names: { flexDirection: "row", marginTop: -2 },
  name: { flex: 1, textAlign: "center", fontSize: 10.5, lineHeight: 13 },
});
