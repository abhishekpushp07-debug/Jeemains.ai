import { useCallback, useEffect } from "react";
// Home (Revision 2, the old app's placement; Revision 3 adds the big cards): header, greeting, Stories row, "Explore",
// the 2×2 grid, then Rank's three big cards — Cut off, Rank World, Target marks — in that order. Home scrolls; the bar
// stays in view. (The countdown, Dream college and share cards in src/home/BigCards.tsx are kept, off Home.)
// Phase 39b: the Dream ring leads the Stories row for NEET too (a medical Dream college).
import { afterPaint } from "@/src/kit/afterPaint";
import { AfterPaint } from "@/src/kit/AfterPaint";
import { markHomeReady } from "@/src/perf/meter";
import { premount, premountNav, stopPremount } from "@/src/nav/premount";
import { useFocusEffect, useNavigationContainerRef } from "expo-router";
import { useRouter } from "expo-router";
import { BackHandler, Platform, ToastAndroid, useWindowDimensions, View } from "react-native";
import Animated, { FadeInDown, useAnimatedScrollHandler, useSharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { ExploreGrid } from "@/src/explore/ExploreGrid";
import { Greeting } from "@/src/home/Greeting";
import { HomeBackdrop } from "@/src/home/HomeBackdrop";
import { HomeHeader } from "@/src/home/HomeHeader";
import { FeatureCard, IconCircle } from "@/src/home/FeatureCard";
import { useHomeConfig } from "@/src/home/homeConfig";
import { Reveal } from "@/src/home/Reveal";
import { StoriesRow } from "@/src/home/StoriesRow";
import { Screen } from "@/src/layout/Screen";
import { LOOPS, useMotion } from "@/src/motion/MotionProvider";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { RANK_TOOLS, RankToolId } from "@/src/rank/rankTools";
import { T } from "@/src/type/Text";

// Phase 141: each card's art is a soft circle with a monochrome line icon (was a glossy 3D glass object)
const ART: Record<RankToolId, (size: number) => React.ReactNode> = {
  cutoff: (s) => <IconCircle icon="rank" size={s} />,
  world: (s) => <IconCircle icon="globe" size={s} />,
  target: (s) => <IconCircle icon="target" size={s} />,
};


// Phase 109 (REQ-10909): on Android, Back on Home exits only on a second press within 2 s (open sheets close first: every
// Modal has onRequestClose; other tabs go back to Home through the tab navigator's firstRoute behaviour).
function useDoubleBackToExit() {
  const router = useRouter();
  useFocusEffect(useCallback(() => {
    if (Platform.OS !== "android") return;
    let last = 0;
    const sub = BackHandler.addEventListener("hardwareBackPress", () => {
      if (router.canGoBack()) return false;
      const now = Date.now();
      if (now - last < 2000) return false;
      last = now;
      ToastAndroid.show("Exit karne ke liye phir se Back dabao", ToastAndroid.SHORT);
      return true;
    });
    return () => sub.remove();
  }, [router]));
}

export default function Home() {
  useDoubleBackToExit();
  useEffect(() => afterPaint(markHomeReady), []);
// Phase 106: the speed meter's start sample (S1 / S2)
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const { exam } = usePrefs();
  const { animate } = useMotion();
  const { stories } = useHomeConfig();
  const router = useRouter();
  const scrollY = useSharedValue(0);
  const viewH = useSharedValue(0);
  const cardsY = useSharedValue(0);
  const onScroll = useAnimatedScrollHandler((e) => { scrollY.value = e.contentOffset.y; });
  const ex = exam ?? "JEE";
  // Phase 106 part 3: while Home sits idle, pre-build the screens its tiles and bubbles open (src/nav/premount.ts)
  const navRef = useNavigationContainerRef();
  useFocusEffect(useCallback(() => {
    premountNav(navRef as never);
    premount(ex === "NEET" ? ["/subject/biology?group=botany", "/colleges", "/formula", "/battles"] : ["/subject/physics", "/colleges", "/match", "/formula", "/battles"]); // 120b (Q-12002): Battles last
    return stopPremount;
  }, [ex, navRef]));
  const pad = useTabContentPad();
  const compact = width < 370 || height < 760;
  // Phase 103 (fold / tablet): from 600 px wide Home is a centred column (720; 840 on big tablets; 1000 on a wide
  // landscape), the droplet background filling the whole screen around it. Pure arithmetic on the window size, so a
  // fold / unfold / rotate re-lays in the same frame.
  const wide = width >= 600;
  const shelf = width > height && width >= 1100;
  const colW = wide ? Math.min(width - 48, shelf ? 1000 : width >= 1000 ? 840 : 720) : width;
  const side = wide ? 24 : compact ? 18 : 20;
  const inner = colW - side * 2;
  const enter = (i: number) => (animate && LOOPS ? FadeInDown.duration(420).delay(i * 60) : undefined); // P133b: no entrance stagger

  return (
    <Screen testID="home-screen">
      <HomeBackdrop />
      <View style={{ paddingTop: insets.top + 6, paddingHorizontal: side, width: colW, alignSelf: "center" }}>
        <HomeHeader compact={compact} />
      </View>
      <Animated.ScrollView testID="home-scroll" onScroll={onScroll} scrollEventThrottle={16} onLayout={(e) => { viewH.value = e.nativeEvent.layout.height; }} showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: side, width: colW, alignSelf: "center", paddingTop: compact ? 10 : 22, paddingBottom: pad }}>
        {/* phase 103: the lighter background's centre is clean, so the greeting needs no wash (measured ≥ 7:1 without it) */}
        <Animated.View entering={enter(0)} testID="home-greeting-wash">
          <Greeting compact={compact} />
        </Animated.View>
        <Animated.View entering={enter(1)} style={{ marginTop: compact ? 18 : 28 }}>
          <StoriesRow stories={stories[ex]} width={inner} bleed={side + (width - colW) / 2} dream />
        </Animated.View>
        <Animated.View entering={enter(2)} style={{ marginTop: compact ? 22 : 30, gap: compact ? 10 : 14 }}>
          {/* Phase 141 (REQ-14105): a quiet grey, uppercase, letter-spaced section label */}
          <T testID="home-explore-label" variant="eyebrow" tone="tertiary" accessibilityRole="header" style={{ letterSpacing: 1.8, fontSize: 12, lineHeight: 16, textTransform: "uppercase" }}>Explore</T>
          <ExploreGrid exam={ex} compact={compact} width={inner} wideShelf={shelf} />
        </Animated.View>
        <View testID="home-big-cards" onLayout={(e) => { cardsY.value = e.nativeEvent.layout.y; }} style={{ marginTop: compact ? 22 : 30, gap: compact ? 12 : 16 }}>
          {/* Phase 105 part 2 (Q-10508): the three Rank cards (below the fold, with their art) mount one frame after Home's first frame */}
          <AfterPaint idle={1200}>{RANK_TOOLS.map((t) => (
            <Reveal key={t.id} scrollY={scrollY} viewH={viewH} offsetY={cardsY}>
              <FeatureCard testID={`rank-card-${t.id}`} compact={compact} eyebrow="Rank" title={t.title} subtitle={t.line(ex)} art={ART[t.id](compact ? 76 : 88)} onPress={() => afterPaint(() => router.navigate({ pathname: "/rank", params: { tool: t.id } }))} />
            </Reveal>
          ))}</AfterPaint>
        </View>
      </Animated.ScrollView>
    </Screen>
  );
}
