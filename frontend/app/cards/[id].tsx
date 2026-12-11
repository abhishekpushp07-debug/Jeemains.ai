// Card viewer (pocket p): a swipe deck with n / N, star, subtopic filter; opens at the first unseen card.
import { useLocalSearchParams } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { FlatList, NativeScrollEvent, NativeSyntheticEvent, Platform, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale } from "@/src/glass/Glass";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { loadChapterCards, loadSyllabus, useMarks, WitCard } from "@/src/witcards/data";
import { WitCardView } from "@/src/witcards/WitCardView";
import { Loading, Page } from "@/src/witcards/Page";
import { findChapter, OFFLINE_CARDS } from "@/app/chapter/[id]";

export default function CardsPage() {
  const { id, sub } = useLocalSearchParams<{ id: string; sub?: string }>();
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const { seen, fav_cards, toggleCard, markSeen } = useMarks();
  const [cards, setCards] = useState<WitCard[] | null>(null);
  const [glyphs, setGlyphs] = useState<Record<string, string>>({});
  const [offline, setOffline] = useState(false);
  const [names, setNames] = useState<Record<string, string>>({});
  const [filter, setFilter] = useState<string>(sub ?? "all");
  const [at, setAt] = useState(0);
  const list = useRef<FlatList<WitCard>>(null);
  const settle = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => {
    void loadChapterCards(id ?? "").then((r) => { setOffline(r === null); setGlyphs(r?.glyphs ?? {}); setCards(r?.cards ?? []); });
    void loadSyllabus(id?.startsWith("neet-") ? "NEET" : "JEE").then((s) => {
      const ch = findChapter(s, id ?? "");
      setNames(Object.fromEntries((ch?.subtopics ?? []).map((t) => [t.id.split("-").pop() ?? "", t.name])));
    });
  }, [id]);
  const shown = useMemo(() => (cards ?? []).filter((c) => filter === "all" || c.subtopic_key === filter), [cards, filter]);
  const subs = useMemo(() => [...new Set((cards ?? []).map((c) => c.subtopic_key))], [cards]);
  const startAt = useMemo(() => Math.max(0, shown.findIndex((c) => !seen.includes(c.id))), [shown]); // eslint-disable-line react-hooks/exhaustive-deps
  const cardW = Math.min(width - 32, 560);
  const page = cardW + 12;

  useEffect(() => { setAt(startAt); requestAnimationFrame(() => list.current?.scrollToOffset({ offset: startAt * page, animated: false })); }, [startAt, page, filter]);
  const onView = useRef(({ viewableItems }: { viewableItems: { item: WitCard; index?: number | null }[] }) => {
    const v = viewableItems[0];
    if (v?.item) setAt(v.index ?? 0);
  }).current;
  // REQ-190: the card on screen — the first one too — counts as seen after 2 s.
  const current = shown[at]?.id;
  useEffect(() => {
    if (!current) return;
    const t = setTimeout(() => markSeen(current), 2000);
    return () => clearTimeout(t);
  }, [current, markSeen]);
  const onWebScroll = (e: NativeSyntheticEvent<NativeScrollEvent>) => {
    const x = e.nativeEvent.contentOffset.x;
    if (settle.current) clearTimeout(settle.current);
    settle.current = setTimeout(() => {
      const target = Math.round(x / page) * page;
      if (Math.abs(target - x) > 1) list.current?.scrollToOffset({ offset: target, animated: true });
    }, 140);
  };
  const render = useCallback(({ item, index }: { item: WitCard; index: number }) => (
    <ScrollView style={{ width: cardW }} contentContainerStyle={{ paddingBottom: insets.bottom + 24 }} showsVerticalScrollIndicator={false}>
      <WitCardView card={item} glyphs={glyphs} subtopic={names[item.subtopic_key]} width={cardW} index={index + 1} total={shown.length} starred={fav_cards.includes(item.id)} onStar={() => toggleCard(item.id)} />
    </ScrollView>
  ), [cardW, shown.length, fav_cards, toggleCard, insets.bottom, glyphs, names]);

  return (
    <Page testID="cards-page" title="Wit Cards" subtitle={shown.length ? `${at + 1} / ${shown.length}` : undefined} scroll={false}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipRow}>
        {["all", ...subs].map((k) => (
          <PressScale key={k} testID={`cards-filter-${k}`} accessibilityRole="button" accessibilityState={{ selected: filter === k }} onPress={() => setFilter(k)}
            style={[styles.chip, { borderColor: filter === k ? colors.text : colors.hairline, backgroundColor: colors.glassTop }]}>
            <T variant="caption" numberOfLines={1} style={{ color: filter === k ? colors.text : colors.textSecondary }}>{k === "all" ? "All" : names[k] ?? k}</T>
          </PressScale>
        ))}
      </ScrollView>
      {cards === null ? <View style={{ paddingHorizontal: 16 }}><Loading testID="cards-loading" /></View> : offline ? (
        <T testID="cards-offline" variant="callout" tone="secondary" style={{ paddingHorizontal: 16 }}>{OFFLINE_CARDS}</T>
      ) : (
        <FlatList ref={list} testID="cards-deck" data={shown} keyExtractor={(c) => c.id} horizontal showsHorizontalScrollIndicator={false}
          snapToInterval={page} decelerationRate="fast" disableIntervalMomentum contentContainerStyle={styles.deck} ItemSeparatorComponent={Gap}
          getItemLayout={(_, i) => ({ length: page, offset: page * i, index: i })} onViewableItemsChanged={onView} scrollEventThrottle={32}
          onScroll={Platform.OS === "web" ? onWebScroll : undefined}
          viewabilityConfig={{ itemVisiblePercentThreshold: 60, minimumViewTime: 250 }} renderItem={render} windowSize={3} initialNumToRender={2} />
      )}
      <View style={{ height: 4 }} />
    </Page>
  );
}

// A separator, not flex gap: on web the list's spacer views would also take a gap and push the last card off its slot.
const Gap = () => <View style={{ width: 12 }} />;

const styles = StyleSheet.create({
  deck: { paddingHorizontal: 16 },
  chips: { flexGrow: 0, height: 56 },
  chipRow: { gap: 8, paddingHorizontal: 16, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, borderRadius: 18, borderWidth: 1, paddingHorizontal: 14, justifyContent: "center", maxWidth: 220 },
});
