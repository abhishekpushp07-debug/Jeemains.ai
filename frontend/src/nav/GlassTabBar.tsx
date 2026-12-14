// Floating glass tab bar (pocket t, Revision 2): a blurred capsule with a lens that glides to the active place, and the
// raised Phoenix key in the middle (the old app's placement). Same bar on every platform.
import type { BottomTabBarProps } from "expo-router/build/layouts/Tabs";
import { useIsFocused } from "expo-router";
import { useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import Animated from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassSurface, Lens, tapFeedback, useLensSlide } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { phoenixRaise, TAB_BAR_GAP, TAB_BAR_H, usePhoenixSize } from "@/src/nav/tabSpace";
import { DiamondKey } from "@/src/objects/DiamondKey";
import { ArenaBar } from "@/src/rapid/ArenaBar";
import { fonts, quizKey, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

// Five places in the old app's order (Revision 2): Home, Rank, the raised Phoenix "Quiz", Battles, Mission.
const META: Record<string, { label: string; icon?: IconName }> = {
  home: { label: "Home", icon: "home" },
  rank: { label: "Rank", icon: "rank" },
  quiz: { label: "Quiz" },
  battles: { label: "Battles", icon: "battles" },
  mission: { label: "Mission", icon: "mission" },
};
const PHOENIX_ROUTE = "quiz";
const PAD = 5;

export function GlassTabBar({ state, emitter, navigateToTab }: BottomTabBarProps) {
  const { colors, scheme } = useTheme();
  const insets = useSafeAreaInsets();
  const phoenix = usePhoenixSize();
  const barInView = useIsFocused(); // false while a pushed page (Me, a subject, Colleges) covers the bar
  const raise = phoenixRaise(phoenix);
  const [w, setW] = useState(0);
  const step = w > 0 ? (w - PAD * 2) / state.routes.length : 0;
  const lens = useLensSlide(state.index, step);
  const onPhoenix = state.routes[state.index]?.name === PHOENIX_ROUTE;
  // Phase 13 (REQ-209): the Phoenix opens the Rapid Fire arena, which has its own bar in the old app's placement.
  if (onPhoenix) {
    const home = state.routes.find((r) => r.name === "home");
    return <ArenaBar onHome={() => home && navigateToTab(home.key)} />;
  }

  return (
    <View pointerEvents="box-none" style={[styles.wrap, { bottom: Math.max(insets.bottom, TAB_BAR_GAP) }]}>
      {/* The bar box is taller than the glass by the Phoenix's raise, so the whole key stays inside it and takes touches. */}
      <View style={[styles.bar, { height: TAB_BAR_H + raise }]}>
        <GlassSurface testID="glass-tab-bar" style={styles.glass} />
        <View accessibilityRole="tablist" style={styles.row} onLayout={(e) => setW(e.nativeEvent.layout.width)}>
          {step > 0 ? <Animated.View style={[{ position: "absolute", left: PAD, top: raise + PAD, width: step, height: TAB_BAR_H - PAD * 2 - 2, opacity: onPhoenix ? 0 : 1 }, lens]}><Lens style={StyleSheet.absoluteFill} /></Animated.View> : null}
          {state.routes.map((route, i) => {
            const meta = META[route.name];
            if (!meta) return null;
            const on = state.index === i;
            const onPress = () => {
              const ev = emitter.emit({ type: "tabPress", target: route.key, canPreventDefault: true });
              if (!on && !ev.defaultPrevented) { tapFeedback(); navigateToTab(route.key); }
            };
            const label = <T testID={`tab-${route.name}-label`} variant="caption" tone={on ? "primary" : "secondary"} numberOfLines={1} style={styles.label}>{meta.label}</T>;
            if (route.name === PHOENIX_ROUTE) {
              return (
                <Pressable key={route.key} testID={`tab-${route.name}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} accessibilityLabel="Quiz, Rapid Fire" onPress={onPress} style={styles.item}>
                  <View style={styles.phoenix}>
                    <DiamondKey size={phoenix} active={on} running={barInView} />
                  </View>
                  {/* Phase 36a follow-up: "QUIZ" in gold under the diamond, as in JEELIVE */}
                  <T testID={`tab-${route.name}-label`} variant="caption" numberOfLines={1} style={[styles.label, styles.quiz, { color: quizKey.label[scheme === "dark" ? "dark" : "light"] }, scheme === "dark" && styles.quizGlow]}>QUIZ</T>
                </Pressable>
              );
            }
            return (
              <Pressable key={route.key} testID={`tab-${route.name}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} accessibilityLabel={meta.label} onPress={onPress} style={[styles.item, styles.flat]}>
                <Icon name={meta.icon ?? "home"} size={meta.icon === "battles" ? 24 : 21} color={on ? colors.onSurface : colors.iconMuted} strokeWidth={on ? 1.7 : 1.5} />
                {label}
              </Pressable>
            );
          })}
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { position: "absolute", left: 0, right: 0, alignItems: "center", paddingHorizontal: 14 },
  bar: { width: "100%", maxWidth: 400 },
  glass: { position: "absolute", left: 0, right: 0, bottom: 0, height: TAB_BAR_H },
  row: { flex: 1, flexDirection: "row", paddingHorizontal: PAD },
  item: { flex: 1, minWidth: 0, alignItems: "center", justifyContent: "flex-end", gap: 3, paddingBottom: 9 },
  flat: { height: TAB_BAR_H, alignSelf: "flex-end" },
  phoenix: { marginBottom: 3 },
  label: { fontSize: 11, lineHeight: 14 },
  quiz: { fontFamily: fonts.bold, letterSpacing: 0.6 },
  quizGlow: { textShadowColor: quizKey.labelGlow, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 6 },
});
