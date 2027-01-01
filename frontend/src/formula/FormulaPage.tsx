// Phase 142 (REQ-14203..14217): one chapter's Formula page. "Formulas (N)": every live de-duplicated formula card under its
// NCERT topic headers, drawn from the pre-rendered formula image (never raw LaTeX). "Zaroori facts (M)": up to 20 facts.
// One virtualised FlatList (headers + rows); formula images render only as rows come on screen. Tapping an item opens that
// Wit Card in the card viewer; the page stays mounted underneath, so back lands on the same section and scroll position.
// Each section keeps its own scroll offset when switching. Clean glass (Phase 141 Rev 2): plain page, clear rows, hairline rim.
import { router } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { FlatList, type NativeScrollEvent, type NativeSyntheticEvent, Platform, Pressable, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Segmented } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ChooserSheet } from "@/src/kit/ChapterChooser";
import { GlassError } from "@/src/kit/WaterKit";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { Loading, Page } from "@/src/witcards/Page";
import { Formula } from "@/src/witcards/WitCardView";

import { type FormulaChapter, type FormulaItem, loadFormulaChapter, peekFormula } from "./api";
import { FormulaChooser } from "./FormulaChooser";

type Tab = "f" | "z";
type Row = { k: string; h?: string; sec?: string | null; item?: FormulaItem };

export function FormulaPage({ id }: { id: string }) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const [data, setData] = useState<FormulaChapter | null | undefined>(() => peekFormula(id));
  const [failed, setFailed] = useState(false);
  const [tab, setTab] = useState<Tab>("f");
  const [pick, setPick] = useState(false);
  const list = useRef<FlatList<Row>>(null);
  const offsets = useRef<Record<Tab, number>>({ f: 0, z: 0 });
  const exam = id.startsWith("neet-") ? "NEET" : "JEE";

  const load = useCallback(() => {
    setFailed(false);
    void loadFormulaChapter(id).then((r) => { if (r) setData(r); else setFailed(true); });
  }, [id]);
  useEffect(() => { setData(peekFormula(id)); offsets.current = { f: 0, z: 0 }; load(); }, [id, load]);

  const nF = useMemo(() => (data?.topics ?? []).reduce((n, t) => n + t.items.length, 0), [data]);
  const nZ = data?.facts.length ?? 0;
  const shown: Tab = nF ? tab : "z";
  const rows: Row[] = useMemo(() => {
    if (!data) return [];
    if (shown === "z") return data.facts.map((x) => ({ k: `z-${x.id}`, item: x }));
    return data.topics.flatMap((t) => [{ k: `h-${t.key}`, h: t.title, sec: t.section } as Row, ...t.items.map((x) => ({ k: `f-${x.id}`, item: x }))]);
  }, [data, shown]);

  const inner = Math.min(width, 680) - space.lg * 2 - 28;
  const open = useCallback((cardId: string) => router.push({ pathname: "/cards/[id]", params: { id, at: cardId } }), [id]);
  const onScroll = useCallback((e: NativeSyntheticEvent<NativeScrollEvent>) => { offsets.current[shown] = e.nativeEvent.contentOffset.y; }, [shown]);
  const switchTab = (t: Tab) => {
    setTab(t);
    requestAnimationFrame(() => list.current?.scrollToOffset({ offset: offsets.current[t], animated: false }));
  };

  const right = (
    <Pressable testID="formula-change-chapter" accessibilityRole="button" accessibilityLabel="Chapter badlo" onPress={() => setPick(true)} hitSlop={6}
      style={({ pressed }) => [styles.chBtn, { borderColor: colors.hairline, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <Icon name="book" size={16} color={colors.text} />
      <T variant="label" style={{ color: colors.text }}>Chapter</T>
    </Pressable>
  );
  const head = data ? (
    <View style={styles.head}>
      {nF && nZ ? (
        <Segmented testID="formula-tabs" accessibilityLabel="Formula page section" value={shown} onChange={switchTab} size="sm"
          options={[{ value: "f", label: `Formulas (${nF})`, testID: "formula-tab-formulas" }, { value: "z", label: `Zaroori facts (${nZ})`, testID: "formula-tab-facts" }]} />
      ) : (
        <T testID={nF ? "formula-heading-formulas" : "formula-heading-facts"} variant="headline" style={{ color: colors.text }}>{nF ? `Formulas (${nF})` : `Zaroori facts (${nZ})`}</T>
      )}
    </View>
  ) : null;

  return (
    <Page testID="formula-page" title={data?.name ?? "Formula"} subtitle={`${exam} · Formula`} right={right} scroll={false}>
      {data ? (
        <FlatList
          ref={list}
          testID={shown === "f" ? "formula-list-formulas" : "formula-list-facts"}
          data={rows}
          keyExtractor={(r) => r.k}
          renderItem={({ item: r }) => r.h ? <Header title={r.h} sec={r.sec} /> : <ItemRow x={r.item!} glyphs={data.glyphs} inner={inner} onOpen={open} />}
          ListHeaderComponent={head ?? undefined}
          ListEmptyComponent={<T testID="formula-empty" variant="callout" tone="secondary" style={styles.empty}>Is chapter me abhi cards nahi hain.</T>}
          initialNumToRender={8}
          maxToRenderPerBatch={8}
          windowSize={9}
          removeClippedSubviews={Platform.OS === "android"}
          onScroll={onScroll}
          scrollEventThrottle={64}
          showsVerticalScrollIndicator={false}
          style={styles.fill}
          contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + space.xl }]}
        />
      ) : failed ? (
        <View style={styles.errWrap}>
          <GlassError testID="formula-error" textTestID="formula-error-text" text="Load nahi hua" retry={{ label: "Retry", testID: "formula-retry", onPress: load }} />
        </View>
      ) : <Loading testID="formula-loading" />}
      <ChooserSheet open={pick} onClose={() => setPick(false)} title="Formula · Chapter" testID="formula-chooser-sheet">
        <FormulaChooser testID="formula-sheet-chooser" exam={exam} current={id}
          onPick={(c) => { setPick(false); if (c !== id) router.setParams({ id: c }); }} />
      </ChooserSheet>
    </Page>
  );
}

const Header = memo(function Header({ title, sec }: { title: string; sec?: string | null }) {
  const { colors } = useTheme();
  return (
    <View style={styles.topic} accessibilityRole="header">
      {sec ? <T variant="caption" style={{ color: colors.textSecondary }}>{sec}</T> : null}
      <T variant="eyebrow" numberOfLines={2} style={[styles.topicT, { color: colors.textSecondary }]}>{title.toUpperCase()}</T>
    </View>
  );
});

const ItemRow = memo(function ItemRow({ x, glyphs, inner, onOpen }: { x: FormulaItem; glyphs: Record<string, string>; inner: number; onOpen: (id: string) => void }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={`formula-item-${x.id}`} accessibilityRole="button" accessibilityLabel={`${x.title}. Card kholo`} onPress={() => onOpen(x.id)}
      style={({ pressed }) => [styles.item, { borderColor: colors.hairline, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <T testID={`formula-item-${x.id}-title`} variant="label" style={{ color: colors.text }}>{x.title}</T>
      {x.svg ? <View style={styles.svg}><Formula svg={x.svg} glyphs={glyphs} maxWidth={inner} maxHeight={72} /></View> : null}
      {x.gist ? <T testID={`formula-item-${x.id}-gist`} variant="callout" style={{ color: colors.textSecondary }}>{x.gist}</T> : null}
      {x.asked_in || x.beyond_ncert ? (
        <View style={styles.chips}>
          {x.asked_in ? <View testID={`formula-item-${x.id}-asked`} style={[styles.chip, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
            <T variant="caption" numberOfLines={1} style={{ color: colors.text }}>{x.asked_in}</T></View> : null}
          {x.beyond_ncert ? <View testID={`formula-item-${x.id}-beyond`} style={[styles.chip, { borderColor: colors.borderStrong, backgroundColor: colors.brandTertiary }]}>
            <T variant="caption" numberOfLines={1} style={{ color: colors.onBrandTertiary }}>Beyond NCERT</T></View> : null}
        </View>
      ) : null}
    </Pressable>
  );
});

const styles = StyleSheet.create({
  fill: { flex: 1 },
  body: { paddingHorizontal: space.lg, width: "100%", maxWidth: 680, alignSelf: "center" },
  head: { paddingTop: space.sm, paddingBottom: space.xs },
  chBtn: { flexDirection: "row", alignItems: "center", gap: 6, height: 36, paddingHorizontal: 12, borderRadius: radius.pill, borderWidth: 1 },
  topic: { paddingTop: space.lg, paddingBottom: space.sm, paddingHorizontal: 4, gap: 2 },
  topicT: { letterSpacing: 0.6 },
  item: { borderWidth: 1, borderRadius: 18, paddingHorizontal: 14, paddingVertical: 12, marginBottom: space.sm, gap: space.sm },
  svg: { alignItems: "flex-start", minHeight: 28 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { borderWidth: 1, borderRadius: radius.pill, paddingHorizontal: 10, paddingVertical: 3 },
  empty: { paddingVertical: space.xl, textAlign: "center" },
  errWrap: { padding: space.lg },
});
