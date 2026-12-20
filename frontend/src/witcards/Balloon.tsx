// Phase 59 (REQ-1244, REQ-1245): the balloon buttons. A glossy round pill with a soft inner highlight, a gentle glow
// when on, and a tiny pop when saved (Reduce Motion: no pop).
import { LinearGradient } from "expo-linear-gradient";
import { Platform, Pressable, type StyleProp, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { useAnimatedStyle, useReducedMotion, useSharedValue, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { tapFeedback } from "@/src/glass/Glass";
import { PressGlow, useLiquidPress } from "@/src/glass/liquid";
import { Icon, type IconName } from "@/src/icons/Icon";
import { type Hue, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function Balloon({ testID, icon, label, on, hue, onPress, pop, round, dot }: { testID?: string; icon: IconName; label: string; on?: boolean; hue: Hue; onPress: () => void; pop?: boolean; round?: boolean; dot?: boolean }) {
  const { colors, scheme } = useTheme();
  const s = useSharedValue(1);
  const still = useReducedMotion();
  const a = useAnimatedStyle(() => ({ transform: [{ scale: s.get() }] }));
  const fx = useLiquidPress(); // Phase 63b: the droplet press (squish + glow) on top of the save pop
  const press = () => {
    tapFeedback();
    if (pop && !on && !still) s.set(withSequence(withTiming(1.12, { duration: 110 }), withSpring(1, { damping: 9, stiffness: 260 })));
    onPress();
  };
  return <Animated.View style={[a, styles.wrap, on ? { shadowColor: hue.stroke, shadowOpacity: 0.55, shadowRadius: 12, shadowOffset: { width: 0, height: 0 }, elevation: 6 } : null]}>
    <Animated.View style={fx.squish}><Pressable testID={testID} onPress={press} accessibilityRole={on !== undefined ? "switch" : "button"} accessibilityLabel={label} accessibilityState={on !== undefined ? { checked: !!on } : undefined} aria-checked={on}
      onPressIn={fx.onIn} onPressOut={fx.onOut} hitSlop={6} style={[styles.pill, round && styles.round, { borderColor: on ? hue.stroke : colors.borderStrong }]}>
      <LinearGradient colors={on ? [hue.wash, hue.stroke] : [colors.surfaceTertiary, colors.surfaceSecondary]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
      <LinearGradient pointerEvents="none" colors={scheme === "dark" ? ["rgba(255,255,255,0.12)", "rgba(255,255,255,0)"] : ["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.shine} />
      <Icon name={icon} size={round ? 20 : 16} color={on ? colors.text : hue.ink} />
      {round ? null : <T variant="label" numberOfLines={1} style={{ color: colors.text }}>{label}</T>}
      <PressGlow style={fx.glow} radius={24} />
      {dot ? <View testID={testID ? `${testID}-more` : undefined} style={[styles.dot, { backgroundColor: hue.stroke, borderColor: colors.surface }]} /> : null}
    </Pressable></Animated.View>
  </Animated.View>;
}

// Phase 62-UI (REQ-1289..1295): the Important blood red. Base, light edge, deep; navy headings take the brighter edge.
export const BLOOD = { base: "#8A0B12", light: "#C3141F", deep: "#5C0509", navy: "#F24B55" } as const;
/** The blood-red heading ink for the current look (light: base, navy: #F24B55). */
export const bloodInk = (scheme: string) => (scheme === "light" ? BLOOD.base : BLOOD.navy);
/** The glossy blood-red fill: a vertical gradient light -> base -> deep plus a soft white top highlight (18 %).
 *  Fills its parent unless `style` places it (then the style must position it). */
export function BloodGloss({ style, testID }: { style?: StyleProp<ViewStyle>; testID?: string }) {
  return <View testID={testID} pointerEvents="none" style={style ?? StyleSheet.absoluteFill}>
    <LinearGradient colors={[BLOOD.light, BLOOD.base, BLOOD.deep]} locations={[0, 0.55, 1]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
    <LinearGradient colors={["rgba(255,255,255,0.18)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.gloss} />
  </View>;
}

const styles = StyleSheet.create({
  gloss: { position: "absolute", left: 0, right: 0, top: 0, height: "52%" },
  pill: { minHeight: 48, minWidth: 48, paddingHorizontal: 12, borderRadius: 24, borderWidth: 1, overflow: "hidden", flexDirection: "row", alignItems: "center", gap: 5,
    ...(Platform.OS === "web" ? { cursor: "pointer" } as object : {}) },
  wrap: { borderRadius: 24 },
  round: { width: 44, height: 48, minWidth: 44, borderRadius: 24, paddingHorizontal: 0, justifyContent: "center" },
  dot: { position: "absolute", top: 7, right: 9, width: 8, height: 8, borderRadius: 4, borderWidth: 1 }, // a badge: it never widens the pill
  shine: { position: "absolute", left: 10, right: 10, top: 1, height: "48%", borderTopLeftRadius: 22, borderTopRightRadius: 22, borderBottomLeftRadius: 12, borderBottomRightRadius: 12 }, // the glossy highlight (white fading out), same in both themes
});
