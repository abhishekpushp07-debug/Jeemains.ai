// Phase 142 + 143: one chapter's Formula page.
// Fact-led chapter (Phase 143, REQ-14310..14315): default "Top facts (N)". 1-3 real formulas sit in a "Key formulas" group at the
// top; more than 3 get a "Formulas (K)" tab. Facts sit under NCERT topic headers, numbered, each one clean glass card: subject-
// colour marker, bold title, the verbatim gist, a lazy figure thumbnail when the card has a checked figure, Asked in / Beyond NCERT
// chips and a "Must know" badge on the top 10.
// Formula-led chapter (Phase 142): "Formulas (N)" by topic + "Zaroori facts (M)" (up to 30, same ranking, numbered by topic).
// One virtualised FlatList; each tab keeps its own scroll offset; tapping opens that Wit Card (/cards/<chapter>?at=<card>) and back
// lands on the same tab and position. "Play this chapter" is pinned at the bottom (REQ-14317..14319) in its own row under the list, so nothing can sit behind it.
import { Image } from "expo-image";
import { router } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { FlatList, type NativeScrollEvent, type NativeSyntheticEvent, Platform, Pressable, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Segmented } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ChooserSheet } from "@/src/kit/ChapterChooser";
import { GlassError } from "@/src/kit/WaterKit";
import { type CatalogChapter, loadCatalog } from "@/src/match/state/api";
import { chaptersOf, EXAM_SUBJECTS, type MatchSubjectId, SUBJECT } from "@/src/match/ui/setup/subjects";
import { radius, space, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { loadSyllabus, peekSyllabus } from "@/src/witcards/data";
import { Loading, Page } from "@/src/witcards/Page";
import { Formula } from "@/src/witcards/WitCardView";

import { type FormulaChapter, type FormulaItem, loadFormulaChapter, peekFormula } from "./api";
import { FormulaChooser } from "./FormulaChooser";

type Tab = "f" | "z";
type Row = { k: string; h?: string; sec?: string | null; item?: FormulaItem; n?: number; group?: boolean };
const BACKEND = process.env.EXPO_PUBLIC_BACKEND_URL ?? "";

const numbered = (items: FormulaItem[], topics: { key: string; title: string; section?: string | null }[]) => {
  const out: Row[] = [];
  let n = 0;
  let last = "";
  const title = new Map(topics.map((t) => [t.key, t]));
  for (const x of items) {
    if (x.sec !== last) {
      last = x.sec;
      const t = title.get(x.sec);
      out.push({ k: `h-${x.sec}`, h: t?.title ?? "More", sec: t?.section });
    }
    out.push({ k: `z-${x.id}`, item: x, n: ++n });
  }
  return out;
};

export function FormulaPage({ id }: { id: string }) {
  const { colors } = useTheme();
  const hues = useHues();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const [data, setData] = useState<FormulaChapter | null | undefined>(() => peekFormula(id));
  const [failed, setFailed] = useState(false);
  const [tab, setTab] = useState<Tab | null>(null);
  const [pick, setPick] = useState(false);
  const [match, setMatch] = useState<CatalogChapter | null | undefined>(undefined);
  const [subject, setSubject] = useState<MatchSubjectId | null>(null);
  const list = useRef<FlatList<Row>>(null);
  const offsets = useRef<Record<Tab, number>>({ f: 0, z: 0 });
  const exam = id.startsWith("neet-") ? "NEET" : "JEE";

  const load = useCallback(() => {
    setFailed(false);
    void loadFormulaChapter(id).then((r) => { if (r) setData(r); else setFailed(true); });
  }, [id]);
  useEffect(() => { setData(peekFormula(id)); setTab(null); offsets.current = { f: 0, z: 0 }; load(); }, [id, load]);
  useEffect(() => { // REQ-14318: is this chapter playable in Match? (the Match catalog, as the Match chooser reads it)
    let live = true;
    setMatch(undefined);
    void loadCatalog().then((c) => { if (live) setMatch(c?.[id] ?? null); }).catch(() => { if (live) setMatch(null); });
    const find = (syl: ReturnType<typeof peekSyllabus> | null) => EXAM_SUBJECTS[exam].find((s) => chaptersOf(syl ?? null, s).some((g) => g.chapters.some((c) => c.id === id))) ?? null;
    const s0 = peekSyllabus(exam);
    if (s0) setSubject(find(s0)); else void loadSyllabus(exam).then((s) => { if (live) setSubject(find(s)); });
    return () => { live = false; };
  }, [id, exam]);

  const fact = data?.kind === "fact";
  const formulas = useMemo(() => (data?.topics ?? []).flatMap((t) => t.items), [data]);
  const nF = formulas.length;
  const nZ = data?.facts.length ?? 0;
  const keyGroup = fact && nF > 0 && nF <= 3; // REQ-14311: 1-3 real formulas ride on top of Top facts
  const hasFTab = nF > 0 && !keyGroup;
  const shown: Tab = tab ?? (fact || !nF ? "z" : "f");
  const rows: Row[] = useMemo(() => {
    if (!data) return [];
    if (shown === "z") {
      const head: Row[] = keyGroup ? [{ k: "h-key", h: "Key formulas", group: true }, ...formulas.map((x) => ({ k: `kf-${x.id}`, item: x }))] : [];
      return [...head, ...numbered(data.facts, data.fact_topics ?? [])];
    }
    return data.topics.flatMap((t) => [{ k: `h-${t.key}`, h: t.title, sec: t.section } as Row, ...t.items.map((x) => ({ k: `f-${x.id}`, item: x }))]);
  }, [data, shown, keyGroup, formulas]);

  const inner = Math.min(width, 680) - space.lg * 2 - 40;
  const accent = subject ? hues[subjectHueKey(SUBJECT[subject].group ?? SUBJECT[subject].syllabus)].stroke : colors.hairline;
  const open = useCallback((cardId: string) => router.push({ pathname: "/cards/[id]", params: { id, at: cardId } }), [id]);
  const onScroll = useCallback((e: NativeSyntheticEvent<NativeScrollEvent>) => { offsets.current[shown] = e.nativeEvent.contentOffset.y; }, [shown]);
  const switchTab = (t: Tab) => {
    setTab(t);
    requestAnimationFrame(() => list.current?.scrollToOffset({ offset: offsets.current[t], animated: false }));
  };
  const factLabel = fact ? `Top facts (${nZ})` : `Zaroori facts (${nZ})`;
  const options = fact
    ? [{ value: "z" as Tab, label: factLabel, testID: "formula-tab-facts" }, { value: "f" as Tab, label: `Formulas (${nF})`, testID: "formula-tab-formulas" }]
    : [{ value: "f" as Tab, label: `Formulas (${nF})`, testID: "formula-tab-formulas" }, { value: "z" as Tab, label: factLabel, testID: "formula-tab-facts" }];

  const right = (
    <Pressable testID="formula-change-chapter" accessibilityRole="button" accessibilityLabel="Chapter badlo" onPress={() => setPick(true)} hitSlop={6}
      style={({ pressed }) => [styles.chBtn, { borderColor: colors.hairline, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <Icon name="book" size={16} color={colors.text} />
      <T variant="label" style={{ color: colors.text }}>Chapter</T>
    </Pressable>
  );
  const head = data ? (
    <View style={styles.head}>
      {(hasFTab && nZ) ? (
        <Segmented testID="formula-tabs" accessibilityLabel="Formula page section" value={shown} onChange={switchTab} size="sm" options={options} />
      ) : (
        <T testID={shown === "f" ? "formula-heading-formulas" : "formula-heading-facts"} variant="headline" style={{ color: colors.text }}>{shown === "f" ? `Formulas (${nF})` : factLabel}</T>
      )}
      {fact && shown === "z" ? <T variant="caption" style={{ color: colors.textSecondary, marginTop: 6 }}>Is chapter ke sabse zaroori facts, NCERT topic order me. Top 10 "Must know".</T> : null}
    </View>
  ) : null;
  const playable = !!match && (match.set_count ?? 0) >= (exam === "NEET" ? 9 : 1); // NEET: a chapter under 9 live sets is "Coming soon" in Match

  return (
    <Page testID="formula-page" title={data?.name ?? "Formula"} subtitle={`${exam} · ${fact ? "Top facts" : "Formula"}`} right={right} scroll={false}>
      {data ? (
        <FlatList
          ref={list}
          testID={shown === "f" ? "formula-list-formulas" : "formula-list-facts"}
          data={rows}
          keyExtractor={(r) => r.k}
          renderItem={({ item: r }) => r.h ? <Header title={r.h} sec={r.sec} group={r.group} />
            : r.item!.svg ? <ItemRow x={r.item!} glyphs={data.glyphs} inner={inner} onOpen={open} />
              : <FactRow x={r.item!} n={r.n ?? 0} accent={accent} onOpen={open} />}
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
          contentContainerStyle={[styles.body, { paddingBottom: space.lg }]}
        />
      ) : failed ? (
        <View style={styles.errWrap}>
          <GlassError testID="formula-error" textTestID="formula-error-text" text="Load nahi hua" retry={{ label: "Retry", testID: "formula-retry", onPress: load }} />
        </View>
      ) : <Loading testID="formula-loading" />}
      <View style={[styles.bar, { paddingBottom: insets.bottom + space.sm, backgroundColor: colors.surface, borderTopColor: colors.hairline }]}>
        <Pressable testID="formula-play-chapter" accessibilityRole="button" accessibilityState={{ disabled: !playable }} disabled={!playable}
          accessibilityLabel={playable ? "Play this chapter in Match" : "Match soon"}
          onPress={() => router.push({ pathname: "/match", params: { chapter: id, ...(subject ? { subject } : {}) } })}
          style={({ pressed }) => [styles.play, playable ? { backgroundColor: pressed ? colors.ctaFillTop : colors.ctaFill } : { backgroundColor: colors.surfaceSecondary, borderColor: colors.hairline, borderWidth: 1 }]}>
          <Icon name={playable ? "arrowRight" : "lock"} size={18} color={playable ? colors.ctaLabel : colors.textSecondary} />
          <T testID="formula-play-label" variant="label" style={{ color: playable ? colors.ctaLabel : colors.textSecondary }}>{match === undefined ? "Match…" : playable ? "Play this chapter" : "Match soon"}</T>
        </Pressable>
      </View>
      <ChooserSheet open={pick} onClose={() => setPick(false)} title="Formula · Chapter" testID="formula-chooser-sheet">
        <FormulaChooser testID="formula-sheet-chooser" exam={exam} current={id}
          onPick={(c) => { setPick(false); if (c !== id) router.setParams({ id: c }); }} />
      </ChooserSheet>
    </Page>
  );
}

const Header = memo(function Header({ title, sec, group }: { title: string; sec?: string | null; group?: boolean }) {
  const { colors } = useTheme();
  return (
    <View style={styles.topic} accessibilityRole="header">
      {sec ? <T variant="caption" style={{ color: colors.textSecondary }}>{sec}</T> : null}
      <T variant="eyebrow" numberOfLines={2} style={[styles.topicT, { color: group ? colors.text : colors.textSecondary }]}>{title.toUpperCase()}</T>
    </View>
  );
});

const Chips = ({ x }: { x: FormulaItem }) => {
  const { colors } = useTheme();
  if (!x.asked_in && !x.beyond_ncert) return null;
  return (
    <View style={styles.chips}>
      {x.asked_in ? <View testID={`formula-item-${x.id}-asked`} style={[styles.chip, { borderColor: colors.border, backgroundColor: colors.surfaceSecondary }]}>
        <T variant="caption" numberOfLines={1} style={{ color: colors.text }}>{x.asked_in}</T></View> : null}
      {x.beyond_ncert ? <View testID={`formula-item-${x.id}-beyond`} style={[styles.chip, { borderColor: colors.borderStrong, backgroundColor: colors.brandTertiary }]}>
        <T variant="caption" numberOfLines={1} style={{ color: colors.onBrandTertiary }}>Beyond NCERT</T></View> : null}
    </View>
  );
};

const ItemRow = memo(function ItemRow({ x, glyphs, inner, onOpen }: { x: FormulaItem; glyphs: Record<string, string>; inner: number; onOpen: (id: string) => void }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={`formula-item-${x.id}`} accessibilityRole="button" accessibilityLabel={`${x.title}. Card kholo`} onPress={() => onOpen(x.id)}
      style={({ pressed }) => [styles.item, { borderColor: colors.hairline, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <T testID={`formula-item-${x.id}-title`} variant="label" style={{ color: colors.text }}>{x.title}</T>
      {x.svg ? <View style={styles.svg}><Formula svg={x.svg} glyphs={glyphs} maxWidth={inner} maxHeight={72} /></View> : null}
      {x.gist ? <T testID={`formula-item-${x.id}-gist`} variant="callout" style={{ color: colors.textSecondary }}>{x.gist}</T> : null}
      <Chips x={x} />
    </Pressable>
  );
});

const FactRow = memo(function FactRow({ x, n, accent, onOpen }: { x: FormulaItem; n: number; accent: string; onOpen: (id: string) => void }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={`formula-item-${x.id}`} accessibilityRole="button" accessibilityLabel={`${n}. ${x.title}${x.must_know ? ", must know" : ""}. Card kholo`} onPress={() => onOpen(x.id)}
      style={({ pressed }) => [styles.item, styles.fact, { borderColor: x.must_know ? colors.borderStrong : colors.hairline, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <View style={[styles.marker, { backgroundColor: accent }]} />
      <View style={styles.factBody}>
        <View style={styles.factTop}>
          <T variant="caption" style={[styles.num, { color: colors.textSecondary }]}>{n}</T>
          {x.must_know ? <View testID={`formula-item-${x.id}-must`} style={[styles.must, { backgroundColor: colors.ctaFill }]}><T variant="caption" style={{ color: colors.ctaLabel }}>Must know</T></View> : null}
        </View>
        <T testID={`formula-item-${x.id}-title`} variant="headline" style={{ color: colors.text }}>{x.title}</T>
        {x.gist ? <T testID={`formula-item-${x.id}-gist`} variant="callout" style={{ color: colors.textSecondary }}>{x.gist}</T> : null}
        <Chips x={x} />
      </View>
      {x.figure ? <Image testID={`formula-item-${x.id}-figure`} source={{ uri: x.figure.url.startsWith("/") ? BACKEND + x.figure.url : x.figure.url }} recyclingKey={x.id}
        style={styles.thumb} contentFit="contain" transition={180} accessibilityIgnoresInvertColors /> : null}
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
  fact: { flexDirection: "row", gap: 12, paddingLeft: 12, paddingVertical: 14, overflow: "hidden" },
  marker: { width: 3, borderRadius: 2, alignSelf: "stretch" },
  factBody: { flex: 1, gap: 6 },
  factTop: { flexDirection: "row", alignItems: "center", gap: 8 },
  num: { fontVariant: ["tabular-nums"], minWidth: 18 },
  must: { borderRadius: radius.pill, paddingHorizontal: 8, paddingVertical: 2 },
  // iteration_156: fixed 64x64 slot (no layout jump), no frame or fill while loading, the image fades in when ready
  thumb: { width: 64, height: 64, borderRadius: 12, alignSelf: "center" },
  svg: { alignItems: "flex-start", minHeight: 28 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { borderWidth: 1, borderRadius: radius.pill, paddingHorizontal: 10, paddingVertical: 3 },
  empty: { paddingVertical: space.xl, textAlign: "center" },
  errWrap: { padding: space.lg },
  bar: { paddingTop: space.sm, paddingHorizontal: space.lg, borderTopWidth: StyleSheet.hairlineWidth, alignItems: "center" },
  play: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, height: 52, borderRadius: radius.pill, width: "100%", maxWidth: 648 },
});
