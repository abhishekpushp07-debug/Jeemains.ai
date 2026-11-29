// One shift of the 2027 Jan Attempt: where its paper is (before the shift, coming, memory based, NTA official), the
// student's own state of it (Start / Resume / Result + Re-attempt, the first score and its All India rank) and the way
// to its Matched questions. The words of the state come from our server (backend/shift_papers.py WORDS).
// Under the paper's facts, a thin strip: how many of its questions are Easy, Medium, Hard and Extremely hard, each in
// its own colour. The website counts them and our server names them; a paper without them has no strip.
import React from "react";
import { StyleSheet, View } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { DCard, Pill } from "@/src/components/design";
import { colors, space } from "@/src/theme";
import { LEVEL_FILL } from "@/src/analysis/levels";
import { Shift, count, marks } from "./api";

type Props = {
  s: Shift; rankChip: boolean;
  onOpen: (s: Shift) => void; onResume: (s: Shift) => void; onResult: (s: Shift) => void; onMatched: (s: Shift) => void;
};

function labelInk(s: Shift) {
  if (s.state !== "paper") return s.state === "waiting" ? colors.custom_timerAmber : colors.custom_eyebrow;
  return s.paper!.source === "official" ? colors.custom_mint : colors.brandText;
}

function Buttons({ s, onOpen, onResume, onResult }: Omit<Props, "rankChip" | "onMatched">) {
  const m = s.mine;
  if (!m) return <Pill testID={`shift-open-${s.id}`} label="Open paper" iconRight="arrow-right" kind="brand" size="sm" onPress={() => onOpen(s)} />;
  if (m.action === "resume") return <Pill testID={`shift-resume-${s.id}`} label="Resume" iconRight="play" kind="brand" size="sm" onPress={() => onResume(s)} />;
  if (m.action === "result") return <>
    <Pill testID={`shift-result-${s.id}`} label="Result" icon="chart-box-outline" kind="outline" size="sm" onPress={() => onResult(s)} />
    <Pill testID={`shift-reattempt-${s.id}`} label="Re-attempt" iconRight="arrow-right" kind="light" size="sm" onPress={() => onOpen(s)} />
  </>;
  return <Pill testID={`shift-start-${s.id}`} label="Start" iconRight="arrow-right" kind="brand" size="sm" onPress={() => onOpen(s)} />;
}

export function ShiftCard({ s, rankChip, onOpen, onResume, onResult, onMatched }: Props) {
  const p = s.paper, first = s.mine?.first;
  const max = first?.maximum || p?.maximum;
  return <DCard testID={`shift-card-${s.id}`} style={[styles.card, !p && styles.quiet]}>
    <View style={styles.row}>
      <View style={styles.shift}><Icon name="clock-outline" size={12} color={colors.brandText} />
        <T testID={`shift-n-${s.id}`} size={10} w="heavy" color={colors.brandText} style={styles.caps}>SHIFT {s.n}</T>
      </View>
      {s.time ? <T testID={`shift-time-${s.id}`} size={12} w="semibold" color={colors.muted}>{s.time}</T> : null}
    </View>
    <T testID={`shift-label-${s.id}`} w={p ? "heavy" : "semibold"} size={p ? 13 : 14} color={labelInk(s)} style={p ? styles.caps : undefined}>{s.label}</T>
    {p ? <T testID={`shift-meta-${s.id}`} size={12.5} color={colors.muted}>
      {[`${p.count} questions`, p.minutes ? `${p.minutes} min` : "", p.maximum ? `${p.maximum} marks` : ""].filter(Boolean).join("  ·  ")}
    </T> : null}
    {s.levels.length ? <View testID={`shift-levels-${s.id}`} accessible accessibilityLabel={`Level: ${s.levels.map(l => `${l.n} ${l.name}`).join(", ")}`} style={styles.levels}>
      {s.levels.map(l => <View key={l.key} testID={`shift-level-${s.id}-${l.key}`} style={styles.level}>
        <View style={[styles.levelDot, { backgroundColor: LEVEL_FILL[l.key] }]} />
        <T w="heavy" size={12.5}>{l.n}</T>
        <T size={11.5} color={colors.muted}>{l.name}</T>
      </View>)}
    </View> : null}
    {s.note ? <T testID={`shift-note-${s.id}`} size={12} w="semibold" color={colors.custom_timerAmber}>{s.note}</T> : null}
    {first ? <View testID={`shift-score-${s.id}`} style={styles.score}>
      <T size={13} w="bold">Score {marks(first.score)}{max ? <T size={13} color={colors.muted}> / {max}</T> : null}</T>
      {rankChip && first.rank && first.n ? <View testID={`shift-rank-${s.id}`} style={styles.rank}>
        <T w="heavy" size={12.5} color={colors.custom_royalMaroon}>#{count(first.rank)} / {count(first.n)}</T>
        <T w="bold" size={10} color={colors.custom_eyebrow} style={styles.caps}>ALL INDIA</T>
      </View> : rankChip ? <T testID={`shift-rank-wait-${s.id}`} size={11.5} color={colors.custom_eyebrow}>Rank thodi der mein</T> : null}
    </View> : null}
    {s.mine && s.mine.attempts > 1 ? <T testID={`shift-attempts-${s.id}`} size={11} color={colors.custom_eyebrow}>{s.mine.attempts} attempts · rank sirf pehle attempt ka</T> : null}
    {s.matched > 0 ? <Press testID={`shift-matched-${s.id}`} onPress={() => onMatched(s)} scaleTo={0.98} accessibilityLabel={`${s.matched} matched. Open`} style={styles.matched}>
      <Icon name="link-variant" size={14} color={colors.custom_matchedInk} />
      <T w="bold" size={12.5} color={colors.custom_matchedInk} style={styles.grow}>{s.matched} matched</T>
      <Icon name="chevron-right" size={16} color={colors.custom_matchedInk} />
    </Press> : null}
    {p ? <View style={styles.actions}><Buttons s={s} onOpen={onOpen} onResume={onResume} onResult={onResult} /></View> : null}
  </DCard>;
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 6 },
  quiet: { paddingVertical: 14 },
  row: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: space.sm, marginBottom: 2 },
  shift: { flexDirection: "row", alignItems: "center", gap: 5, backgroundColor: colors.brandTertiary, paddingHorizontal: 10, height: 24, borderRadius: 12 },
  caps: { letterSpacing: 1.2 },
  // One line on most phones; on the narrowest the last level drops to a second line, never cut.
  levels: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", columnGap: 12, rowGap: 2, marginTop: 1 },
  level: { flexDirection: "row", alignItems: "center", gap: 4, minHeight: 20 },
  levelDot: { width: 7, height: 7, borderRadius: 4 },
  score: { flexDirection: "row", alignItems: "center", flexWrap: "wrap", gap: space.sm, marginTop: 2 },
  rank: { flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 10, height: 26, borderRadius: 13, backgroundColor: colors.custom_goldSoft, borderWidth: 1, borderColor: colors.custom_cardLine },
  matched: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 4, paddingHorizontal: 12, minHeight: 40, borderRadius: 12, backgroundColor: colors.custom_matchedGlass, borderWidth: 1, borderColor: colors.custom_matchedLine },
  grow: { flex: 1 },
  actions: { flexDirection: "row", flexWrap: "wrap", justifyContent: "flex-end", gap: space.sm, marginTop: space.sm },
});
