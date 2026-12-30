// Phase 138 (REQ-13801..13815): Wit Cards' chapter chooser and chapter strip data. Everything comes from the phone:
// the exam's syllabus (cached) for the Class 11 / 12 chapter lists, the story rings' slides (cached, loaded in the
// background, never awaited before a frame) for each chapter's card count, read count and opening card, and the last
// slide in front for "Continue". A syllabus chapter with no slides in its ring is "Soon".
import { useEffect, useMemo } from "react";

import type { StorySubject } from "@/src/home/homeConfig";
import { ChapterChooser, type ChooserSection, type ChooserTab } from "@/src/kit/ChapterChooser";
import { chaptersOf, EXAM_SUBJECTS, type MatchSubjectId, SUBJECT, type Syllabus } from "@/src/match/ui/setup/subjects";
import { radius, space, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { Pressable, StyleSheet, View } from "react-native";
import { Icon } from "@/src/icons/Icon";
import { hasContent, lastPlace, loadDoc, ringChapters, ringDoc, useStoriesTick, type StoryChapter } from "./api";

export type Exam = "JEE" | "NEET";
export type Place = { ring: string; at: string }; // a ring and the slide id to open at
export const subjectOfRing = (ring: string) => ring.split("-")[1] as MatchSubjectId;
export const examOfRing = (ring: string): Exam => (ring.startsWith("neet-") ? "NEET" : "JEE");
const ringsFor = (exam: Exam, id: MatchSubjectId) => (["11", "12"] as const).map((c) => `${exam.toLowerCase()}-${id}-${c}`);
export const storySubject = (id: MatchSubjectId) => SUBJECT[id].name as StorySubject;

/** The exam's rings' slides, warmed from the phone's copy in the background (re-renders as each arrives). */
export function useExamRings(exam: Exam) {
  const tick = useStoriesTick();
  useEffect(() => {
    let live = true;
    void (async () => { for (const id of EXAM_SUBJECTS[exam].flatMap((s) => ringsFor(exam, s))) { if (!live) return; if (hasContent(id) || !ringDoc(id)) await loadDoc(id).catch(() => null); } })();
    return () => { live = false; };
  }, [exam]);
  return tick;
}

/** One subject's chapters: chooser sections (Class 11 / 12, syllabus order) and the playable ones in order (the strip). */
export function useSubjectChapters(exam: Exam, id: MatchSubjectId, syl: Syllabus | null | undefined, current?: string) {
  const tick = useStoriesTick();
  return useMemo(() => {
    void tick;
    const byKey = new Map<string, StoryChapter>();
    const perRing = ringsFor(exam, id).map((r) => ringChapters(ringDoc(r)));
    perRing.flat().forEach((c) => byKey.set(c.key, c));
    const used = new Set<string>();
    const sections: ChooserSection[] = chaptersOf(syl ?? null, id).map((g, k) => {
      const rows = g.chapters.map((ch) => {
        const c = byKey.get(ch.id);
        if (c) used.add(c.key);
        return { id: ch.id, name: ch.name, soon: !c, current: ch.id === current, meta: c ? `${c.count} cards · ${c.read}/${c.count}` : undefined };
      });
      // a ring chapter the syllabus doesn't name still shows (never lost)
      for (const c of perRing[k]) if (!used.has(c.key)) { used.add(c.key); rows.push({ id: c.key, name: c.name, soon: false, current: c.key === current, meta: `${c.count} cards · ${c.read}/${c.count}` }); }
      return { title: g.cls, data: rows };
    });
    const strip = sections.flatMap((s) => s.data.filter((r) => !r.soon));
    return { sections, strip, byKey, loading: !perRing.some((r) => r.length) };
  }, [exam, id, syl, current, tick]);
}

/** "Continue: <chapter> · n/total" - the last slide in front, if its ring is on the phone. */
export function useContinue() {
  useStoriesTick();
  const l = lastPlace();
  const d = l ? ringDoc(l.ring) : null;
  if (!l || !d) return null;
  const i = d.slides.findIndex((s) => s.id === l.id);
  if (i < 0) return null;
  const c = ringChapters(d).find((x) => i >= x.start && i < x.start + x.count);
  return c ? { name: c.name, pos: i - c.start + 1, count: c.count, place: { ring: l.ring, at: l.id } as Place, exam: examOfRing(l.ring) } : null;
}

/** The chooser for Wit Cards: subject sub-tabs, Class 11 / 12 chapters, the Continue row. Picks one chapter. */
export function StoryChooser({ exam, tab, onTab, syl, current, onPlace, testID, bottomPad }: {
  exam: Exam; tab: MatchSubjectId; onTab: (id: MatchSubjectId) => void; syl: Syllabus | null | undefined; current?: string;
  onPlace: (p: Place) => void; testID: string; bottomPad?: number;
}) {
  const { colors } = useTheme();
  const hues = useHues();
  useExamRings(exam);
  const { sections, byKey, loading } = useSubjectChapters(exam, tab, syl, current);
  const cont = useContinue();
  const tabs: ChooserTab[] = EXAM_SUBJECTS[exam].map((id) => ({ id, label: SUBJECT[id].name, icon: SUBJECT[id].icon }));
  const accent = hues[subjectHueKey(SUBJECT[tab].group ?? SUBJECT[tab].syllabus)].stroke;
  const top = cont && cont.exam === exam ? (
    <Pressable testID={`${testID}-continue`} accessibilityRole="button" accessibilityLabel={`Continue: ${cont.name}, ${cont.pos} of ${cont.count}`} onPress={() => onPlace(cont.place)}
      style={({ pressed }) => [styles.cont, { borderColor: colors.rimBright, backgroundColor: pressed ? colors.surfaceSecondary : colors.glassTop }]}>
      <View style={[styles.play, { backgroundColor: colors.ctaFill }]}><Icon name="arrowRight" size={16} color={colors.ctaLabel} /></View>
      <View style={{ flex: 1 }}>
        <T variant="caption" tone="secondary">Continue</T>
        <T testID={`${testID}-continue-text`} variant="label" numberOfLines={1} style={{ color: colors.text }}>{`${cont.name} · ${cont.pos}/${cont.count}`}</T>
      </View>
    </Pressable>
  ) : null;
  return (
    <ChapterChooser testID={testID} tabs={tabs} tab={tab} onTab={(id) => onTab(id as MatchSubjectId)} sections={sections} accent={accent} top={top} loading={loading || syl === undefined}
      bottomPad={bottomPad} onPick={(key) => { const c = byKey.get(key); if (c) onPlace({ ring: c.ring, at: c.at }); }} />
  );
}

const styles = StyleSheet.create({
  cont: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 60, paddingHorizontal: 14, paddingVertical: 10, borderRadius: radius.lg, borderWidth: 1 },
  play: { width: 32, height: 32, borderRadius: 16, alignItems: "center", justifyContent: "center" },
});
