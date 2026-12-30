// Chapter page (pocket o): subtopics for easy navigation, "Start Wit Cards", seen X / N, star; "Soon" when empty.
import { GlassError } from "@/src/kit/WaterKit";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useMemo, useState } from "react";
import { StyleSheet, View } from "react-native";

import { PrimaryButton } from "@/src/account/ui";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import { useAccount } from "@/src/account/AccountProvider";
import { encodePicks, rf, uuid } from "@/src/rapid/api";
import { dealEarly } from "@/src/rapid/rounds";
import { useOneStart } from "@/src/rapid/useOneStart";
import { useTheme } from "@/src/theme";
import { soft, subjectHueKey, useExamHue, useHues } from "@/src/tint/tint";
import { useWaterHue } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { Chapter, loadChapterCards, loadSyllabus, useMarks, WitCard } from "@/src/witcards/data";
import { IconAction, Loading, Page } from "@/src/witcards/Page";
import type { Glyphs } from "@/src/witcards/WitCardView";
import { nextChapter, rememberPack, ringsOf } from "@/src/chapterstories/model";
import { StoryRail } from "@/src/chapterstories/Rail";
import { FlamePill } from "@/src/chapterstories/Flame";

export const SOON_CARDS = "Wit Cards jald aa rahe hain";
export const LOADING_CARDS = "Wit Cards load ho rahe hain…";
export const OFFLINE_CARDS = "Connect once to load this chapter";

export function findChapter(syl: Awaited<ReturnType<typeof loadSyllabus>>, id: string): Chapter | undefined {
  for (const s of syl?.subjects ?? []) for (const g of s.groups ?? [{ classes: s.classes ?? [] }]) for (const c of g.classes) {
    const hit = c.chapters.find((x) => x.id === id);
    if (hit) return hit;
  }
  return undefined;
}

export default function ChapterPage() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const note = useNote();
  const { colors, scheme } = useTheme();
  const ex = useExamHue();
  const wHue = useWaterHue(); // Phase 34e: the start card in the exam's water glass
  const hues = useHues(); // Phase 34c (before the early returns: hooks keep their order)
  const { seen, fav_chapters, toggleChapter, streak } = useMarks();
  const exam = id?.startsWith("neet-") ? "NEET" : "JEE";
  const { token, guestId } = useAccount();
  // Phase 135: the sprint is asked for the moment the button is tapped, while the card screen opens (as the arena's Start does,
  // Phase 24); the card screen takes this same request (same request_id and body, so the server deals it once).
  const once = useOneStart();
  const rapidFire = (c: Chapter) => once(() => {
    const r = uuid(), picks = [{ subject: c.subject, chapter: c.id }];
    const pr = token || guestId ? dealEarly(r, () => rf("/sessions", { token, guestId }, { method: "POST", body: { exam, request_id: r, mode: "fresh", picks, count: 30 } })) : undefined;
    router.push({ pathname: "/rapid/session", params: { exam, picks: encodePicks(picks), n: "30", r } });
    return pr;
  });
  const [chapter, setChapter] = useState<Chapter | null | undefined>(undefined);
  const [cards, setCards] = useState<WitCard[]>([]);
  const [glyphs, setGlyphs] = useState<Glyphs>({});
  const [next, setNext] = useState<Chapter | null>(null);
  const [offline, setOffline] = useState(false);
  const [loaded, setLoaded] = useState(false); // P124 (root): before the cards arrive the page says "loading", never "Soon"
  const [noLine, setNoLine] = useState(false); // Phase 109 (REQ-10902): the syllabus did not load - an error card with Retry, not "not found"
  const [tick, setTick] = useState(0);
  useEffect(() => {
    void loadSyllabus(exam).then((s) => { setNoLine(!s); setChapter(s ? findChapter(s, id ?? "") ?? null : null); setNext(s ? nextChapter(s, id ?? "") : null); });
    setLoaded(false);
    void loadChapterCards(id ?? "").then((r) => { setOffline(r === null); setCards(r?.cards ?? []); setGlyphs(r?.glyphs ?? {}); setLoaded(true); });
  }, [id, exam, tick]);
  // Phase 34f: the topic stories (rings with cards only); remembered so a ring opens its story from memory.
  const rings = useMemo(() => (chapter ? ringsOf(chapter, cards).filter((r) => r.cards.length) : []), [chapter, cards]);
  useEffect(() => { if (chapter && cards.length) rememberPack({ chapter, cards, glyphs, next }); }, [chapter, cards, glyphs, next]);
  const perSub = useMemo(() => cards.reduce<Record<string, number>>((m, c) => ({ ...m, [c.subtopic_key]: (m[c.subtopic_key] ?? 0) + 1 }), {}), [cards]);
  const seenHere = cards.filter((c) => seen.includes(c.id)).length;
  if (chapter === undefined) return <Page wash="water" testID="chapter-page" title=""><Loading testID="chapter-loading" shape="chapter" /></Page>;
  if (chapter === null && noLine) return <Page wash="water" testID="chapter-page" title="Chapter"><GlassError testID="chapter-error" textTestID="chapter-offline" text="Internet nahi mil raha. Net check karke Retry dabao." retry={{ label: "Retry", testID: "chapter-retry", onPress: () => { setChapter(undefined); setTick((t) => t + 1); } }} /></Page>;
  if (chapter === null) return <Page wash="water" testID="chapter-page" title="Chapter"><T variant="callout" tone="secondary">Chapter not found</T></Page>;
  const starred = fav_chapters.includes(chapter.id);
  const hue = hues[subjectHueKey(chapter.group ?? chapter.subject)];
  // Phase 34f: "Start Wit Cards" opens the first unseen card's topic story; a topic row opens its own story.
  const open = (sub?: string) => (!loaded ? undefined : cards.length ? router.push({ pathname: "/chapter-stories/[id]", params: sub ? { id: chapter.id, sub } : { id: chapter.id } }) : note(offline ? OFFLINE_CARDS : SOON_CARDS));

  return (
    <Page wash="water" testID="chapter-page" title={chapter.name} subtitle={`${chapter.subject}${chapter.group ? ` · ${chapter.group}` : ""} · ${chapter.class}`}
      right={<IconAction testID="chapter-star" icon="star" label={starred ? "Remove chapter from favourites" : "Add chapter to favourites"} on={starred} onPress={() => toggleChapter(chapter.id)} />}>
      {rings.length ? <StoryRail rings={rings} seen={seen} glyphs={glyphs} hue={hue} onOpen={(r) => open(r.key)} lead={<FlamePill streak={streak} />} leadW={96 + 8} /> : null}
      <GlassCard testID="chapter-start-card" style={styles.start} tint={wHue}>
        <T testID="chapter-seen" variant="callout" tone="secondary">{!loaded ? LOADING_CARDS : offline ? OFFLINE_CARDS : cards.length ? `Seen ${seenHere} / ${cards.length}` : SOON_CARDS}</T>
        {loaded && offline ? (  /* P124 (root b): the card fetch timed out - try again here, no need to leave the page */
          <PressScale testID="chapter-cards-retry" accessibilityRole="button" accessibilityLabel="Retry loading the cards" style={[styles.retry, { borderColor: colors.hairline }]} onPress={() => setTick((t) => t + 1)}>
            <T variant="label">Retry</T>
          </PressScale>
        ) : null}
        <PrimaryButton testID="chapter-start-button" label="Start Wit Cards" onPress={() => open()} disabled={!cards.length} arrow glow accent={soft(ex)} />
        <PressScale testID="chapter-rapid-fire" accessibilityRole="button" style={[styles.rapid, { borderColor: colors.hairline }]}
          onPress={() => rapidFire(chapter)}>
          <Icon name="bolt" size={16} color={colors.gold} strokeWidth={1.6} />
          <T variant="label">Rapid Fire this chapter</T>
        </PressScale>
      </GlassCard>
      <T variant="eyebrow" tone="tertiary" style={{ marginTop: 6 }}>SUBTOPICS</T>
      {chapter.subtopics.map((s) => {
        const key = s.id.split("-").pop() ?? "";
        const n = perSub[key] ?? 0;
        return (
          <PressScale key={s.id} testID={`subtopic-${key}`} accessibilityRole="button" accessibilityLabel={s.name} onPress={() => (!loaded ? undefined : n ? open(key) : note(offline ? OFFLINE_CARDS : SOON_CARDS))}>
            <View style={[styles.sub, { borderBottomColor: colors.hairline }]}>
              <T variant="caption" tone="tertiary" style={[styles.num, scheme === "light" && { color: hue.ink }]}>{s.section ?? "•"}</T>
              <T variant="label" style={{ flex: 1 }}>{s.name}</T>
              <T variant="caption" tone="secondary">{!loaded ? "…" : offline ? "—" : n ? `${n}` : "Soon"}</T>
              <Icon name="chevronRight" size={14} color={colors.textSecondary} />
            </View>
          </PressScale>
        );
      })}
    </Page>
  );
}

const styles = StyleSheet.create({
  start: { padding: 16, gap: 12 },
  rapid: { minHeight: 48, borderRadius: 24, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8 },
  retry: { minHeight: 44, borderRadius: 22, borderWidth: 1, alignSelf: "flex-start", paddingHorizontal: 20, alignItems: "center", justifyContent: "center" },
  sub: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 48, borderBottomWidth: StyleSheet.hairlineWidth },
  num: { width: 34 },
});
