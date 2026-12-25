// Phase 94a (REQ-9404/9405): the chosen subjects' chapters, by subject and then Class 11 / Class 12. One glass card per
// class (not per row) with light rows inside: a check, the name and the remembered level badge ("L 37" or "New").
// Rows are memoised, so a tap re-renders only the row it changes; no blur anywhere in the list (Q-9402).
import { memo } from "react";
import { Pressable, StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { lab, type Hue, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import type { Chapter } from "@/src/witcards/data";
import { type MatchSubjectId, SUBJECT } from "./subjects";

type Section = { cls: string; chapters: Chapter[] }[];

export const SubjectSection = memo(function SubjectSection({ id, classes, picked, levels, soon, onToggle, onAll, onClear, head = true }: {
  id: MatchSubjectId; classes: Section; picked: Set<string>; levels: Record<string, number | undefined>; soon?: Set<string>;
  onToggle: (id: string) => void; onAll: (id: MatchSubjectId) => void; onClear: (id: MatchSubjectId) => void;
  /** phase 104: false under the subject tabs (the tab and the setup bar carry the name, count, Select all and Clear) */
  head?: boolean;
}) {
  const { colors } = useTheme();
  const s = SUBJECT[id];
  const hue = useHues()[subjectHueKey(s.group ?? s.syllabus)];
  const all = classes.flatMap((c) => c.chapters).filter((c) => !soon?.has(c.id));
  const n = all.filter((c) => picked.has(c.id)).length;
  return (
    <View testID={`match-section-${id}`} style={styles.section}>
      {head ? <View style={styles.head}>
        <View style={[styles.dot, { backgroundColor: hue.stroke }]} />
        <View style={{ flex: 1 }}>
          <T variant="section" accessibilityRole="header">{s.name}</T>
          <T testID={`match-section-${id}-count`} variant="caption" tone="secondary">{`${n} of ${all.length} chapters`}</T>
        </View>
        <TextPill testID={`match-select-all-${id}`} label="Select all" a11y={`Select all ${s.name} chapters`} onPress={() => onAll(id)} off={n === all.length} />
        <TextPill testID={`match-clear-${id}`} label="Clear" a11y={`Clear ${s.name} chapters`} onPress={() => onClear(id)} off={n === 0} />
      </View> : null}
      {classes.map((c) => c.chapters.length ? (
        <View key={c.cls} style={{ gap: 8 }}>
          <T testID={`match-class-${id}-${c.cls.slice(-2)}`} variant="eyebrow" style={{ color: colors.textTertiary, marginLeft: 4 }}>{c.cls.toUpperCase()}</T>
          <GlassCard radius={22}>
            {c.chapters.map((ch, i) => <ChapterRow key={ch.id} c={ch} on={picked.has(ch.id)} soon={!!soon?.has(ch.id)} level={levels[ch.id]} hue={hue} last={i === c.chapters.length - 1} onToggle={onToggle} />)}
          </GlassCard>
        </View>
      ) : null)}
    </View>
  );
});

const ChapterRow = memo(function ChapterRow({ c, on, soon, level, hue, last, onToggle }: { c: Chapter; on: boolean; soon?: boolean; level?: number; hue: Hue; last: boolean; onToggle: (id: string) => void }) {
  const { colors, scheme } = useTheme();
  return (
    <Pressable testID={`match-chapter-${c.id}`} accessibilityRole="checkbox" accessibilityState={{ checked: on }} aria-checked={on} accessibilityLabel={soon ? `${c.name}, coming soon` : `${c.name}, ${level ? `level ${level}` : "new"}`} disabled={soon} aria-disabled={soon}
      onPress={() => onToggle(c.id)} style={({ pressed }) => [styles.row, pressed && { backgroundColor: colors.surfaceSecondary }, soon && { opacity: 0.55 }]}>
      <View style={[styles.check, on ? { backgroundColor: hue.stroke, borderColor: hue.stroke, boxShadow: `0 0 10px ${hue.wash.replace(/[\d.]+\)$/, "0.6)")}` } : { borderColor: colors.textTertiary }]}>
        {on ? <Icon name="check" size={13} color="#FFFFFF" strokeWidth={2.6} /> : null}
      </View>
      <T variant="label" numberOfLines={2} style={[styles.name, { color: colors.text }]}>{c.name}</T>
      <View testID={`match-chapter-${c.id}-badge`} style={[styles.badge, level
        ? { backgroundColor: hue.wash.replace(/[\d.]+\)$/, scheme === "light" ? "0.14)" : "0.22)"), borderColor: hue.stroke + "88" }
        : { backgroundColor: scheme === "light" ? lab.pearl.light : "rgba(255,255,255,0.06)", borderColor: colors.hairline }]}>
        <T variant="caption" style={[styles.badgeT, { color: level && !soon ? hue.ink : colors.textSecondary }]}>{soon ? "Coming soon" : level ? `L ${level}` : "New"}</T>
      </View>
      {last ? null : <View style={[styles.sep, { backgroundColor: colors.hairline }]} />}
    </Pressable>
  );
});

/** A small glass text button (Select all / Clear); dimmed when it would change nothing. */
export function TextPill({ testID, label, a11y, onPress, off }: { testID: string; label: string; a11y: string; onPress: () => void; off?: boolean }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={testID} accessibilityRole="button" accessibilityLabel={a11y} accessibilityState={{ disabled: !!off }} onPress={onPress} hitSlop={6}
      style={({ pressed }) => [styles.pill, { borderColor: colors.hairline, backgroundColor: colors.glassTop, opacity: off ? 0.5 : pressed ? 0.75 : 1 }]}>
      <T variant="caption" style={{ color: colors.text }}>{label}</T>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  section: { gap: 12 },
  head: { flexDirection: "row", alignItems: "center", gap: 8 },
  dot: { width: 8, height: 8, borderRadius: 4, marginRight: 2 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 54, paddingHorizontal: 14, paddingVertical: 10 },
  check: { width: 24, height: 24, borderRadius: 12, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  name: { flex: 1, fontSize: 14.5, lineHeight: 19 },
  badge: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 9, minHeight: 24, minWidth: 46, alignItems: "center", justifyContent: "center" },
  badgeT: { fontSize: 11.5, lineHeight: 14, fontVariant: ["tabular-nums"] },
  sep: { position: "absolute", left: 50, right: 14, bottom: 0, height: StyleSheet.hairlineWidth },
  pill: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 12, minHeight: 32, justifyContent: "center" },
});
