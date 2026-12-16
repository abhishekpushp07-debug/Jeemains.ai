// Card viewer (pocket p): a swipe deck with n / N, star, subtopic filter; opens at the first unseen card.
import { useLocalSearchParams } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useState } from "react";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale } from "@/src/glass/Glass";
import { DeckRise, OutlineDraw } from "@/src/kit/motion2";
import { useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { useWaterChip } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { Image } from "expo-image";
import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { CardFace } from "@/src/witcards/CardFace";
import { loadChapterCards, loadCounts, loadImportant, loadSyllabus, subjectChapters, useMarks, WitCard } from "@/src/witcards/data";
import { Balloon } from "@/src/witcards/Balloon";
import { Deck } from "@/src/witcards/Deck";
import { fitCard } from "@/src/witcards/fit";
import { PowerSheet } from "@/src/witcards/PowerSheet";
import { Loading, Page } from "@/src/witcards/Page";
import { findChapter, OFFLINE_CARDS } from "@/app/chapter/[id]";
import { GlassError } from "@/src/kit/WaterKit";

export default function CardsPage() {
  const { id, sub, subject } = useLocalSearchParams<{ id: string; sub?: string; subject?: string }>();
  const { exam } = usePrefs();
  const { width, height: winH } = useWindowDimensions();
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
  const important = id === "important"; // Phase 59 (REQ-1244): /cards/important?subject=physics: the subject's saved cards, same viewer
  const ex = exam ?? "JEE";
  useEffect(() => {
    if (important) {
      const sid = isSubjectId(subject) ? subject : "physics";
      setHueOf(subjectHueKey(SUBJECTS[sid].name));
      void Promise.all([loadSyllabus(ex), loadCounts(ex)]).then(async ([syl, counts]) => {
        const all = (["Class 11", "Class 12"] as const).flatMap((c) => subjectChapters(syl, SUBJECTS[sid].name, c).flatMap((b) => b.chapters));
        const r = await loadImportant(ex, all, counts);
        setGlyphs(r.glyphs); setCards(r.cards); setOffline(false);
        setNames(Object.fromEntries(all.flatMap((ch) => ch.subtopics ?? []).map((t) => [t.id, t.name]))); // full ids: short keys repeat across chapters
      });
      return;
    }
    void loadChapterCards(id ?? "").then((r) => { setOffline(r === null); setGlyphs(r?.glyphs ?? {}); setCards(r?.cards ?? []); });
    void loadSyllabus(id?.startsWith("neet-") ? "NEET" : "JEE").then((s) => {
      const ch = findChapter(s, id ?? "");
      setNames(Object.fromEntries((ch?.subtopics ?? []).map((t) => [t.id.split("-").pop() ?? "", t.name])));
      if (ch) setHueOf(subjectHueKey(ch.group ?? ch.subject));
    });
  }, [id]); // eslint-disable-line react-hooks/exhaustive-deps
  const [boxH, setBoxH] = useState(0);
  const [power, setPower] = useState<WitCard | null>(null);
  const saved = important ? fav_cards : null; // only the Important deck follows the marks (un-starring there removes the card)
  const shown = useMemo(() => (cards ?? []).filter((c) => (filter === "all" || c.subtopic_key === filter) && (!saved || saved.includes(c.id))), [cards, filter, saved]);
  const subs = useMemo(() => [...new Set((cards ?? []).map((c) => c.subtopic_key))], [cards]);
  const startAt = useMemo(() => (important ? 0 : Math.max(0, shown.findIndex((c) => !seen.includes(c.id)))), [shown]); // eslint-disable-line react-hooks/exhaustive-deps
  const cardW = Math.min(width - 32, 560);
  const cardH = Math.max(360, (boxH || winH - (important ? 111 : 167) - insets.bottom - 8) - 64);
  const fits = useMemo(() => shown.map((c) => fitCard(c, cardW, Math.round(cardH * 0.5))), [shown, cardW, cardH]); // Phase 59: the card fills the space (no scroll); 60 = the <- -> row
  useEffect(() => { setAt(startAt); }, [startAt, filter]);
  useEffect(() => { if (shown.length && at > shown.length - 1) setAt(shown.length - 1); }, [shown.length, at]); // keep the place in a shorter deck
  // REQ-190: the card on screen, the first one too, counts as seen after 2 s.
  const current = shown[at]?.id;
  useEffect(() => {
    if (!current) return;
    const t = setTimeout(() => markSeen(current), 2000);
    return () => clearTimeout(t);
  }, [current, markSeen]);
  // Phase 59 (REQ-1243): the figures 2 cards ahead are fetched before they are needed (code-drawn ones need nothing)
  useEffect(() => { shown.slice(at + 1, at + 3).forEach((c) => { if (c.figure?.url) void Image.prefetch(c.figure.url); }); }, [at, shown]);
  const render = useCallback((i: number, active: boolean) => {
    const item = shown[i];
    return item ? <CardFace card={item} glyphs={glyphs} subtopic={names[item.subtopic_id] ?? names[item.subtopic_key]} w={cardW} h={cardH} hue={hue} index={i} total={shown.length} active={active} fit={fits[i]} /> : null;
  }, [shown, glyphs, names, cardW, cardH, hue, fits]);
  const top = shown[at];
  const starred = !!top && fav_cards.includes(top.id);
  const actions = top ? <>
    <Balloon testID="witcard-important" icon="star" label="Important" on={!!starred} hue={hue} onPress={() => toggleCard(top.id)} pop />
    <Balloon testID="witcard-power" icon="bolt" label="Power" hue={hue} dot={!!fits[at]?.more} onPress={() => setPower(top)} />
  </> : null;

  return (
    <Page wash="water" testID="cards-page" title={important ? "Important" : "Wit Cards"} subtitle={shown.length ? `${at + 1} / ${shown.length}` : undefined} scroll={false}>
      {important ? null : <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chips} contentContainerStyle={styles.chipRow}>
        {["all", ...subs].map((k) => <Chip key={k} k={k} label={k === "all" ? "All" : names[k] ?? k} selected={sel === k} onPick={choose} />)}
      </ScrollView>}
      {/* Phase 59: n / N (header) plus a thin progress line */}
      <View testID="cards-progress" style={[styles.track, { backgroundColor: hue.wash }]}>
        <View style={[styles.fill, { backgroundColor: hue.stroke, width: `${shown.length ? ((at + 1) / shown.length) * 100 : 0}%` }]} />
      </View>
      {cards === null ? <View style={{ paddingHorizontal: 16 }}><Loading testID="cards-loading" shape="deck" /></View> : offline ? (
        <GlassError textTestID="cards-offline" text={OFFLINE_CARDS} style={{ marginHorizontal: 16 }} />
      ) : important && !shown.length ? (
        <View testID="important-empty" style={styles.empty}><T variant="callout" style={{ textAlign: "center" }}>Koi card Important nahi. Card par Important dabao, yahan milega.</T></View>
      ) : (
        <View testID="witcard-deck-box" style={[styles.deckBox, { paddingBottom: insets.bottom + 8 }]} onLayout={(e) => setBoxH(e.nativeEvent.layout.height - insets.bottom - 16)}>
          <DeckRise style={styles.center}><Deck n={shown.length} at={Math.min(at, Math.max(0, shown.length - 1))} onAt={setAt} w={cardW} h={cardH} hue={hue} render={render} actions={actions} /></DeckRise>
        </View>
      )}
      <PowerSheet card={power} more={power ? fits[shown.indexOf(power)]?.more : undefined} onClose={() => setPower(null)} />
      <View style={{ height: 4 }} />
    </Page>
  );
}

const Chip = memo(function Chip({ k, label, selected, onPick }: { k: string; label: string; selected: boolean; onPick: (k: string) => void }) {
  const { colors } = useTheme();
  const w = useWaterChip(selected); // Phase 34e: pearl water-glass chips; the chosen one a water fill in the exam's ink
  return (
    <PressScale testID={`cards-filter-${k}`} accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ selected }} onPress={() => onPick(k)}
      style={styles.chipHit}>
      {/* Phase 59 (Q-564): a 44 pt target around the 36 pt chip */}
      <View style={[styles.chip, w.style]}>
        {selected ? <OutlineDraw on color={w.ink} radius={18} /> : null}
        <T variant="caption" numberOfLines={1} style={{ color: selected ? w.ink : colors.textSecondary }}>{label}</T>
      </View>
    </PressScale>
  );
});


const styles = StyleSheet.create({
  deckBox: { flex: 1, paddingTop: 8 },
  track: { height: 3, marginHorizontal: 16, borderRadius: 2, overflow: "hidden" },
  fill: { height: 3, borderRadius: 2 },
  center: { flex: 1, alignItems: "center" },
  empty: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 32 },
  chips: { flexGrow: 0, height: 56 },
  chipRow: { gap: 8, paddingHorizontal: 16, alignItems: "center" },
  chipHit: { height: 44, flexShrink: 0, justifyContent: "center" },
  chip: { height: 36, flexShrink: 0, borderRadius: 18, borderWidth: 1, paddingHorizontal: 14, justifyContent: "center", maxWidth: 220 },
});
