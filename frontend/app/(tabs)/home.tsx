// Home (Revision 2, the old app's placement; Revision 3 adds the big cards): header, greeting, Stories row, "Explore",
// the 2×2 grid, then Rank's three big cards — Cut off, Rank World, Target marks — in that order. Home scrolls; the bar
// stays in view. (The countdown, Dream college and share cards in src/home/BigCards.tsx are kept, off Home.)
// Phase 39b: the Dream ring leads the Stories row for NEET too (a medical Dream college).
import { useRouter } from "expo-router";
import { useWindowDimensions, View } from "react-native";
import Animated, { FadeInDown, useAnimatedScrollHandler, useSharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { ExploreGrid } from "@/src/explore/ExploreGrid";
import { Greeting } from "@/src/home/Greeting";
import { HomeBackdrop } from "@/src/home/HomeBackdrop";
import { HomeHeader } from "@/src/home/HomeHeader";
import { FeatureCard } from "@/src/home/FeatureCard";
import { useHomeConfig } from "@/src/home/homeConfig";
import { Reveal } from "@/src/home/Reveal";
import { StoriesRow } from "@/src/home/StoriesRow";
import { Screen } from "@/src/layout/Screen";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { GlassDial, GlassStack, GlassTarget } from "@/src/objects/GlassObjects";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { RANK_TOOLS, RankToolId } from "@/src/rank/rankTools";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

// Phase 36a: the Rank cards in coloured glass (layout and words unchanged).
const SKIN = { cutoff: "teal", world: "blood", target: "orange" } as const;
const ART: Record<RankToolId, (size: number) => React.ReactNode> = {
  cutoff: (s) => <GlassStack size={s} />,
  world: (s) => <GlassDial size={s} />,
  target: (s) => <GlassTarget size={s} />,
};

// a white veil in light mode only (the text over it is the theme's), so a literal; alpha found by l2_contrast (lowest ≥ 4.5)
const WASH = { alignSelf: "flex-start", marginHorizontal: -10, paddingHorizontal: 10, paddingVertical: 2, borderRadius: 18, backgroundColor: "rgba(255,255,255,0.22)" } as const;

export default function Home() {
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const { exam } = usePrefs();
  const { scheme } = useTheme();
  const { animate } = useMotion();
  const { stories } = useHomeConfig();
  const router = useRouter();
  const scrollY = useSharedValue(0);
  const viewH = useSharedValue(0);
  const cardsY = useSharedValue(0);
  const onScroll = useAnimatedScrollHandler((e) => { scrollY.value = e.contentOffset.y; });
  const ex = exam ?? "JEE";
  const pad = useTabContentPad();
  const compact = width < 370 || height < 760;
  const side = compact ? 18 : 20;
  const enter = (i: number) => (animate ? FadeInDown.duration(420).delay(i * 60) : undefined);

  return (
    <Screen testID="home-screen">
      <HomeBackdrop />
      <View style={{ paddingTop: insets.top + 6, paddingHorizontal: side }}>
        <HomeHeader compact={compact} />
      </View>
      <Animated.ScrollView testID="home-scroll" onScroll={onScroll} scrollEventThrottle={16} onLayout={(e) => { viewH.value = e.nativeEvent.layout.height; }} showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: side, paddingTop: compact ? 10 : 22, paddingBottom: pad }}>
        {/* L2: over the light droplet background the greeting gets the lightest local wash that keeps it at 4.5:1 */}
        <Animated.View entering={enter(0)} testID="home-greeting-wash" style={scheme === "light" ? WASH : undefined}>
          <Greeting compact={compact} />
        </Animated.View>
        <Animated.View entering={enter(1)} style={{ marginTop: compact ? 18 : 28 }}>
          <StoriesRow stories={stories[ex]} width={width - side * 2} bleed={side} dream />
        </Animated.View>
        <Animated.View entering={enter(2)} style={{ marginTop: compact ? 22 : 30, gap: compact ? 10 : 14 }}>
          <T testID="home-explore-label" variant="section" accessibilityRole="header">Explore</T>
          <ExploreGrid exam={ex} compact={compact} />
        </Animated.View>
        <View testID="home-big-cards" onLayout={(e) => { cardsY.value = e.nativeEvent.layout.y; }} style={{ marginTop: compact ? 22 : 30, gap: compact ? 12 : 16 }}>
          {RANK_TOOLS.map((t) => (
            <Reveal key={t.id} scrollY={scrollY} viewH={viewH} offsetY={cardsY}>
              <FeatureCard testID={`rank-card-${t.id}`} skin={SKIN[t.id]} compact={compact} eyebrow="Rank" title={t.title} subtitle={t.line(ex)} art={ART[t.id](compact ? 92 : 108)} onPress={() => router.navigate({ pathname: "/rank", params: { tool: t.id } })} />
            </Reveal>
          ))}
        </View>
      </Animated.ScrollView>
    </Screen>
  );
}
