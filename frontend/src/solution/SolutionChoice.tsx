import React, { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withTiming } from "react-native-reanimated";
import { Icon, Press, T } from "@/src/components/ui";
import { colors, radius, space } from "@/src/theme";

const TRACK = 64, KNOB = 30, PAD = 3;

/** Get Ready, on a paper where the website offers Solution: a teal card, a royal-blue choice row and a
 *  baby-pink switch (owner, 9 Dec 2026). Shows the student's choice (on by default) and the website's
 *  rule lines. Off: every question's Solution button stays grey for this paper. */
export function SolutionChoice({ lines, on, onChange }: { lines: string[]; on: boolean; onChange: (on: boolean) => void }) {
  const reduced = useReducedMotion();
  const x = useSharedValue(on ? TRACK - KNOB - 2 * PAD : 0);
  useEffect(() => { x.set(withTiming(on ? TRACK - KNOB - 2 * PAD : 0, { duration: reduced ? 0 : 180 })); }, [on, reduced, x]);
  const knob = useAnimatedStyle(() => ({ transform: [{ translateX: x.value }] }));
  return (
    <LinearGradient testID="get-ready-solution-choice" colors={[colors.custom_tileTeal, colors.custom_tileTealDeep]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.card}>
      <View style={styles.head}>
        <Icon name="lightbulb-on-outline" size={17} color={colors.custom_tileTealLine} />
        <T w="heavy" size={11} color={colors.custom_tileTealLine} style={styles.kicker}>IS PAPER MEIN SOLUTION BUTTON</T>
      </View>
      <T testID="get-ready-solution-choice-question" w="heavy" size={19} color={colors.onBrand}>Kya sawaalon par Solution dekhna hai?</T>
      <Press testID="get-ready-solution-toggle" accessibilityRole="switch" accessibilityState={{ checked: on }} accessibilityLabel="Sawaalon par Solution dekhna hai"
        onPress={() => onChange(!on)} scaleTo={0.98} style={[styles.toggle, on ? styles.toggleOn : styles.toggleOff]}>
        <View style={styles.grow}>
          <T testID="get-ready-solution-choice-label" w="heavy" size={16} color={colors.onBrand}>{on ? "Haan, dekhne hain" : "Nahi dekhne"}</T>
          <T size={12} color={colors.custom_solRoyalSoft}>{on ? "Har sawaal par Solution button rahega" : "Solution button grey rahega, khulega nahi"}</T>
        </View>
        <View style={[styles.track, on ? styles.trackOn : styles.trackOff]}>
          <Animated.View style={[styles.knob, knob]}>
            <Icon name={on ? "check" : "close"} size={16} color={on ? colors.custom_solRoyal : colors.custom_solInkSoft} />
          </Animated.View>
        </View>
      </Press>
      {on ? lines.map((line, i) => <View key={i} style={styles.line}>
        <T w="heavy" size={12.5} color={colors.custom_tileTealLine}>{i + 1}.</T>
        <T testID={`get-ready-solution-choice-line-${i}`} size={13} color={colors.custom_tileTealSoft} style={styles.grow}>{line}</T>
      </View>) : <T testID="get-ready-solution-choice-off" size={13} color={colors.custom_tileTealSoft}>Is paper mein kisi sawaal ka solution nahi khulega. Solution result mein milega.</T>}
      <View style={styles.final}>
        <Icon name="lock-outline" size={14} color={colors.custom_tileTealLine} />
        <T w="semibold" size={12} color={colors.custom_tileTealLine} style={styles.grow}>Paper shuru hone ke baad yeh badal nahi sakta.</T>
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  card: { gap: space.md, padding: space.lg, borderRadius: 20 },
  head: { flexDirection: "row", alignItems: "center", gap: 8 },
  kicker: { flex: 1, letterSpacing: 1.4 },
  toggle: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 64, paddingVertical: space.sm, paddingHorizontal: space.md, borderRadius: 16, borderWidth: 1 },
  toggleOn: { backgroundColor: colors.custom_solRoyal, borderColor: colors.custom_solRoyalLine },
  toggleOff: { backgroundColor: colors.custom_solRoyalDeep, borderColor: colors.custom_solRoyal },
  grow: { flex: 1, minWidth: 0 },
  track: { width: TRACK, height: KNOB + 2 * PAD, padding: PAD, borderRadius: radius.pill, borderWidth: 1 },
  trackOn: { backgroundColor: colors.custom_solPinkDeep, borderColor: colors.custom_solPink },
  trackOff: { backgroundColor: colors.custom_solPink, borderColor: colors.custom_solPinkDeep },
  knob: { width: KNOB, height: KNOB - 2, borderRadius: radius.pill, backgroundColor: colors.onBrand, alignItems: "center", justifyContent: "center" },
  line: { flexDirection: "row", gap: 6 },
  final: { flexDirection: "row", alignItems: "center", gap: 6 },
});
