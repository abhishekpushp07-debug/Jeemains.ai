// "Random sawaal": a subject's chapters in a sheet over the same screen (the owner, 2 Dec 2026): add a subject, add
// or take away its chapters, without going back to step 1. The ticks are the same ones step 1 shows (src/choice/store.ts),
// so both steps always agree; a chapter taken away takes its questions and its "Random sawaal" mark with it, as there.
import React from "react";
import { ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { Press, T } from "@/src/components/ui";
import { DSheet, Pill } from "@/src/components/design";
import { colors, space, subjectColor } from "@/src/theme";
import { Bank, Chapter, SHORT, Subject } from "./api";
import { subjectWash } from "./looks";
import { Tick } from "./parts";
import { hasChapter, toggleChapter } from "./store";

function Row({ c, subject }: { c: Chapter; subject: Subject }) {
  const on = hasChapter(c.id);
  return <Press testID={`choice-shuffle-sheet-chapter-${c.id}`} onPress={() => toggleChapter(c.id)} scaleTo={0.99} accessibilityRole="checkbox"
    accessibilityState={{ checked: on }} accessibilityLabel={`${c.title}, ${c.count} sawaal${on ? ", chuna hua" : ""}`}
    style={[styles.row, on && { borderColor: subjectColor(subject), backgroundColor: subjectWash(subject) }]}>
    <Tick on={on} color={subjectColor(subject)} />
    <View style={styles.grow}>
      <T w="heavy" size={14.5} numberOfLines={2}>{c.n ? `${c.n}. ` : ""}{c.title}</T>
      <T size={12} color={colors.muted} numberOfLines={1}>{c.count} sawaal{c.mcq || c.integer ? ` · ${c.mcq} MCQ · ${c.integer} numerical` : ""}</T>
    </View>
  </Press>;
}

/** `subject` = whose chapters are open (null = shut). Every tick lands at once; "Ho gaya" only closes. */
export function ChapterSheet({ bank, subject, onClose }: { bank: Bank; subject: Subject | null; onClose: () => void }) {
  const { height } = useWindowDimensions();
  const list = bank.subjects.find(s => s.name === subject)?.chapters || [];
  const ticked = list.filter(c => hasChapter(c.id)).length;
  return <DSheet testID="choice-shuffle-chapters-sheet" visible={!!subject} onClose={onClose} scroll={false} title={subject ? `${SHORT[subject]} ke chapters` : ""}>
    <T testID="choice-shuffle-sheet-count" size={12.5} color={colors.muted}>{ticked ? `${ticked} chune` : "Abhi koi nahi chuna"} · tick karo ya hatao, sawaal inhi se random aayenge</T>
    <ScrollView style={{ maxHeight: Math.round(height * 0.56) }} contentContainerStyle={styles.list} showsVerticalScrollIndicator={false}>
      {subject ? list.map(c => <Row key={c.id} c={c} subject={subject} />) : null}
    </ScrollView>
    <Pill testID="choice-shuffle-sheet-done" size="lg" label="Ho gaya" onPress={onClose} />
  </DSheet>;
}

const styles = StyleSheet.create({
  list: { gap: space.sm, paddingBottom: space.xs },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 60, paddingVertical: 9, paddingHorizontal: 14, borderRadius: 16, borderWidth: 1,
    borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card },
  grow: { flex: 1, minWidth: 0, gap: 2 },
});
