// Mission tab (Phase 120b, REQ-12011..12014): the title "Mission" on the left, Profile + Settings at the top-right, the
// founder's request card first, then the student's existing streak / progress summary when there is one (no new
// mission system in this phase).
import { ScrollView, StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard } from "@/src/glass/Glass";
import { useAuth } from "@/src/jl/auth";
import { useGameProfile } from "@/src/jl/components/game";
import { Screen } from "@/src/layout/Screen";
import { FounderCard } from "@/src/mission/FounderCard";
import { useMotion } from "@/src/motion/MotionProvider";
import { TopButtons } from "@/src/nav/TopButtons";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useWaterHue, WaterWash } from "@/src/tint/water";
import { T } from "@/src/type/Text";

export default function Mission() {
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const wHue = useWaterHue();
  const { reduceMotion } = useMotion();
  const p = useGameProfile(useAuth().user?.id).data;
  const stats = p && p.sessions > 0 ? [["Streak", `${p.streak} din`], ["Rounds", String(p.sessions)], ["Sahi cards", String(p.cards_correct)]] : null;
  return (
    <Screen testID="mission-screen">
      <WaterWash inside />
      <View style={[styles.header, { paddingTop: insets.top + 12 }]}>
        <T testID="mission-title" variant="display" accessibilityRole="header">Mission</T>
        <TopButtons id="mission" />
      </View>
      <ScrollView testID="mission-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingBottom: pad }]}>
        <Animated.View entering={reduceMotion ? undefined : FadeInDown.duration(320)}><FounderCard /></Animated.View>
        {stats ? (
          <GlassCard testID="mission-progress" style={styles.stats} tint={wHue}>
            {stats.map(([k, v]) => (
              <View key={k} style={styles.stat}>
                <T testID={`mission-progress-${k.toLowerCase().replace(" ", "-")}`} variant="headline">{v}</T>
                <T variant="caption" tone="tertiary">{k}</T>
              </View>
            ))}
          </GlassCard>
        ) : null}
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  header: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingHorizontal: 20, paddingBottom: 12, width: "100%", maxWidth: 640, alignSelf: "center" },
  body: { paddingHorizontal: 20, paddingTop: 4, gap: 16, width: "100%", maxWidth: 640, alignSelf: "center" },
  stats: { flexDirection: "row", justifyContent: "space-around", paddingVertical: 16 },
  stat: { alignItems: "center", gap: 2 },
});
