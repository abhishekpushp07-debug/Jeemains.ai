// Phase 34d Design Lab: the data every variant shows (real chapters, counts, seen progress and favourites) and the small
// shared parts. Nothing here is used by a live screen.
import { useEffect, useMemo, useState } from "react";
import { StyleSheet } from "react-native";

import { Icon, type IconName } from "@/src/icons/Icon";
import { lab, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { type Chapter, type ChapterCards, loadChapterCards, loadCounts, loadSyllabus, subjectChapters, useMarks } from "@/src/witcards/data";
import { metaLine, subtopicLine, useSeenByChapter } from "@/src/witcards/SubjectScreen";

export { metaLine, subtopicLine };

export type Cls = "Class 11" | "Class 12";
export type LabExam = "JEE" | "NEET";
export const LAB_SUBJECT: Record<LabExam, { name: string; icon: IconName; card: string }> = {
  JEE: { name: "Physics", icon: "atom", card: "jee-phy-11-laws-of-motion" },
  NEET: { name: "Biology", icon: "dna", card: "neet-bio-11-cell-the-unit-of-life" },
};
export type Block = { group: string | null; chapters: Chapter[] };
export type LabData = {
  exam: LabExam; subject: string; icon: IconName; blocks: Block[]; ready: boolean;
  counts: Record<string, number>; done: Record<string, number>; favs: string[];
  totals: { chapters: number; cards: number; seen: number };
  card: ChapterCards | null;
};

export function useLabData(exam: LabExam, cls: Cls): LabData {
  const s = LAB_SUBJECT[exam];
  const [syl, setSyl] = useState<Awaited<ReturnType<typeof loadSyllabus>> | undefined>(undefined);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const [card, setCard] = useState<ChapterCards | null>(null);
  useEffect(() => {
    setSyl(undefined);
    void loadSyllabus(exam).then(setSyl);
    void loadCounts(exam).then((c) => setCounts(c ?? {}));
    void loadChapterCards(s.card).then(setCard);
  }, [exam, s.card]);
  const blocks = useMemo(() => subjectChapters(syl ?? null, s.name, cls), [syl, s.name, cls]);
  const done = useSeenByChapter(counts);
  const { fav_chapters } = useMarks();
  const totals = useMemo(() => {
    const all = blocks.flatMap((b) => b.chapters);
    return { chapters: all.length, cards: all.reduce((n, c) => n + (counts[c.id] ?? 0), 0), seen: all.reduce((n, c) => n + (done[c.id] ?? 0), 0) };
  }, [blocks, counts, done]);
  return { exam, subject: s.name, icon: s.icon, blocks, ready: syl !== undefined, counts, done, favs: fav_chapters, totals, card };
}

/** "Newton's first law · Momentum · +4": the first subtopics of a chapter, as a quiet second line. */

/** The section header of a Wit Card look under each variant. */
export function LookHeader({ label, onDeep }: { label: string; onDeep?: boolean }) {
  const { colors } = useTheme();
  return <T variant="eyebrow" style={[styles.look, { color: onDeep ? lab.onDeepSoft : colors.textTertiary }]}>{label}</T>;
}

export function Star({ on, color }: { on: boolean; color: string }) {
  return on ? <Icon name="star" size={16} color={color} strokeWidth={2} filled /> : null;
}

const styles = StyleSheet.create({
  look: { marginTop: 8, marginBottom: 2, letterSpacing: 1.6 },
});
