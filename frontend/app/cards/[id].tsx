// Card viewer (pocket p): a swipe deck with n / N, star, subtopic filter; opens at the first unseen card.
import { useLocalSearchParams } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { FlatList, NativeScrollEvent, NativeSyntheticEvent, Platform, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale } from "@/src/glass/Glass";
import { DeckFan, DeckRise, OutlineDraw } from "@/src/kit/motion2";
import { useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { useWaterChip } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { loadChapterCards, loadSyllabus, useMarks, WitCard } from "@/src/witcards/data";
import { WitCardView } from "@/src/witcards/WitCardView";
import { Loading, Page } from "@/src/witcards/Page";
import { findChapter, OFFLINE_CARDS } from "@/app/chapter/[id]";
import { GlassError } from "@/src/kit/WaterKit";

export default function CardsPage() {
  const { id, sub, at: openAt } = useLocalSearchParams<{ id: string; sub?: string; at?: string }>(); // Phase 142: `at` opens this card (Formula page)
  const { width } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { seen, fav_cards, toggleCard, markSeen } = useMarks();
  const [cards, setCards] = useState<WitCard[] | null>(null);
  const [glyphs, setGlyphs] = useState<Record<string, string>>({});
  const [offline, setOffline] = useState(false);
  const [names, setNames] = useState<Record<string, string>>({});
  const [hueOf, setHueOf] = useState(() => subjectHueKey(id)); // Phase 34c: the card's faint glass tint (Botany / Zoology once known)
  const hue = useHues()[hueOf];
  const [filter, setFilter] = useState<string>(sub ?? "all");
  // Phase 27b (Q-201): the chip lights up in the tap frame; the deck swaps its cards on the next frame.
  const [sel, setSel] = useState<string>(filter);
  const choose = useCallback((k: string) => { setSel(k); requestAnimationFrame(() => setFilter(k)); }, []);
  const [at, setAt] = useState(0);
  const list = useRef<FlatList<WitCard>>(null);
  const settle = useRef<ReturnType<typeof setTimeout> | null>(null);
  useEffect(() => {
    void loadChapterCards(id ?? "").then((r) => { setOffline(r === null); setGlyphs(r?.glyphs ?? {}); setCards(r?.cards ?? []); });
    void loadSyllabus(id?.startsWith("neet-") ? "NEET" : "JEE").then((s) => {
      const ch = findChapter(s, id ?? "");
      setNames(Object.fromEntries((ch?.subtopics ?? []).map((t) => [t.id.split("-").pop() ?? "", t.name])));
      if (ch) setHueOf(subjectHueKey(ch.group ?? ch.subject));
    });
  }, [id]);
  const shown = useMemo(() => (cards ?? []).filter((c) => filter === "all" || c.subtopic_key === filter), [cards, filter]);
  const subs = useMemo(() => [...new Set((cards ?? []).map((c) => c.subtopic_key))], [cards]);
  const startAt = useMemo(() => Math.max(0, openAt && shown.some((c) => c.id === openAt) ? shown.findIndex((c) => c.id === openAt) : shown.findIndex((c) => !seen.includes(c.id))), [shown, openAt]); // eslint-disable-line react-hooks/exhaustive-deps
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
      <WitCardView hue={hue} water card={item} glyphs={glyphs} subtopic={names[item.subtopic_key]} width={cardW} index={index + 1} total={shown.length} starred={fav_cards.includes(item.id)} onStar={() => toggleCard(item.id)} />
    </ScrollView>
  ), [cardW, shown.length, fav_cards, toggleCard, insets.bottom, glyphs, names, hue]);

  return (
    <Page wash="water" testID="cards-page" title="Wit Cards" subtitle={shown.length ? `${at + 1} / ${shown.length}` : undefined} scroll={false}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipRow}>
        {["all", ...subs].map((k) => <Chip key={k} k={k} label={k === "all" ? "All" : names[k] ?? k} selected={sel === k} onPick={choose} />)}
      </ScrollView>
      {cards === null ? <View style={{ paddingHorizontal: 16 }}><Loading testID="cards-loading" shape="deck" /></View> : offline ? (
        <GlassError textTestID="cards-offline" text={OFFLINE_CARDS} style={{ marginHorizontal: 16 }} />
      ) : (
        <View style={styles.deckBox}>
        {/* Phase 27b (n1): the deck opens by fanning up from the bottom and settling on the first card. */}
        <View pointerEvents="none" style={[styles.fan, { width: cardW }]}><DeckFan /></View>
        <DeckRise style={styles.deckBox}>
        <FlatList ref={list} testID="cards-deck" data={shown} keyExtractor={(c) => c.id} horizontal showsHorizontalScrollIndicator={false}
          snapToInterval={page} decelerationRate="fast" disableIntervalMomentum contentContainerStyle={styles.deck} ItemSeparatorComponent={Gap}
          getItemLayout={(_, i) => ({ length: page, offset: page * i, index: i })} onViewableItemsChanged={onView} scrollEventThrottle={32}
          onScroll={Platform.OS === "web" ? onWebScroll : undefined}
          viewabilityConfig={{ itemVisiblePercentThreshold: 60, minimumViewTime: 250 }} renderItem={render} windowSize={3} initialNumToRender={1} />
        </DeckRise>
        </View>
      )}
      <View style={{ height: 4 }} />
    </Page>
  );
}

const Chip = memo(function Chip({ k, label, selected, onPick }: { k: string; label: string; selected: boolean; onPick: (k: string) => void }) {
  const { colors } = useTheme();
  const w = useWaterChip(selected); // Phase 34e: pearl water-glass chips; the chosen one a water fill in the exam's ink
  return (
    <PressScale testID={`cards-filter-${k}`} accessibilityRole="button" accessibilityState={{ selected }} onPress={() => onPick(k)}
      style={[styles.chip, w.style]}>
      {selected ? <OutlineDraw on color={w.ink} radius={18} /> : null}
      <T variant="caption" numberOfLines={1} style={{ color: selected ? w.ink : colors.textSecondary }}>{label}</T>
    </PressScale>
  );
});

// A separator, not flex gap: on web the list's spacer views would also take a gap and push the last card off its slot.
const Gap = () => <View style={{ width: 12 }} />;

const styles = StyleSheet.create({
  deck: { paddingHorizontal: 16 },
  deckBox: { flex: 1 },
  fan: { position: "absolute", left: 16, top: 0, bottom: 12 },
  chips: { flexGrow: 0, height: 56 },
  chipRow: { gap: 8, paddingHorizontal: 16, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, borderRadius: 18, borderWidth: 1, paddingHorizontal: 14, justifyContent: "center", maxWidth: 220 },
});
