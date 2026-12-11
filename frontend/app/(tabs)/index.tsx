import React, { useCallback } from "react";
import { RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { nameOf, useAuth } from "@/src/auth";
import { api, rf } from "@/src/api/client";
import { cancelPrefetch, prefetch, useCached } from "@/src/useCached";
import { Notice, Press, T } from "@/src/components/ui";
import { SectionLabel } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { HomeSeriesCard } from "@/src/components/series/HomeSeriesCard";
import { HomeSeriesBar } from "@/src/components/series/HomeSeriesBar";
import { ChipItem, ContinueCard, ExamGrid, ExploreChips, ForYou, GridItem } from "@/src/components/home/HomeParts";
import { ShareCard } from "@/src/components/home/ShareCard";
import { useShare } from "@/src/components/SeriesBanner";
import { BrandMark } from "@/src/components/BrandMark";
import { getPyqCatalogue } from "@/src/api/pyq";
import { colors, space } from "@/src/theme";
import { EXAMS, usesNativeTabs } from "@/src/navigation";
import { useSeriesData, useSeriesWatch } from "@/src/series";
import { examIcon, useExams, warmChapters, warmExam } from "@/src/api/examCatalog";
import { testsKey, testsSearch } from "@/src/mytests/kinds";
import { useListFocus } from "@/src/useListFocus";
import { HomeDream } from "@/src/dream/HomeDream";
import { HomeMisfire } from "@/src/misfire/HomeMisfire";
import { useMatchedOn } from "@/src/matched/gate";
import { HomeMatchedCard } from "@/src/matched/MatchedCard";
import { useShiftTile } from "@/src/shift/api";
import { ScreenMotion } from "@/src/motion";
import { PushCard } from "@/src/push/PushCard";
import { useTestPass } from "@/src/testpass/data";
import { TestPassStrip } from "@/src/testpass/HomeStrip";
import { StoriesRail } from "@/src/stories/StoriesRail";
import { HomeHeaderEnd } from "@/src/witcircle/ExamChip";
import { ConfirmType } from "@/src/witcircle/ConfirmType";
import { WC_EXAM } from "@/src/witcircle/shown";
import { HomeNeet } from "@/src/witcircle/HomeNeet";

const greeting = () => { const h = new Date().getHours(); return h < 5 ? "good night" : h < 12 ? "good morning" : h < 17 ? "good afternoon" : "good evening"; };
// The three exams keep their own tile look; the names come from the website.
const TILE: Record<string, Omit<GridItem, "id" | "label" | "to">> = {
  "jee-main": { icon: "atom-variant", value: "pyq papers", badge: "PYQ" },
  bitsat: { icon: "school-outline", value: "mock tests" },
  comedk: { icon: "office-building-outline", value: "mock tests" },
};
// Shown while the website's list is on its way, so the grid never jumps.
const BUILT_IN_TILES = EXAMS.map(e => ({ slug: e.slug, name: e.name }));
// Score 200 (WingFire and Bloodline, JEE Main target mocks) in BITSAT's place; BITSAT itself is inside it, and under
// Explore ("bitsat mocks"). It stays when the owner hides BITSAT on the website.
const SCORE200: GridItem = { id: "score200", icon: "bullseye-arrow", label: "SCORE 200", value: "wingfire · bloodline", badge: "NEW", to: "/score200" };

// Witcircle part 6: NEET's Home (src/witcircle/HomeNeet.tsx); JEE's is as before.
export default function HomeTab() {
  return WC_EXAM === "NEET" ? <HomeNeet /> : <Home />;
}

function Home() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const share = useShare();
  const { user, expired } = useAuth();
  const uid = user?.id;
  const { series, streak, days, reload } = useSeriesData(uid, false);
  useSeriesWatch(series.revalidate, days);
  const progress = useCached<any>(user ? `u.${user.id}.progress` : null, (signal) => api("/my/tests?tab=progress&page=1", { signal }));
  // "Aage ke AITS · TEST": only the owner's test account has it (src/testpass); every other account draws nothing.
  const testPass = useTestPass(uid);
  const catalog = useExams();
  const matched = useMatchedOn();
  // JEE Main · 2027 Jan Attempt in COMEDK's place, while our server says so (src/shift/api.ts); COMEDK stays under Explore.
  const shiftTile = useShiftTile();
  useListFocus(catalog.revalidate);
  const current = progress.data?.items?.[0];
  const counts = progress.data?.counts;
  useFocusEffect(useCallback(() => {
    if (!uid) return;
    // One ordered background lane; don't flood canonical with speculative
    // requests while the first screen is still loading. Navigation promotes demand.
    const t = setTimeout(() => {
      prefetch(`u.${uid}.pyq.jee-main`, signal => getPyqCatalogue(signal), false);
      prefetch(`rf.catalog.${WC_EXAM}.portrait`, () => rf(`/catalog?exam=${WC_EXAM}`, uid));
      // The next screens most opened from Home, read before the tap with their own keys (plan_speed.md, S3); skipped
      // when this phone already holds a copy, one at a time behind the two above.
      const done = testsSearch("completed");
      prefetch(testsKey(uid, done), signal => api("/my/tests?" + done, { signal }));
      warmExam(uid, "jee-main");
      warmChapters(uid, "jee-main");
    }, 300);
    return () => { clearTimeout(t); cancelPrefetch(`u.${uid}.`); };
  }, [uid]));
  const bottom = usesNativeTabs ? insets.bottom : 0;
  const s = series.data;
  // The name the student chose on jeelive.ai, or "Learner" (src/auth.tsx nameOf).
  const first = user ? nameOf(user).split(/\s+/)[0] : "";
  const openTests = (tab: string) => router.push({ pathname: "/(tabs)/tests", params: { tab, at: String(Date.now()) } });
  // Shortcuts to an exam disappear with it when the owner hides that exam on the website.
  const shown = (slug: string) => !catalog.exams || catalog.exams.some(e => e.slug === slug);
  const badge = (key: string, word: string) => counts?.[key] ? `${counts[key]} ${word}` : undefined;

  const shiftItem: GridItem | null = shiftTile ? { id: "shift", icon: "calendar-clock", label: shiftTile.name, value: shiftTile.line, chip: shiftTile.chip, ribbon: shiftTile.ribbon, to: "/shift" } : null;
  const examTiles: GridItem[] = (catalog.exams ?? BUILT_IN_TILES).map((e, i) => e.slug === "comedk" && shiftItem ? shiftItem
    : e.slug === "bitsat" ? SCORE200
    : TILE[e.slug] ? { ...TILE[e.slug], id: e.slug, label: e.name.toUpperCase(), to: `/exam/${e.slug}` }
      : { id: e.slug, icon: examIcon(e.slug, i), label: e.name.toUpperCase(), value: "practice tests", to: `/exam/${e.slug}` });
  const exams: GridItem[] = [
    // The website's own exam list, in its order: a new exam gets its own tile, a hidden one disappears.
    ...examTiles,
    // Score 200 still shows when the owner has hidden BITSAT on the website.
    ...(!examTiles.includes(SCORE200) ? [SCORE200] : []),
    // The session's tile still shows when the owner has hidden COMEDK on the website.
    ...(shiftItem && !examTiles.includes(shiftItem) ? [shiftItem] : []),
    // Student Choice: the JEE Main chapter-wise questions by the chapters the student ticks (their tests today; a paper
    // of chosen questions and a random mock once the website can make one). (The All India series has its big card
    // above, and "all india series" under Explore.)
    { id: "choice", icon: "format-list-checks", label: "STUDENT CHOICE", value: "apne chapters chuno", badge: "NEW", to: "/choice" },
  ];

  return (
    <ScrollView
      testID="home-screen"
      style={{ flex: 1, backgroundColor: colors.surface }}
      contentContainerStyle={{ paddingTop: insets.top + space.sm, paddingBottom: bottom + space.xxl, paddingHorizontal: space.lg, gap: space.xxl }}
      refreshControl={<RefreshControl refreshing={false} onRefresh={() => { reload(); progress.reload(); catalog.reload(); testPass.reload(); }} />}
    >
      <View style={{ gap: space.lg }}>
        <View testID="home-header" style={styles.header}>
          <BrandMark testID="home-brand" height={44} />
          {/* Witcircle: the exam chip sits beside Account while the owner has "choose" on (src/witcircle/ExamChip.tsx). */}
          <HomeHeaderEnd>
            <Press testID="home-account-button" onPress={() => router.push("/account")} accessibilityLabel="Account" style={styles.account}>
              <Glyph name="account-outline" size={22} color={colors.onSurface} stroke={1.5} />
            </Press>
          </HomeHeaderEnd>
        </View>
        <View style={{ gap: 2 }}>
          <T testID="home-greeting" w="heavy" size={26}>{greeting()}{first ? `, ${first.toLowerCase()}` : ""}.</T>
          <T size={14} color={colors.muted}>one focused step today.</T>
        </View>
        {/* The nine feature stories, in the owner's order (src/stories; order and names from /api/owner/stories). */}
        <StoriesRail />
        <ConfirmType />
      </View>

      {expired ? (
        <Notice tone="warning" testID="home-session-expired">
          <T size={13} w="medium" color={colors.warning}>Your session ended. Pending drafts on this phone are safe. Re-enter your number from Account to continue the same profile.</T>
        </Notice>
      ) : null}

      {/* From JEE Main's first published shift (our server says when: src/matched/gate.tsx) the series' card gives its
          place to Matched. For its remaining days the series keeps a bar right under that card; once it is over, it and
          its practice archive stay one tap away under Explore ("all india series"). */}
      {matched ? <View style={{ gap: space.md }}>
        <SectionLabel title="Matched with JEE Main" onAction={() => router.push("/matched" as any)} actionTestID="home-matched-view-all" />
        <ScreenMotion><HomeMatchedCard /></ScreenMotion>
        {s && s.today <= s.last_date ? <HomeSeriesBar series={s} days={days} /> : null}
        <TestPassStrip pass={testPass.data} />
      </View> : <View style={{ gap: space.md }}>
        <SectionLabel title="All India series" onAction={() => router.push("/live")} actionTestID="home-series-view-all" />
        {/* The card's shine rests while another tab or screen is in front. */}
        <ScreenMotion><HomeSeriesCard series={s} streak={streak.data} days={days} error={series.error} /></ScreenMotion>
        <TestPassStrip pass={testPass.data} />
      </View>}

      {current ? <View style={{ gap: space.md }}>
        <SectionLabel title="Continue" />
        <ContinueCard attempt={current} onPress={() => router.push(`/attempt/${current.id}`)} />
      </View> : null}

      {/* Phones only, until the student answers it once (src/push/PushCard.tsx). */}
      <PushCard />

      <View style={{ gap: space.md }}>
        <SectionLabel title="Practice" testID="home-exams-label" />
        <ExamGrid items={exams} glass />
        <HomeMisfire />
      </View>

      <View style={{ gap: space.lg }}>
        <SectionLabel title="For you" onAction={() => router.push("/(tabs)/tests")} actionTestID="home-my-tests-entry" />
        <ForYou items={[
          { id: "progress", icon: "clock-outline", label: "in\nprogress", badge: badge("progress", "ACTIVE"), onPress: () => openTests("progress"), testID: "home-tests-stat-progress", badgeTestID: "home-tests-count-progress" },
          { id: "saved", icon: "bookmark-outline", label: "saved\npapers", badge: badge("saved", "SAVED"), onPress: () => openTests("saved"), testID: "home-tests-stat-saved", badgeTestID: "home-tests-count-saved" },
          { id: "completed", icon: "chart-box-outline", label: "my\nresults", badge: badge("completed", "DONE"), onPress: () => openTests("completed"), testID: "home-tests-stat-completed", badgeTestID: "home-tests-count-completed" },
          { id: "rapid", icon: "lightning-bolt", label: "rapid\nfire", badge: "DUEL", onPress: () => router.push("/(tabs)/rapid"), testID: "home-rapid-fire-entry" },
        ]} />
      </View>

      <HomeDream />

      <View style={{ gap: space.md }}>
        <SectionLabel title="Explore JEELIVE" />
        <ExploreChips items={([
          { id: "pyq", exam: "jee-main", icon: "file-document-check-outline", label: "pyq papers", tint: colors.brandText, onPress: () => router.push("/pyq") },
          { id: "chapters", exam: "jee-main", icon: "book-open-page-variant-outline", label: "chapter-wise", tint: colors.custom_qMarkedInk, onPress: () => router.push("/catalogue?slug=jee-main&kind=chapters") },
          { id: "series", icon: "calendar-check-outline", label: "all india series", tint: colors.onSurface, onPress: () => router.push("/live") },
          { id: "bitsat", exam: "bitsat", icon: "school-outline", label: "bitsat mocks", tint: colors.custom_timerAmber, onPress: () => router.push("/catalogue?slug=bitsat&kind=mocks") },
          { id: "comedk", exam: "comedk", icon: "office-building-outline", label: "comedk mocks", tint: colors.custom_softText, onPress: () => router.push("/catalogue?slug=comedk&kind=mocks") },
          { id: "history", exam: "jee-main", icon: "history", label: "results & history", tint: colors.custom_savedBlue, onPress: () => router.push("/catalogue?slug=jee-main&kind=history") },
          { id: "share", icon: "share-variant", label: "share with friends", tint: colors.success, onPress: share },
          { id: "mission", icon: "compass-outline", label: "our mission", tint: colors.brandText, onPress: () => router.push("/(tabs)/mission") },
        ] as (ChipItem & { exam?: string })[]).filter(c => !c.exam || shown(c.exam))} />
      </View>

      <ShareCard />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  header: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  account: { width: 46, height: 46, borderRadius: 23, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine, alignItems: "center", justifyContent: "center" },
});
