// Phase 59 (REQ-1244, REQ-1245): the balloon buttons. A glossy round pill with a soft inner highlight, a gentle glow
// when on, and a tiny pop when saved (Reduce Motion: no pop).
import { LinearGradient } from "expo-linear-gradient";
import { Platform, Pressable, StyleSheet, View } from "react-native";
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { tapFeedback } from "@/src/glass/Glass";
import { Icon, type IconName } from "@/src/icons/Icon";
import { type Hue, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function Balloon({ testID, icon, label, on, hue, onPress, pop, round, dot }: { testID?: string; icon: IconName; label: string; on?: boolean; hue: Hue; onPress: () => void; pop?: boolean; round?: boolean; dot?: boolean }) {
  const { colors, scheme } = useTheme();
  const s = useSharedValue(1);
  const still = useReducedMotion();
  const a = useAnimatedStyle(() => ({ transform: [{ scale: s.get() }] }));
  const press = () => {
    tapFeedback();
    if (pop && !on && !still) s.set(withSequence(withTiming(1.12, { duration: 110 }), withSpring(1, { damping: 9, stiffness: 260 })));
    onPress();
  };
  return <Animated.View style={[a, styles.wrap, on ? { shadowColor: hue.stroke, shadowOpacity: 0.55, shadowRadius: 12, shadowOffset: { width: 0, height: 0 }, elevation: 6 } : null]}>
    <Pressable testID={testID} onPress={press} accessibilityRole={on !== undefined ? "switch" : "button"} accessibilityLabel={label} accessibilityState={on !== undefined ? { checked: !!on } : undefined} aria-checked={on}
      hitSlop={6} style={[styles.pill, round && styles.round, { borderColor: on ? hue.stroke : colors.borderStrong }]}>
      <LinearGradient colors={on ? [hue.wash, hue.stroke] : [colors.surfaceTertiary, colors.surfaceSecondary]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
      <LinearGradient pointerEvents="none" colors={scheme === "dark" ? ["rgba(255,255,255,0.12)", "rgba(255,255,255,0)"] : ["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.shine} />
      <Icon name={icon} size={round ? 20 : 16} color={on ? colors.text : hue.ink} />
      {round ? null : <T variant="label" numberOfLines={1} style={{ color: colors.text }}>{label}</T>}
      {dot ? <View testID={testID ? `${testID}-more` : undefined} style={[styles.dot, { backgroundColor: hue.stroke, borderColor: colors.surface }]} /> : null}
    </Pressable>
  </Animated.View>;
}

const styles = StyleSheet.create({
  pill: { minHeight: 48, minWidth: 48, paddingHorizontal: 12, borderRadius: 24, borderWidth: 1, overflow: "hidden", flexDirection: "row", alignItems: "center", gap: 5,
    ...(Platform.OS === "web" ? { cursor: "pointer" } as object : {}) },
  wrap: { borderRadius: 24 },
  round: { width: 44, height: 48, minWidth: 44, borderRadius: 24, paddingHorizontal: 0, justifyContent: "center" },
  dot: { position: "absolute", top: 7, right: 9, width: 8, height: 8, borderRadius: 4, borderWidth: 1 }, // a badge: it never widens the pill
  shine: { position: "absolute", left: 10, right: 10, top: 1, height: "48%", borderTopLeftRadius: 22, borderTopRightRadius: 22, borderBottomLeftRadius: 12, borderBottomRightRadius: 12 }, // the glossy highlight (white fading out), same in both themes
});
