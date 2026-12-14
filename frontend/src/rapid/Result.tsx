// The result screen (pockets o–p, REQ-222–224): the old app's content and words, in Home's glass. The layout leaves
// room above the score for the reward panel of Phase 14 (XP, coins, gems).
import { useState } from "react";
import { StyleSheet, View } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { notation as nt } from "@/src/rapid/notation";
import { RivalCard } from "@/src/rapid/Rival";
import { NOT_CONFIRMED, RewardPanel } from "@/src/rapid/RewardPanel";
import { KEPT_NOTE, resultTitle, RfCard, Sprint } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const verdictTitle = (v: "win" | "tie" | "loss") => (v === "win" ? "VICTORY" : v === "tie" ? "IT'S A TIE" : "DEFEAT");

export function Result({ s, cards, onRepeat, onAgain, onDone, fresh }: { fresh?: boolean; s: Sprint; cards: RfCard[]; onRepeat: (ids: string[]) => void; onAgain: () => void; onDone: () => void }) {
  const { colors } = useTheme();
  const [review, setReview] = useState(false);
  const sum = s.summary!;
  const byId = Object.fromEntries(cards.map((c) => [c.id, c]));
  const missed = (s.results || []).filter((r) => r.outcome !== "correct");
  return (
    <View testID="rf-summary" style={{ gap: 12 }}>
      <T testID="rf-summary-title" variant="display">{s.rival ? verdictTitle(s.rival.verdict) : resultTitle(sum)}</T>
      {s.rival ? <RivalCard testID="rf-rival-score" me={sum.correct} rival={s.rival.score} note={s.rival.forfeit ? "you left the match" : "played out its remaining cards"} /> : null}
      {s.reward ? <RewardPanel r={s.reward} fresh={fresh} /> : null}
      {s.kept ? <T testID="rf-kept-note" variant="callout" style={{ color: colors.sapphire }}>{KEPT_NOTE}</T> : null}
      {s.kept && !s.reward ? <T testID="rf-rewards-unconfirmed" variant="callout" tone="secondary">{NOT_CONFIRMED}</T> : null}
      <T testID="rf-summary-exam" variant="eyebrow" style={{ color: colors.gold }}>{s.exam} · {s.mode === "rival" ? "Practice rival" : s.mode === "weak" ? "Weak Topic Sprint" : s.mode === "revision" ? "Weak chapter revision" : "Solo Sprint"}</T>
      <GlassCard style={styles.score}>
        <T variant="eyebrow" tone="tertiary">SESSION SCORE</T>
        <T testID="rf-summary-score" style={[styles.big, { color: colors.textLarge }]}>{sum.score}<T variant="title" tone="secondary"> / {sum.total}</T></T>
        <T testID="rf-summary-accuracy" variant="callout" tone="secondary">Answered accuracy {sum.accuracy != null ? `${sum.accuracy}%` : "—"} ({sum.correct}/{sum.answered} answered)</T>
      </GlassCard>
      <View style={styles.row}>
        <Stat testID="rf-sum-correct" label="Correct" value={sum.correct} color={colors.emerald} icon="right" />
        <Stat testID="rf-sum-incorrect" label="Incorrect" value={sum.incorrect} color={colors.ruby} icon="wrong" />
      </View>
      <View style={styles.row}>
        <Stat testID="rf-sum-skipped" label="Skipped" value={sum.skipped} color={colors.textSecondary} icon="skip" />
        <Stat testID="rf-sum-timeout" label="Timed out" value={sum.timed_out} color={colors.gold} icon="bolt" />
      </View>
      {sum.revise_topics?.length ? (
        <GlassCard testID="rf-revise-topics" style={styles.box}>
          <T variant="headline">Worth revising (from this session)</T>
          {sum.revise_topics.map((t) => <T key={t} variant="callout">• {nt(t)}</T>)}
          <T variant="caption" tone="tertiary">Based on just these cards — not a diagnosis of your ability.</T>
        </GlassCard>
      ) : null}
      {missed.length ? <Ghost testID="rf-review-missed" icon="eye" label={review ? "Hide review" : `Review ${missed.length} missed card${missed.length > 1 ? "s" : ""}`} onPress={() => setReview(!review)} /> : null}
      {review ? missed.map((m) => {
        const c = byId[m.card_id];
        if (!c) return null;
        return (
          <GlassCard key={m.card_id} testID={`rf-review-${m.card_id}`} style={styles.box}>
            <T variant="eyebrow" tone="tertiary">{c.chapter.toUpperCase()}</T>
            <T variant="label" tone="secondary">{nt(c.prompt)}</T>
            {c.formula ? <T variant="headline" style={{ color: colors.sapphire }}>{nt(c.formula)}</T> : null}
            <View style={styles.line}>
              <Icon name={m.outcome === "incorrect" ? "wrong" : "skip"} size={15} color={m.outcome === "incorrect" ? colors.ruby : colors.gold} strokeWidth={1.7} />
              <T testID={`rf-review-chosen-${c.id}`} variant="callout" style={{ flex: 1, color: m.outcome === "incorrect" ? colors.ruby : colors.gold }}>
                {m.outcome === "timed_out" ? "Timed out" : m.outcome === "skipped" ? "Skipped" : `You chose: ${nt(c.options[m.choice ?? 0])}`}
              </T>
            </View>
            <View style={styles.line}>
              <Icon name="right" size={15} color={colors.emerald} strokeWidth={1.7} />
              <T testID={`rf-review-correct-${c.id}`} variant="label" style={{ flex: 1, color: colors.emerald }}>Correct: {nt(c.options[c.answer])}</T>
            </View>
            {c.explain ? <T variant="caption" tone="secondary">{nt(c.explain)}</T> : null}
          </GlassCard>
        );
      }) : null}
      {missed.length ? (
        <PressScale testID="rf-repeat-missed" accessibilityRole="button" onPress={() => onRepeat(missed.map((m) => m.card_id))} style={[styles.solid, { backgroundColor: colors.ctaFill }]}>
          <Icon name="repeat" size={16} color={colors.ctaLabel} strokeWidth={1.7} />
          <T variant="headline" style={{ color: colors.ctaLabel, flexShrink: 1, textAlign: "center" }}>Repeat missed as a fresh session</T>
        </PressScale>
      ) : null}
      <Ghost testID="rf-start-another" icon="bolt" label="Start another session" onPress={onAgain} />
      <Ghost testID="rf-done" label="Done" onPress={onDone} plain />
    </View>
  );
}

function Stat({ testID, label, value, color, icon }: { testID: string; label: string; value: number; color: string; icon: IconName }) {
  return (
    <GlassCard testID={testID} style={styles.stat}>
      <Icon name={icon} size={18} color={color} strokeWidth={1.6} />
      <View>
        <T variant="title" style={{ color }}>{value}</T>
        <T variant="caption" tone="secondary">{label}</T>
      </View>
    </GlassCard>
  );
}

function Ghost({ testID, label, onPress, icon, plain }: { testID: string; label: string; onPress: () => void; icon?: IconName; plain?: boolean }) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" onPress={onPress} style={[styles.ghost, !plain && { borderColor: colors.hairline, borderWidth: 1, backgroundColor: colors.glassTop }]}>
      {icon ? <Icon name={icon} size={16} color={colors.text} strokeWidth={1.6} /> : null}
      <T variant="label">{label}</T>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  score: { alignItems: "center", gap: 4, paddingVertical: 20, paddingHorizontal: 16 },
  big: { fontFamily: "Geist-600", fontSize: 44, lineHeight: 52 },
  row: { flexDirection: "row", gap: 10 },
  stat: { flex: 1, flexDirection: "row", alignItems: "center", gap: 12, padding: 14 },
  box: { padding: 16, gap: 6 },
  line: { flexDirection: "row", alignItems: "flex-start", gap: 8 },
  solid: { minHeight: 52, borderRadius: 26, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingHorizontal: 18, paddingVertical: 12 },
  ghost: { minHeight: 50, borderRadius: 25, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingHorizontal: 16 },
});
