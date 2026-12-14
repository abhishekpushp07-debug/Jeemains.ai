// Favourites (pocket q): starred chapters and starred Wit Cards of one subject.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { useWindowDimensions } from "react-native";

import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Marker, subjectHueKey, useHues } from "@/src/tint/tint";
import { useWaterHue } from "@/src/tint/water";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { T } from "@/src/type/Text";
import { Chapter, loadChapterCards, loadCounts, loadSyllabus, subjectChapters, useMarks, WitCard } from "@/src/witcards/data";
import { Page } from "@/src/witcards/Page";
import { EmptyState } from "@/src/kit/WaterKit";
import { WitCardView } from "@/src/witcards/WitCardView";

export default function Favourites() {
  const { subject } = useLocalSearchParams<{ subject: string }>();
  const router = useRouter();
  const { width } = useWindowDimensions();
  const { exam } = usePrefs();
  const ex = exam ?? "JEE";
  const sid = isSubjectId(subject) ? subject : "physics";
  const { fav_cards, fav_chapters, toggleCard } = useMarks();
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [cards, setCards] = useState<WitCard[]>([]);
  const [glyphs, setGlyphs] = useState<Record<string, string>>({});
  useEffect(() => {
    void (async () => {
      const [syl, counts] = await Promise.all([loadSyllabus(ex), loadCounts(ex)]);
      const all = (["Class 11", "Class 12"] as const).flatMap((c) => subjectChapters(syl, SUBJECTS[sid].name, c).flatMap((b) => b.chapters));
      setChapters(all);
      const withCards = all.filter((c) => (counts ?? {})[c.id]);
      const loaded = await Promise.all(withCards.map((c) => loadChapterCards(c.id)));
      setCards(loaded.flatMap((r) => r?.cards ?? []));
      setGlyphs(Object.assign({}, ...loaded.map((r) => r?.glyphs ?? {})));
    })();
  }, [ex, sid]);
  const h = useHues();
  const wHue = useWaterHue();
  const favChapters = chapters.filter((c) => fav_chapters.includes(c.id));
  const favCards = cards.filter((c) => fav_cards.includes(c.id));

  return (
    <Page wash="water" testID="favourites-page" title="Favourites" subtitle={SUBJECTS[sid].name}>
      {!favChapters.length && !favCards.length ? <EmptyState kind="favourites" testID="favourites-empty-art"><T testID="favourites-empty" variant="callout" tone="secondary" style={{ textAlign: "center" }}>Star a card or chapter to keep it here</T></EmptyState> : null}
      {favChapters.map((c) => (
        <PressScale key={c.id} testID={`fav-chapter-${c.id}`} accessibilityRole="button" onPress={() => router.push(`/chapter/${c.id}`)}>
          <GlassCard style={{ padding: 14 }} tint={wHue}><Marker color={h[subjectHueKey(c.group ?? c.subject)].stroke} top={14} bottom={14} left={6} /><T variant="headline">{c.name}</T><T variant="caption" tone="secondary">{c.class}</T></GlassCard>
        </PressScale>
      ))}
      {favCards.map((c, i) => <WitCardView key={c.id} hue={h[subjectHueKey(c.chapter_id)]} water card={c} glyphs={glyphs} width={width - 32} index={i + 1} total={favCards.length} starred onStar={() => toggleCard(c.id)} />)}
    </Page>
  );
}
