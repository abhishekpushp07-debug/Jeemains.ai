// Floating glass tab bar (pocket t, Revision 2): a blurred capsule with a lens that glides to the active place, and the
// raised Phoenix key in the middle (the old app's placement). Same bar on every platform.
// Phase 63a (JRN-6301/6302): a Liquid Glass pill (real blur, denser tint over the scrolling content), the water-droplet
// lens with its liquid stretch-and-settle, the press squish + glow on every tab, and the Phoenix as a raised droplet.
import { afterPaint } from "@/src/kit/afterPaint";
import type { BottomTabBarProps } from "expo-router/build/layouts/Tabs";
import { useIsFocused } from "expo-router";
import { lazy, Suspense, useEffect, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";
import Animated from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassSurface, tapFeedback } from "@/src/glass/Glass";
import { DropletLens, LiquidMaterial, LiquidOrb, PressGlow, useDroplet, useLiquidPress } from "@/src/glass/liquid";
import { Icon, IconName } from "@/src/icons/Icon";
import { phoenixRaise, TAB_BAR_GAP, TAB_BAR_H, usePhoenixSize } from "@/src/nav/tabSpace";
import { fonts, quizKey, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { SilentBoundary } from "@/src/boot/Stability";

// Phase 102 part 2 (P2): the arena's bar (drawn only while the Quiz tab is open) brought the whole Rapid Fire kit into
// every cold start. It is now loaded 4 s after the tab bar mounts, so it is ready long before a tap on the Phoenix;
// opening the app straight onto Quiz shows it as soon as it arrives (about a third of a second).
type ArenaBarType = typeof import("@/src/rapid/ArenaBar").ArenaBar;
let Arena: ArenaBarType | null = null;
const loadArena = () => import("@/src/rapid/ArenaBar").then((m) => (Arena = m.ArenaBar));
const ArenaLazy = lazy(() => loadArena().then((C) => ({ default: C })));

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
  const [surge, setSurge] = useState(0); // Phase 63d: the portal splashes on press
  const step = w > 0 ? (w - PAD * 2) / state.routes.length : 0;
  const lens = useDroplet(state.index, step);
  const onPhoenix = state.routes[state.index]?.name === PHOENIX_ROUTE;
  useEffect(() => { const t = setTimeout(() => { loadArena().catch(() => undefined); }, 4000); return () => clearTimeout(t); }, []);
  const [arenaBroken, setArenaBroken] = useState(false); // its code failed to load: the normal tab bar stays
  // Phase 13 (REQ-209): the Phoenix opens the Rapid Fire arena, which has its own bar in the old app's placement.
  if (onPhoenix) {
    const home = state.routes.find((r) => r.name === "home");
    const onHome = () => home && navigateToTab(home.key);
    if (!arenaBroken) return <SilentBoundary onError={() => setArenaBroken(true)}>{Arena ? <Arena onHome={onHome} /> : <Suspense fallback={null}><ArenaLazy onHome={onHome} /></Suspense>}</SilentBoundary>;
  }

  return (
    <View pointerEvents="box-none" style={[styles.wrap, { bottom: Math.max(insets.bottom, TAB_BAR_GAP) }]}>
      {/* The bar box is taller than the glass by the Phoenix's raise, so the whole key stays inside it and takes touches. */}
      <View style={[styles.bar, { height: TAB_BAR_H + raise }]}>
        <GlassSurface testID="glass-tab-bar" style={styles.glass} busy sweep />
        <View accessibilityRole="tablist" style={styles.row} onLayout={(e) => setW(e.nativeEvent.layout.width)}>
          {step > 0 ? <Animated.View testID="tab-bar-lens" style={[{ position: "absolute", left: PAD, top: raise + PAD, width: step, height: TAB_BAR_H - PAD * 2 - 2 }, lens]}><DropletLens style={StyleSheet.absoluteFill} /></Animated.View> : null}
          {state.routes.map((route, i) => {
            const meta = META[route.name];
            if (!meta) return null;
            const on = state.index === i;
            const onPress = () => {
              const ev = emitter.emit({ type: "tabPress", target: route.key, canPreventDefault: true });
              // Phase 105 (Q-10501): the press paints first; the tab's screen mounts in the task after that frame
              if (!on && !ev.defaultPrevented) { tapFeedback(); afterPaint(() => navigateToTab(route.key)); }
            };
            const label = <T testID={`tab-${route.name}-label`} variant="caption" tone={on ? "primary" : "secondary"} numberOfLines={1} style={styles.label}>{meta.label}</T>;
            if (route.name === PHOENIX_ROUTE) {
              return (
                <Pressable key={route.key} testID={`tab-${route.name}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} accessibilityLabel="Quiz, Rapid Fire" onPressIn={() => setSurge((n) => n + 1)} onPress={onPress} style={styles.item}>
                  <View style={styles.phoenix}>
                    <PhoenixDroplet size={phoenix}><LiquidOrb testID="tab-quiz-orb" size={phoenix} tone="ruby" level={0.52} speed={1.05} phase={1.1} bubbles={4} surge={surge} paused={!barInView} /></PhoenixDroplet>
                  </View>
                  {/* Phase 36a follow-up: "QUIZ" in gold under the diamond, as in JEELIVE */}
                  <T testID={`tab-${route.name}-label`} variant="caption" numberOfLines={1} style={[styles.label, styles.quiz, { color: quizKey.label[scheme === "dark" ? "dark" : "light"] }, scheme === "dark" && styles.quizGlow]}>QUIZ</T>
                </Pressable>
              );
            }
            return (
              <TabItem key={route.key} name={route.name} label={meta.label} on={on} onPress={onPress}>
                <Icon name={meta.icon ?? "home"} size={meta.icon === "battles" ? 24 : 21} color={on ? colors.onSurface : colors.iconMuted} strokeWidth={on ? 1.7 : 1.5} />
                {label}
              </TabItem>
            );
          })}
        </View>
      </View>
    </View>
  );
}

/** A flat tab: the press squish + glow under the finger on its icon and label (Phase 63a). */
function TabItem({ name, label, on, onPress, children }: { name: string; label: string; on: boolean; onPress: () => void; children: React.ReactNode }) {
  const fx = useLiquidPress();
  return (
    <Pressable testID={`tab-${name}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} accessibilityLabel={label} onPress={onPress} onPressIn={fx.onIn} onPressOut={fx.onOut} style={[styles.item, styles.flat]}>
      <Animated.View style={[styles.press, fx.squish]}>
        <View style={[styles.under, on && styles.magnify]}>{children}</View>
        <PressGlow style={fx.glow} radius={22} />
      </Animated.View>
    </Pressable>
  );
}

/** The raised Phoenix as a glossy droplet: a clear Liquid Glass ring around the approved disc and a specular cap of
 *  light over its top (the disc itself is unchanged). Drawn outside the layout box, so the bar's sizes do not move. */
function PhoenixDroplet({ size, children }: { size: number; children: React.ReactNode }) {
  const ring = size + 10;
  return (
    <View style={{ width: size, height: size }}>
      <View pointerEvents="none" style={[styles.ring, { width: ring, height: ring, borderRadius: ring / 2 }]}><LiquidMaterial radius={ring / 2} /></View>
      {children}
      {/* Phase 63d: the portal orb draws its own glass (arc, glint, rim, inner shadow) */}
    </View>
  );
}

const styles = StyleSheet.create({
  under: { alignItems: "center", gap: 3 },
  magnify: { transform: [{ scale: 1.08 }] },
  dot: { position: "absolute", width: 10, height: 6, borderRadius: 5, backgroundColor: "rgba(255,255,255,0.85)", transform: [{ rotate: "-30deg" }] },
  press: { alignItems: "center", gap: 3, paddingHorizontal: 8, paddingTop: 4, borderRadius: 22 },
  ring: { position: "absolute", left: -5, top: -5 },
  cap: { position: "absolute", left: 4, top: 4, overflow: "hidden" },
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
