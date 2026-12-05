// The small parts of High chance chapter-wise: the coverage line ("3% list dekh li") and its card, a chapter's row with
// its MCQ and numerical counts, and the review box with the website's own numbers.
import React from "react";
import { StyleSheet, View } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { Tick } from "@/src/choice/parts";
import { SHORT, timeLabel } from "@/src/choice/api";
import { colors, radius, space, subjectColor } from "@/src/theme";
import { Coverage, CwChapter, Review } from "./api";

const Bar = ({ percent, testID }: { percent: number; testID?: string }) => <View testID={testID} style={styles.bar}>
  <View style={[styles.fill, { width: `${Math.max(percent > 0 ? 2 : 0, percent)}%` }]} />
</View>;

/** "3% High chance list dekh li": a thin line; a tap opens "Mere High chance mocks". */
export function CoverageLine({ coverage, onPress, testID }: { coverage: Coverage; onPress?: () => void; testID: string }) {
  const body = <>
    <Icon name="chart-donut" size={18} color={colors.custom_hcBlood} />
    <View style={styles.grow}>
      <T testID={`${testID}-text`} w="bold" size={13.5} color={colors.custom_hcDeep}>{coverage.all.percent}% High chance list dekh li</T>
      <T size={11.5} color={colors.custom_hcSoft}>{coverage.all.seen} / {coverage.all.total} sawaal aapke mocks mein aa chuke</T>
    </View>
    {onPress ? <Glyph name="chevron-right" size={16} color={colors.custom_hcSoft} /> : null}
  </>;
  return onPress ? <Press testID={testID} onPress={onPress} scaleTo={0.99} accessibilityLabel={`${coverage.all.percent} percent High chance list dekh li. Mere High chance mocks`} style={styles.line}>{body}</Press>
    : <View testID={testID} style={styles.line}>{body}</View>;
}

/** The whole list and each subject: how much of it has come in his started mocks (a repeat counts once). */
export function CoverageCard({ coverage, testID }: { coverage: Coverage; testID: string }) {
  return <View testID={testID} style={styles.card}>
    <View style={styles.head}>
      <T testID={`${testID}-percent`} w="heavy" size={30} color={colors.custom_hcDeep}>{coverage.all.percent}%</T>
      <View style={styles.grow}>
        <T w="heavy" size={14} color={colors.custom_hcDeep}>High chance list dekh li</T>
        <T size={12} color={colors.custom_hcSoft}>{coverage.all.seen} / {coverage.all.total} sawaal · repeat ek hi baar gina</T>
      </View>
    </View>
    <Bar percent={coverage.all.percent} testID={`${testID}-bar`} />
    {coverage.subjects.map(({ name, part }) => <View key={name} testID={`${testID}-${name.toLowerCase()}`} style={styles.subject}>
      <View style={[styles.dot, { backgroundColor: subjectColor(name) }]} />
      <T w="bold" size={13} style={styles.grow}>{SHORT[name]}</T>
      <T size={12.5} color={colors.custom_softText}>{part.seen} / {part.total}</T>
      <T w="heavy" size={13} style={styles.pct}>{part.percent}%</T>
    </View>)}
  </View>;
}

/** A chapter in the list: tick, name, its MCQ and numerical counts. A tap ticks it. */
export const ChapterRow = React.memo(function ChapterRow({ c, on, onToggle }: { c: CwChapter; on: boolean; onToggle: (c: CwChapter) => void }) {
  const id = `hc-cw-chapter-${c.subject.toLowerCase()}-${c.key.replace(/[^a-z0-9]+/gi, "-")}`;
  return <Press testID={id} onPress={() => onToggle(c)} scaleTo={0.99} accessibilityRole="checkbox" accessibilityState={{ checked: on }}
    accessibilityLabel={`${c.name}, ${c.total} sawaal${on ? ", chuna hua" : ""}`} style={[styles.row, on && styles.rowOn]}>
    <Tick on={on} color={subjectColor(c.subject)} />
    <View style={styles.grow}>
      <T w="bold" size={14} numberOfLines={2}>{c.name}</T>
      <T testID={`${id}-kinds`} size={12} color={colors.muted}>{c.mcq} MCQ · {c.numerical} numerical</T>
    </View>
    <T testID={`${id}-total`} w="heavy" size={14}>{c.total}</T>
  </Press>;
});

/** The website's review: each chapter's share (new and again), then the whole mock. */
export function ReviewBox({ review, testID }: { review: Review; testID: string }) {
  const rows = review.rows.filter(r => r.n > 0);
  return <View testID={testID} style={styles.review}>
    {rows.map(r => <View key={r.subject + r.key} testID={`${testID}-row-${r.subject.toLowerCase()}-${r.key.replace(/[^a-z0-9]+/gi, "-")}`} style={styles.rrow}>
      <View style={[styles.dot, { backgroundColor: subjectColor(r.subject) }]} />
      <View style={styles.grow}>
        <T w="bold" size={13.5} numberOfLines={2}>{r.name}</T>
        <T size={11.5} color={colors.muted}>{r.new} naye · {r.again} dobara{r.more ? " · Zyada ×2" : ""}</T>
      </View>
      <T w="heavy" size={14}>{r.n}</T>
    </View>)}
    <View style={[styles.rrow, styles.total]}>
      <T w="heavy" size={14} style={styles.grow}>Poora mock</T>
      <T testID={`${testID}-count`} w="heavy" size={14}>{review.count} sawaal</T>
    </View>
    <View style={styles.rrow}>
      <T size={13} color={colors.custom_softText} style={styles.grow}>Time · marks</T>
      <T testID={`${testID}-time`} w="heavy" size={13}>{timeLabel(review.minutes)} · {review.maximum} marks</T>
    </View>
    <T testID={`${testID}-new`} size={12} color={colors.custom_softText}>{rows.reduce((n, r) => n + r.new, 0)} naye sawaal, {rows.reduce((n, r) => n + r.again, 0)} dobara aane wale.</T>
  </View>;
}

const styles = StyleSheet.create({
  grow: { flex: 1, minWidth: 0 },
  line: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 52, paddingHorizontal: space.md, paddingVertical: 8, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_hcRose, backgroundColor: colors.custom_hcPink },
  card: { gap: space.sm, padding: space.lg, borderRadius: 20, borderWidth: 1, borderColor: colors.custom_hcRose, backgroundColor: colors.custom_hcPink },
  head: { flexDirection: "row", alignItems: "center", gap: space.md },
  bar: { height: 8, borderRadius: radius.pill, backgroundColor: colors.custom_hcGlass, overflow: "hidden" },
  fill: { height: "100%", borderRadius: radius.pill, backgroundColor: colors.custom_hcBlood },
  subject: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 28 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  pct: { width: 44, textAlign: "right" },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 60, paddingHorizontal: space.md, paddingVertical: 10, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card },
  rowOn: { borderColor: colors.onSurface },
  review: { borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_cardRaised, paddingHorizontal: space.md, paddingBottom: space.md },
  rrow: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 48, paddingVertical: 6 },
  total: { borderTopWidth: 1, borderTopColor: colors.custom_cardLineStrong },
});
