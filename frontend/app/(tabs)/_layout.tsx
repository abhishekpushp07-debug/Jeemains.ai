// Five places, in the old app's order (Revision 2): Home, Rank, the raised Phoenix "Quiz", Battles, Mission.
// Wit Cards' own floating glass bar on every platform (iOS 26+ included), so the Phoenix always shows.
import { Redirect, Tabs, useIsFocused } from "expo-router";
import { lazy, Suspense, useEffect, useState } from "react";
import { Platform, View } from "react-native";
import { LiquidTarget, LiquidTargetProvider } from "@/src/glass/liquid";
import { Screen } from "@/src/layout/Screen";
import { GlassTabBar } from "@/src/nav/GlassTabBar";
import { TabTheme, usePrefs } from "@/src/prefs/PrefsProvider";
import { RouteError, SilentBoundary } from "@/src/boot/Stability";
import { useAfterFirstPaint } from "@/src/witcards/SubjectArt";

// Phase 102 part 2 (P2): the challenge banner and the Cup Night reminder are overlays that show nothing at launch; with
// them came the whole Rapid Fire kit (its theme, sounds, the 180 KB icon font map) into every cold start. They now load
// a few seconds after Home's first paint - the same components, mounted ~3 s later at launch only.
const ChallengeBanner = lazy(() => import("@/src/duel/ChallengeBanner").then((m) => ({ default: m.ChallengeBanner })));
const NightReminder = lazy(() => import("@/src/cup/NightReminder").then((m) => ({ default: m.NightReminder })));

function Overlays() {
  const painted = useAfterFirstPaint();
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (!painted) return;
    const t = setTimeout(() => setOn(true), 2500); // after Home's own first work (tiles, art), not racing it
    return () => clearTimeout(t);
  }, [painted]);
  return on ? <SilentBoundary><Suspense fallback={null}><ChallengeBanner /><NightReminder /></Suspense></SilentBoundary> : null;
}

// Phase 102 (REQ-10201): a tab screen that throws shows "Something went wrong · Retry"
export function ErrorBoundary(props: { error: Error; retry: () => Promise<void> }) {
  return <RouteError {...props} />;
}

const TAB_OPTIONS = { headerShown: false, sceneStyle: { backgroundColor: "transparent" }, animation: "none", freezeOnBlur: true /* Phase 105 (pocket 4): a hidden tab never re-renders */ } as const;
// Phase 105 part 2 (Q-10508): on the web a hidden tab was display: none, so coming back (Mission -> Home: a 469-488 ms task)
// re-styled and re-laid-out the whole screen. A hidden tab now stays attached with content-visibility: hidden: not
// painted, not hit-tested, not read aloud, and its layout is kept, so showing it again is cheap. Same frames.
const WEB_KEEP = Platform.OS === "web";
const HIDDEN_SCENE = { contentVisibility: "hidden" } as object;
function TabScene({ children }: { children: React.ReactNode }) {
  const focused = useIsFocused();
  if (!WEB_KEEP) return <>{children}</>;
  return <View style={[{ flex: 1 }, !focused && HIDDEN_SCENE]}>{children}</View>;
}

export default function TabsLayout() {
  const { ready, exam } = usePrefs();
  if (!ready) return <Screen />;
  if (!exam) return <Redirect href="/choose" />;

  return (
    <LiquidTargetProvider>
    {/* Phase 63a: on Android each tab screen is the blur target of the floating Liquid Glass bar (no-op elsewhere) */}
    <Tabs tabBar={(p) => <GlassTabBar {...p} />} screenLayout={({ children, route }) => <TabScene><TabTheme tab={route.name}><LiquidTarget>{children}</LiquidTarget></TabTheme></TabScene>} detachInactiveScreens={!WEB_KEEP} screenOptions={TAB_OPTIONS}>
      <Tabs.Screen name="home" options={{ title: "Home" }} />
      <Tabs.Screen name="rank" options={{ title: "Rank" }} />
      <Tabs.Screen name="quiz" options={{ title: "Quiz" }} />
      <Tabs.Screen name="battles" options={{ title: "Battles" }} />
      <Tabs.Screen name="mission" options={{ title: "Mission" }} />
    </Tabs>
    <Overlays />
    </LiquidTargetProvider>
  );
}
