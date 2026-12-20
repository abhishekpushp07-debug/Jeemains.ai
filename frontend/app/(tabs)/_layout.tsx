// Five places, in the old app's order (Revision 2): Home, Rank, the raised Phoenix "Quiz", Battles, Mission.
// Wit Cards' own floating glass bar on every platform (iOS 26+ included), so the Phoenix always shows.
import { Redirect, Tabs } from "expo-router";

import { NightReminder } from "@/src/cup/NightReminder";
import { ChallengeBanner } from "@/src/duel/ChallengeBanner";
import { LiquidTarget, LiquidTargetProvider } from "@/src/glass/liquid";
import { Screen } from "@/src/layout/Screen";
import { GlassTabBar } from "@/src/nav/GlassTabBar";
import { usePrefs } from "@/src/prefs/PrefsProvider";

export default function TabsLayout() {
  const { ready, exam } = usePrefs();
  if (!ready) return <Screen />;
  if (!exam) return <Redirect href="/choose" />;

  return (
    <LiquidTargetProvider>
    {/* Phase 63a: on Android each tab screen is the blur target of the floating Liquid Glass bar (no-op elsewhere) */}
    <Tabs tabBar={(p) => <GlassTabBar {...p} />} screenLayout={({ children }) => <LiquidTarget>{children}</LiquidTarget>} screenOptions={{ headerShown: false, sceneStyle: { backgroundColor: "transparent" }, animation: "none" }}>
      <Tabs.Screen name="home" options={{ title: "Home" }} />
      <Tabs.Screen name="rank" options={{ title: "Rank" }} />
      <Tabs.Screen name="quiz" options={{ title: "Quiz" }} />
      <Tabs.Screen name="battles" options={{ title: "Battles" }} />
      <Tabs.Screen name="mission" options={{ title: "Mission" }} />
    </Tabs>
    <ChallengeBanner />
    <NightReminder />
    </LiquidTargetProvider>
  );
}
