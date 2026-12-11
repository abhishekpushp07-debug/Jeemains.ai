// Subject page (Phase 4, pockets m–n): Class 11 / Class 12 tabs (remembers the last one), the chapter list with
// subtopic and card counts or "Soon", Biology grouped Botany / Zoology, and a Favourites button.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";

import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { GlassCard, PressScale, Segmented } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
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
  const pick = (v: Cls) => { setCls(v); void storage.setItem(tabKey, v); };
  const blocks = subjectChapters(syl ?? null, name, cls);

  return (
    <Page testID={`subject-${sid}`} title={name} subtitle={`${ex} · Wit Cards`}
      right={<IconAction testID="subject-favourites-button" icon="star" label="Favourites" onPress={() => router.push(`/favourites/${sid}`)} />}>
      <Segmented testID="subject-class-tabs" accessibilityLabel="Class" options={TABS} value={cls} onChange={pick} />
      {syl === undefined ? <Loading testID="subject-loading" /> : syl === null ? (
        <T testID="subject-offline" variant="callout" tone="secondary">Internet nahi mil raha. Net check karke dobara try karo.</T>
      ) : blocks.map((b) => (
        <View key={b.group ?? "all"} style={{ gap: 10 }}>
          {b.group ? <T testID={`subject-group-${b.group.toLowerCase()}`} variant="eyebrow" tone="tertiary" style={styles.group}>{b.group.toUpperCase()}</T> : null}
          {b.chapters.map((c) => <ChapterRow key={c.id} chapter={c} cards={counts[c.id] ?? 0} onPress={() => router.push(`/chapter/${c.id}`)} />)}
        </View>
      ))}
    </Page>
  );
}

function ChapterRow({ chapter, cards, onPress }: { chapter: Chapter; cards: number; onPress: () => void }) {
  const { colors } = useTheme();
  const { fav_chapters } = useMarks();
  return (
    <PressScale testID={`chapter-row-${chapter.id}`} accessibilityRole="button" accessibilityLabel={chapter.name} onPress={onPress}>
      <GlassCard style={styles.row}>
        <View style={{ flex: 1, gap: 4 }}>
          <T variant="headline" numberOfLines={2}>{chapter.name}</T>
          <T testID={`chapter-row-${chapter.id}-meta`} variant="caption" tone="secondary">
            {chapter.subtopics.length} subtopics · {cards ? `${cards} Wit Cards` : "Soon"}
          </T>
        </View>
        {/* Icons sit in a View: on web a bare svg would paint under the glass blur layer and look smudged. */}
        <View style={styles.icons}>
          {fav_chapters.includes(chapter.id) ? <Icon testID={`chapter-row-${chapter.id}-star`} name="star" size={18} color={colors.textLarge} strokeWidth={2} filled /> : null}
          <Icon name="chevronRight" size={16} color={colors.textSecondary} />
        </View>
      </GlassCard>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14 },
  group: { marginTop: 8 },
  icons: { flexDirection: "row", alignItems: "center", gap: 10 },
});
