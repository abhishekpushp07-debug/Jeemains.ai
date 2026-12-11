// All India Rapid result parts (REQ-435–439; the old app's DailyParts.tsx / DailyMisses.tsx): the result, the board and Misfires.
import { useEffect, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";

import { NameWithCrown } from "@/src/cup/Crown";
import { Avatar } from "@/src/duel/MatchParts";
import { DailyBoard, DailyMisses, DailyResult, grouped, secs, trio } from "@/src/daily/api";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Skeleton } from "@/src/kit/feedback";
import { RewardPanel } from "@/src/rapid/RewardPanel";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function ResultHead({ r }: { r: DailyResult }) {
  const { colors } = useTheme();
  const won = r.correct > 0, top = won ? (r.rank || 999) : 999;
  const title = top <= 10 ? "Top 10 in India!" : top <= 100 ? "Top 100 in India!" : "All India round done";
  return (
    <>
      <GlassCard testID="daily-result" style={[styles.card, styles.center, { borderColor: top <= 100 ? colors.gold : colors.hairline, borderWidth: 1 }]}>
        <T variant="eyebrow" style={{ color: colors.gold }}>{`ALL INDIA RAPID FIRE · ${r.day}`}</T>
        <T testID="daily-result-rank" variant="display" style={{ color: colors.gold }}>{r.rank ? `#${grouped(r.rank)} in India` : "Round complete"}</T>
        <T testID="daily-result-players" variant="callout" tone="secondary">{`of ${grouped(r.players)} player${r.players === 1 ? "" : "s"} today`}</T>
        <View style={styles.stats}>
          <View style={styles.stat}><T testID="daily-result-correct" variant="title">{`${r.correct}/${r.total}`}</T><T variant="caption" tone="tertiary">cards right</T></View>
          <View style={styles.stat}><T testID="daily-result-time" variant="title">{secs(r.ms)}</T><T variant="caption" tone="tertiary">total time</T></View>
        </View>
      </GlassCard>
      <T testID="daily-reward-title" variant="headline" style={{ color: top <= 100 ? colors.gold : colors.text }}>{title}</T>
      {r.reward ? <RewardPanel r={r.reward} fresh /> : null}
    </>
  );
}

export function BoardList({ b }: { b: DailyBoard | null }) {
  const { colors } = useTheme();
  if (!b) return <Skeleton rows={3} height={44} testID="daily-board-loading" />;
  const me = b.items.find((x) => x.you);
  return (
    <GlassCard testID="daily-board" style={styles.card}>
      <T variant="headline">All India board · today</T>
      <T variant="caption" tone="tertiary">Most cards right wins; on a tie, the faster total time. Practice, not exam ranks.</T>
      {!b.items.length ? <T testID="daily-board-empty" variant="callout" tone="secondary">Nobody on today’s board yet.</T> : null}
      {b.items.map((x) => (
        <View key={x.rank} testID={`daily-board-row-${x.rank}`} style={[styles.row, x.you && { backgroundColor: colors.sapphireFill }]}>
          <T variant="label" style={[styles.rank, { color: x.rank <= 3 ? colors.gold : colors.textSecondary }]}>{`#${x.rank}`}</T>
          <Avatar p={{ name: x.name, avatar: x.avatar ?? null, frame: x.frame, pid: x.pid, bot: false, you: x.you }} size={34} />
          <View style={styles.flex}><NameWithCrown name={x.name} crown={x.crown} /><T variant="caption" tone="tertiary" numberOfLines={1}>{`Level ${x.level}${x.you ? " · you" : ""}`}</T></View>
          <T variant="label">{`${x.correct}/${b.total}`}</T>
          <T variant="caption" tone="secondary" style={styles.time}>{secs(x.ms)}</T>
        </View>
      ))}
      {!me && b.you.status === "done" && b.you.rank ? (
        <View testID="daily-board-you" style={[styles.row, { backgroundColor: colors.sapphireFill }]}>
          <T variant="label" style={styles.rank}>{`#${grouped(b.you.rank)}`}</T>
          <T variant="label" style={styles.flex}>You</T>
          <T variant="label">{`${b.you.correct}/${b.total}`}</T>
          <T variant="caption" tone="secondary" style={styles.time}>{secs(b.you.ms || 0)}</T>
        </View>
      ) : null}
    </GlassCard>
  );
}

const SHORT: Record<string, string> = { Mathematics: "Maths" };
export function Misfires({ exam, day }: { exam: string; day: string }) {
  const { colors } = useTheme();
  const who = useWho();
  const [m, setM] = useState<DailyMisses | null>(null);
  const [err, setErr] = useState("");
  const [only, setOnly] = useState<string | null>(null);
  useEffect(() => { void rf<DailyMisses>(`/daily/misses?exam=${exam}&day=${day}`, who).then(setM).catch((e) => setErr(e.message || "Could not get your cards")); }, [exam, day]); // eslint-disable-line react-hooks/exhaustive-deps
  if (err) return <T testID="daily-misses-error" variant="callout" style={{ color: colors.ruby }}>{err}</T>;
  if (!m) return <T testID="daily-misses-loading" variant="callout" tone="secondary">Getting your cards…</T>;
  const n = (k: string) => m.items.filter((c) => c.outcome === k).length;
  const subjects = [...new Set(m.items.map((c) => c.subject))];
  const items = m.items.filter((c) => !only || c.subject === only);
  const sealedLine = m.sealed ? `${m.sealed} card${m.sealed === 1 ? "" : "s"} you did not reach are not shown. All of India plays the same cards today, so their answers stay sealed.` : null;
  if (!m.items.length) return (
    <GlassCard testID="daily-misses-flawless" style={[styles.card, styles.center]}>
      <T variant="title">{m.sealed ? "Nothing to show here" : "No misfires. Flawless!"}</T>
      {!m.sealed ? <T variant="callout" tone="secondary">Every card right today.</T> : null}
      {sealedLine ? <T testID="daily-misses-sealed" variant="caption" tone="tertiary" style={styles.centerText}>{sealedLine}</T> : null}
    </GlassCard>
  );
  return (
    <View style={styles.gap}>
      <T testID="daily-misses-summary" variant="callout" tone="secondary">{`${n("incorrect")} wrong · ${n("timed_out")} timed out · ${n("skipped")} skipped`}</T>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipRow} contentContainerStyle={styles.chips}>
        {[null, ...subjects].map((s) => (
          <PressScale key={s ?? "all"} testID={`daily-misses-subject-${s ? s.toLowerCase() : "all"}`} accessibilityRole="button" accessibilityState={{ selected: only === s }} onPress={() => setOnly(s)}
            style={[styles.chip, { borderColor: only === s ? colors.gold : colors.hairline, backgroundColor: only === s ? colors.goldFill : undefined }]}>
            <T variant="caption" numberOfLines={1}>{`${s ? SHORT[s] ?? s : "All subjects"}, ${(s ? m.items.filter((c) => c.subject === s).length : m.items.length)}`}</T>
          </PressScale>
        ))}
      </ScrollView>
      {items.map((c) => (
        <GlassCard key={c.i} testID={`daily-miss-${c.i}`} style={styles.card}>
          <View style={styles.missTop}>
            <T variant="eyebrow" tone="tertiary" numberOfLines={1} style={styles.flex}>{`CARD ${c.i + 1} · ${c.subject.toUpperCase()}`}</T>
            <T testID={`daily-miss-${c.i}-outcome`} variant="caption" style={{ color: c.outcome === "incorrect" ? colors.ruby : colors.gold }}>{c.outcome === "incorrect" ? "Wrong" : c.outcome === "timed_out" ? "Timed out" : "Skipped"}</T>
          </View>
          <T variant="caption" tone="secondary" numberOfLines={1}>{c.chapter}</T>
          <T testID={`daily-miss-${c.i}-prompt`} variant="label">{c.prompt}</T>
          {c.formula ? <T testID={`daily-miss-${c.i}-formula`} variant="callout" style={{ color: colors.sapphire }}>{c.formula}</T> : null}
          {c.choice != null ? <T testID={`daily-miss-${c.i}-chosen`} variant="callout" style={{ color: colors.ruby }}>{`You chose: ${c.options[c.choice]}`}</T> : null}
          <T testID={`daily-miss-${c.i}-correct`} variant="callout" style={{ color: colors.emerald }}>{`Correct: ${c.options[c.answer]}`}</T>
          {c.explain ? <T testID={`daily-miss-${c.i}-explain`} variant="caption" tone="secondary">{c.explain}</T> : null}
        </GlassCard>
      ))}
      {sealedLine ? <T testID="daily-misses-sealed" variant="caption" tone="tertiary">{sealedLine}</T> : null}
      <T variant="caption" tone="tertiary">Wrong and timed-out cards are also kept in Revision cards in the lobby. Get one right there to clear it.</T>
    </View>
  );
}

export const footer = (exam: string) => `45 new ${trio(exam)} cards at midnight. Same cards for everyone, one try.`;

const styles = StyleSheet.create({
  card: { padding: 14, gap: 6 },
  center: { alignItems: "center" },
  centerText: { textAlign: "center" },
  stats: { flexDirection: "row", gap: 32, marginTop: 6 },
  stat: { alignItems: "center" },
  row: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 48, borderRadius: 12, paddingHorizontal: 6 },
  rank: { width: 44 },
  time: { width: 60, textAlign: "right" },
  flex: { flex: 1, minWidth: 0 },
  gap: { gap: 10 },
  chipRow: { height: 56, flexGrow: 0 },
  chips: { gap: 8, alignItems: "center", paddingRight: 8 },
  chip: { height: 36, flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, justifyContent: "center" },
  missTop: { flexDirection: "row", alignItems: "center", gap: 8 },
});
