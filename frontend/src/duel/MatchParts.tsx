// Match pieces (the old app's MatchParts / MatchResult, in Wit Cards glass): avatars, the entry show, the live score
// strip and the result ("VICTORY" / "IT'S A TIE" / "GOOD FIGHT", tie-break and left-the-match lines, review, Badla).
import { PlayerMenu } from "@/src/moderation/PlayerMenu";
import { shownName, useBlocked } from "@/src/moderation/store";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeIn, ZoomIn } from "react-native-reanimated";

import { NameWithCrown } from "@/src/cup/Crown";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA } from "@/src/kit/feedback";
import { useStill } from "@/src/rapid/Celebrate";
import { RewardPanel } from "@/src/rapid/RewardPanel";
import { useTheme } from "@/src/theme";
import { useRouter } from "expo-router";
import { Avatar as Look, EntryFx } from "@/src/store/Look";
import { T } from "@/src/type/Text";
import { Duel } from "@/src/duel/api";

export const ordinal = (n: number) => `${n}${n % 10 === 1 && n % 100 !== 11 ? "st" : n % 10 === 2 && n % 100 !== 12 ? "nd" : n % 10 === 3 && n % 100 !== 13 ? "rd" : "th"}`;
const initials = (name: string) => name.split(/\s+/).filter(Boolean).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

/** A player's face everywhere: their own avatar and frame (Phase 20), a practice rival's initials. Tapping opens their profile. */
export function Avatar({ p, size = 40, tap = true }: { p: { name: string; avatar?: number | string | null; bot?: boolean; you?: boolean; pid?: string | null; frame?: string | null }; size?: number; tap?: boolean }) {
  const { colors } = useTheme();
  const router = useRouter();
  const tones = [colors.sapphire, colors.emerald, colors.gold, colors.ruby];
  if (typeof p.avatar === "string") {
    const face = <Look avatar={p.avatar} frame={p.frame} size={size} />;
    return tap && p.pid && !p.bot ? <PressScale testID={`avatar-${p.pid}`} accessibilityRole="link" accessibilityLabel={`${p.name}'s profile`} onPress={() => router.push(`/rapid/player/${p.pid}`)}>{face}</PressScale> : face;
  }
  const tone = p.you ? colors.sapphire : tones[(p.avatar ?? p.name.length) % tones.length];
  return (
    <View style={[styles.avatar, { width: size, height: size, borderRadius: size / 2, borderColor: tone, backgroundColor: colors.glassTop }]}>
      <T variant="label" style={{ color: tone, fontSize: size * 0.36 }}>{initials(p.name) || "?"}</T>
    </View>
  );
}

/** The entry show before card 1: every player's card, then VS and FIGHT, timed by the server's start_at. */
export function EntryShow({ d, left }: { d: Duel; left: number }) {
  const { colors } = useTheme();
  const still = useStill();
  const fight = left <= 0.9;
  return (
    <View testID="duel-entry" style={styles.entry}>
      <T variant="eyebrow" style={{ color: colors.sapphire }}>{d.label}</T>
      <View style={styles.entryRow}>
        {d.players.map((p, k) => (
          <Animated.View key={k} entering={still ? undefined : ZoomIn.delay(200 + k * 250)} style={styles.entryCard}>
            <GlassCard style={styles.entryInner}>
              <EntryFx entry={p.bot ? null : p.entry} size={72} testID={`duel-entry-fx-${k}`}><Avatar p={p} size={52} tap={false} /></EntryFx>
              <NameWithCrown name={p.you ? "You" : p.name} crown={p.crown} />
              <T variant="caption" tone="tertiary" numberOfLines={1}>{d.team_mode && d.teams && p.team ? `${d.teams[p.team].name} · ` : ""}{p.bot ? "Practice rival" : `Level ${p.level}`}</T>
            </GlassCard>
          </Animated.View>
        ))}
      </View>
      <T testID="duel-entry-vs" variant="display" style={{ color: fight ? colors.gold : colors.textLarge }}>{fight ? "FIGHT!" : d.players.length > 2 ? `${d.players.length} PLAYERS` : "VS"}</T>
      <T testID="duel-entry-count" variant="callout" tone="secondary">Card 1 in {Math.max(0, Math.ceil(left))} s · {d.total} cards · 20 s each</T>
    </View>
  );
}

/** Live scores under the header: you first, then the others; "left" for a player who left. */
export function ScoreStrip({ d }: { d: Duel }) {
  const { colors } = useTheme();
  const ps = [...d.players].sort((a, b) => Number(b.you) - Number(a.you));
  return (
    <View testID="duel-scores" style={styles.strip}>
      {ps.map((p, k) => (
        <GlassCard key={k} testID={p.you ? "duel-score-you" : `duel-score-${k}`} style={[styles.chip, p.you && { borderColor: colors.sapphire, borderWidth: 1 }]}>
          <Avatar p={p} size={26} tap={false} />
          <View style={styles.flex}>
            <NameWithCrown variant="caption" name={p.you ? "You" : p.name} crown={p.crown} />
            <T variant="label" numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.8} style={{ color: p.forfeit ? colors.textTertiary : colors.textLarge }}>{p.forfeit ? "left" : `${p.score} · ${p.answered}/${d.total}`}</T>
          </View>
        </GlassCard>
      ))}
    </View>
  );
}

export function verdictOf(d: Duel): string {
  if (d.team_mode && d.teams) return d.winner_team ? `${d.teams[d.winner_team].name} win the war!` : "The gangs are level";
  return d.winner === "tie" ? "IT'S A TIE" : d.you_won ? "VICTORY" : "GOOD FIGHT";
}

export function MatchResult({ d, onAgain, onBack, onBadla, badlaBusy, badlaNote }: { d: Duel; onAgain: () => void; onBack: () => void; onBadla?: () => void; badlaBusy?: boolean; badlaNote?: string }) {
  const { pids: blocked } = useBlocked(); // Phase 144: report / block the opponent; a blocked one reads "Blocked player"
  const { colors } = useTheme();
  const [review, setReview] = useState(false);
  const me = d.players.find((p) => p.you);
  const others = [...d.players].filter((p) => !p.you).sort((a, b) => a.rank - b.rank);
  const gone = others.filter((p) => p.forfeit);
  const verdict = verdictOf(d);
  const missed = (d.cards || []).map((c, i) => ({ c, a: me?.answers?.find((x) => x.i === i) })).filter((x) => x.a?.outcome !== "correct");
  useEffect(() => { setReview(false); }, [d.id]);
  return (
    <View testID="duel-result" style={styles.gap}>
      <Animated.View entering={FadeIn.duration(300)} style={styles.head}>
        <T testID="duel-result-title" variant="display" style={[styles.center, { color: verdict === "VICTORY" || (d.team_mode && d.you_won) ? colors.gold : colors.textLarge }]}>{verdict}</T>
        {d.team_mode ? null : d.players.length > 2 && me ? <T testID="duel-result-place" variant="headline">{ordinal(me.rank)} of {d.players.length} · {me.score} correct</T>
          : <T testID="duel-result-score" variant="headline" tone="secondary">You {me?.score ?? 0} · {others[0]?.bot ? "Rival" : others[0]?.name ?? "Rival"} {others[0]?.score ?? 0}</T>}
        {d.team_mode && d.teams ? <T testID="duel-result-war" variant="headline" tone="secondary">{d.teams.a.name} {d.teams.a.score} · {d.teams.b.name} {d.teams.b.score}</T> : null}
        {d.team_mode && d.teams ? <T testID="duel-result-best" variant="caption" tone="tertiary">best {d.teams.a.counted} of {Math.max(d.teams.a.players, d.teams.b.players)} count</T> : null}
        {d.tie_break && !d.team_mode ? <T testID="duel-result-tiebreak" variant="callout" tone="secondary">Equal score. The faster player takes it.</T> : null}
        {gone.map((p, k) => <T key={k} testID={`duel-result-left-${k}`} variant="callout" tone="secondary">{p.name} left the match.</T>)}
        {me?.forfeit ? <T testID="duel-result-you-left" variant="callout" tone="secondary">You left the match.</T> : null}
      </Animated.View>
      <GlassCard testID="duel-result-rows" style={styles.rows}>
        {[...d.players].sort((a, b) => a.rank - b.rank).map((p, k) => (
          <View key={k} testID={p.you ? "duel-row-you" : `duel-row-${k}`} style={styles.row}>
            <T variant="label" tone="tertiary" style={styles.rank}>{ordinal(p.rank)}</T>
            <Avatar p={p} size={32} />
            <View style={styles.flex}>
              <NameWithCrown name={p.you ? "You" : shownName(blocked, p.pid, p.name)} crown={p.crown} />
              <T variant="caption" tone="tertiary" numberOfLines={1}>{p.bot ? "Practice rival" : p.forfeit ? "Left the match" : `Level ${p.level}${p.ms != null ? ` · ${(p.ms / 1000).toFixed(1)} s` : ""}`}</T>
            </View>
            <T variant="headline" style={{ color: p.you ? colors.sapphire : colors.textLarge }}>{p.score}</T>
            {!p.you && !p.bot && p.pid ? <PlayerMenu pid={p.pid} name={p.name} testID={`duel-row-${k}-menu`} size={40} /> : null}
          </View>
        ))}
      </GlassCard>
      {d.reward ? <RewardPanel r={d.reward} fresh /> : <T testID="duel-result-paying" variant="caption" tone="tertiary">Adding up your rewards…</T>}
      {missed.length ? (
        <PressScale testID="duel-review-button" accessibilityRole="button" onPress={() => setReview((v) => !v)}>
          <GlassCard style={styles.reviewBtn}><Icon name="repeat" size={16} color={colors.sapphire} strokeWidth={1.6} /><T variant="label" style={{ color: colors.sapphire }}>Review {missed.length} missed card{missed.length === 1 ? "" : "s"}</T></GlassCard>
        </PressScale>
      ) : null}
      {review ? missed.map(({ c, a }, k) => (
        <GlassCard key={k} testID={`duel-review-${k}`} style={styles.review}>
          <T variant="callout">{c.prompt}</T>
          <T variant="caption" style={{ color: colors.emerald }}>{c.options[c.answer]}</T>
          {a?.choice != null ? <T variant="caption" style={{ color: colors.ruby }}>You chose: {c.options[a.choice]}</T> : <T variant="caption" tone="tertiary">Not answered</T>}
        </GlassCard>
      )) : null}
      {onBadla ? <GlossyCTA testID="duel-badla" label={d.you_won ? "Rematch" : "Badla lo · Rematch"} busy={badlaBusy} onPress={onBadla} /> : null}
      {badlaNote ? <T testID="duel-badla-note" variant="caption" style={{ color: colors.ruby }}>{badlaNote}</T> : null}
      <View style={styles.actions}>
        {d.cup_id ? <View style={styles.half}><PressScale testID="duel-back-cup" accessibilityRole="button" onPress={onBack} style={[styles.ghost, { borderColor: colors.gold }]}><T variant="label" style={{ color: colors.gold }}>Back to the cup</T></PressScale></View> : (
          <>
            <View style={styles.half}><PressScale testID="duel-again" accessibilityRole="button" onPress={onAgain} style={[styles.ghost, { borderColor: colors.hairline }]}><T variant="label">Play again</T></PressScale></View>
            <View style={styles.half}><PressScale testID="duel-back" accessibilityRole="button" onPress={onBack} style={[styles.ghost, { borderColor: colors.hairline }]}><T variant="label" tone="secondary">Back to arena</T></PressScale></View>
          </>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  half: { flex: 1, minWidth: 0 },
  avatar: { borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  entry: { alignItems: "center", gap: 18, paddingTop: 24 },
  entryRow: { flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: 10, alignSelf: "stretch" },
  entryCard: { width: "30%", minWidth: 96, maxWidth: 140 },
  entryInner: { alignItems: "center", gap: 6, paddingVertical: 14, paddingHorizontal: 8 },
  center: { textAlign: "center" },
  strip: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 10 },
  chip: { flexDirection: "row", alignItems: "center", gap: 8, paddingVertical: 6, paddingHorizontal: 10, flexGrow: 1, flexBasis: "45%", minWidth: 120 },
  flex: { flex: 1, minWidth: 0 },
  gap: { gap: 14 },
  head: { alignItems: "center", gap: 6, paddingTop: 8 },
  rows: { padding: 8, gap: 2 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 8, paddingHorizontal: 6 },
  rank: { width: 32 },
  reviewBtn: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingVertical: 14, minHeight: 48 },
  review: { padding: 14, gap: 6 },
  actions: { flexDirection: "row", gap: 10 },
  ghost: { flex: 1, minHeight: 48, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
