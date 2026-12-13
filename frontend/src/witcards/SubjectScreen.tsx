// Subject page (Phase 4, pockets m–n): Class 11 / Class 12 tabs (remembers the last one), the chapter list with
// subtopic and card counts or "Soon", Biology grouped Botany / Zoology, and a Favourites button.
import { useLocalSearchParams, useRouter } from "expo-router";
import { memo, useEffect, useMemo, useState } from "react";
import { StyleSheet, View } from "react-native";

import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { GlassCard, PressScale, Segmented } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ProgressRing } from "@/src/kit/motion2";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { Marker, subjectHueKey, useExamHue, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";
import { Chapter, loadCounts, loadSyllabus, subjectChapters, useMarks } from "@/src/witcards/data";
import { IconAction, Loading, Page } from "@/src/witcards/Page";

type Cls = "Class 11" | "Class 12";
const TABS: { value: Cls; label: string; testID: string }[] = [
  { value: "Class 11", label: "Class 11", testID: "subject-tab-11" },
  { value: "Class 12", label: "Class 12", testID: "subject-tab-12" },
];

export default function SubjectPage() {
  const { subject } = useLocalSearchParams<{ subject: string }>();
  const router = useRouter();
  const { exam } = usePrefs();
  const ex = exam ?? "JEE";
  const sid = isSubjectId(subject) ? subject : "physics";
  const name = SUBJECTS[sid].name;
  const [cls, setCls] = useState<Cls>("Class 11");
  const [syl, setSyl] = useState<Awaited<ReturnType<typeof loadSyllabus>> | undefined>(undefined);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const tabKey = `witcards.tab.${sid}`;

  useEffect(() => { void storage.getItem<string>(tabKey, "Class 11").then((v) => setCls(v === "Class 12" ? "Class 12" : "Class 11")); }, [tabKey]);
  useEffect(() => { void loadSyllabus(ex).then(setSyl); void loadCounts(ex).then((c) => setCounts(c ?? {})); }, [ex]);
  const blocks = useMemo(() => subjectChapters(syl ?? null, name, cls), [syl, name, cls]);
  const seenBy = useSeenByChapter(counts);
  const { fav_chapters } = useMarks();
  // Phase 27b (Q-201): a class switch mounts the first rows in the tap frame and the rest on the next frame, so the
  // glide never shares one long frame with the whole new list. Rows are memoised, so marks/counts only touch their row.
  const [limit, setLimit] = useState(FIRST_ROWS);
  useEffect(() => {
    const f = requestAnimationFrame(() => setLimit(Infinity));
    return () => cancelAnimationFrame(f);
  }, [cls]);
  const pick = (v: Cls) => { if (v === cls) return; setLimit(FIRST_ROWS); setCls(v); void storage.setItem(tabKey, v); };
  let left = limit;
  const exHue = useExamHue();
  const h = useHues();

  return (
    <Page wash testID={`subject-${sid}`} title={name} subtitle={`${ex} · Wit Cards`}
      right={<IconAction testID="subject-favourites-button" icon="star" label="Favourites" onPress={() => router.push(`/favourites/${sid}`)} />}>
      <Segmented testID="subject-class-tabs" accessibilityLabel="Class" options={TABS} value={cls} onChange={pick} accent={exHue.stroke} />
      {syl === undefined ? <Loading testID="subject-loading" /> : syl === null ? (
        <T testID="subject-offline" variant="callout" tone="secondary">Internet nahi mil raha. Net check karke dobara try karo.</T>
      ) : blocks.map((b) => {
        const rows = b.chapters.slice(0, Math.max(0, left));
        left -= rows.length;
        return (
          <View key={b.group ?? "all"} style={{ gap: 10 }}>
            {b.group ? (
              <View style={styles.groupRow}>
                <View style={[styles.groupDot, { backgroundColor: h[subjectHueKey(b.group)].stroke }]} />
                <T testID={`subject-group-${b.group.toLowerCase()}`} variant="eyebrow" tone="tertiary" style={h[subjectHueKey(b.group)].ink !== "#FFFFFF" ? { color: h[subjectHueKey(b.group)].ink } : undefined}>{b.group.toUpperCase()}</T>
              </View>
            ) : null}
            {rows.map((c) => <ChapterRow key={c.id} chapter={c} cards={counts[c.id] ?? 0} done={seenBy[c.id] ?? 0} fav={fav_chapters.includes(c.id)} />)}
          </View>
        );
      })}
    </Page>
  );
}

const FIRST_ROWS = 6;

const ChapterRow = memo(function ChapterRow({ chapter, cards, done, fav }: { chapter: Chapter; cards: number; done: number; fav: boolean }) {
  const { colors } = useTheme();
  const router = useRouter();
  const hue = useHues()[subjectHueKey(chapter.group ?? chapter.subject)];
  return (
    <PressScale testID={`chapter-row-${chapter.id}`} accessibilityRole="button" accessibilityLabel={chapter.name} onPress={() => router.push(`/chapter/${chapter.id}`)}>
      <GlassCard style={styles.row} tint={hue}>
        <Marker color={hue.stroke} top={18} bottom={18} left={7} />
        <View style={{ flex: 1, gap: 4 }}>
          <T variant="headline" numberOfLines={2}>{chapter.name}</T>
          <T testID={`chapter-row-${chapter.id}-meta`} variant="caption" tone="secondary">
            {chapter.subtopics.length} subtopics · {cards ? `${cards} Wit Cards` : "Soon"}
          </T>
        </View>
        {/* Icons sit in a View: on web a bare svg would paint under the glass blur layer and look smudged. */}
        <View style={styles.icons}>
          {cards ? <ProgressRing value={done / cards} size={26} testID={`chapter-row-${chapter.id}-ring`} color={hue.stroke} /> : null}
          {fav ? <Icon testID={`chapter-row-${chapter.id}-star`} name="star" size={18} color={colors.textLarge} strokeWidth={2} filled /> : null}
          <Icon name="chevronRight" size={16} color={colors.textSecondary} />
        </View>
      </GlassCard>
    </PressScale>
  );
});

/** Seen cards per chapter (Phase 27b rings): each chapter's cached card ids (saved when its deck was opened) met with the
 * seen marks; 0 until the deck has been opened once on this phone. One read for the whole screen, after first paint. */
function useSeenByChapter(counts: Record<string, number>) {
  const { seen } = useMarks();
  const [ids, setIds] = useState<Record<string, string[]>>({});
  const withCards = Object.keys(counts).filter((k) => counts[k] > 0).sort().join(",");
  useEffect(() => {
    if (!withCards) return;
    let alive = true;
    void Promise.all(withCards.split(",").map((id) => storage.getItem(`witcards.chapter.${id}`, "").then((raw) => {
      try { return [id, typeof raw === "string" && raw ? (JSON.parse(raw) as { cards: { id: string }[] }).cards.map((c) => c.id) : []] as const; } catch { return [id, []] as const; }
    }))).then((rows) => { if (alive) setIds(Object.fromEntries(rows)); });
    return () => { alive = false; };
  }, [withCards]);
  return useMemo(() => {
    const set = new Set(seen);
    return Object.fromEntries(Object.entries(ids).map(([k, v]) => [k, v.filter((x) => set.has(x)).length]));
  }, [ids, seen]);
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14 },
  groupRow: { marginTop: 8, justifyContent: "center" },
  groupDot: { position: "absolute", left: -11, width: 6, height: 6, borderRadius: 3 }, // in the margin: the label keeps its place
  icons: { flexDirection: "row", alignItems: "center", gap: 10 },
});
