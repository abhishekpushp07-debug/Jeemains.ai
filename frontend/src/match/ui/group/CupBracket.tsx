// Phase 97 (REQ-9715/9716): the cup bracket (QF -> SF -> Final, one column per round, scrolls sideways on a phone)
// with each match's live status, and the end card: Champion / Runner-up with the prize the server paid.
import { ScrollView, StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import type { CupMatch, CupView } from "@/src/match/api/group";
import { RewardLine } from "@/src/match/ui/reward/RewardLine";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const who = (c: CupView, i: number) => { const p = c.players[i]; return !p ? "?" : p.you ? "You" : p.bot ? "Practice rival" : p.name; };

export function Bracket({ c, me }: { c: CupView; me: number | null }) {
  const w = useWorld();
  return (
    <GlassCard testID="match-cup-bracket" radius={22} style={styles.card}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>BRACKET</T>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.cols}>
        {c.rounds.map((r, ri) => (
          <View key={ri} testID={`match-cup-round-${ri}`} style={styles.col}>
            <T variant="label" style={{ fontFamily: fonts.bold }}>{r.name}</T>
            {r.matches.map((m, mi) => <Match key={mi} c={c} m={m} testID={`match-cup-match-${ri}-${mi}`} mine={me != null && (m.a === me || m.b === me)} last={ri === c.rounds.length - 1} />)}
          </View>))}
      </ScrollView>
    </GlassCard>
  );
}

function Match({ c, m, testID, mine, last }: { c: CupView; m: CupMatch; testID: string; mine: boolean; last: boolean }) {
  const w = useWorld(), { colors } = useTheme();
  const st = m.winner != null ? "done" : m.duel_id ? (last && c.next_round_ts == null ? "live" : "done") : "waiting";
  return (
    <View testID={testID} style={[styles.match, { borderColor: mine ? w.deep : colors.hairline }]}>
      {[m.a, m.b].map((i) => (
        <T key={i} variant="caption" numberOfLines={1} style={{ color: m.winner === i ? w.deep : colors.text, fontFamily: m.winner === i ? fonts.bold : undefined, textDecorationLine: c.players[i]?.forfeit ? "line-through" : "none" }}>
          {`${m.winner === i ? "▸ " : ""}${who(c, i)}`}</T>))}
      <T testID={`${testID}-state`} variant="caption" style={{ color: st === "live" ? w.accentText : colors.textTertiary, fontFamily: fonts.bold }}>{st === "live" ? "LIVE" : st === "done" ? "Done" : m.duel_id === null && m.winner != null ? "Done" : "Waiting"}</T>
    </View>
  );
}

export function CupEnd({ c, me }: { c: CupView; me: number | null }) {
  const w = useWorld();
  const final = c.rounds.at(-1)?.matches[0];
  const runner = final && c.champion != null ? (final.a === c.champion ? final.b : final.a) : null;
  const place = me == null ? null : me === c.champion ? "champion" : me === runner ? "runner-up" : "out";
  return (
    <GlassCard testID={`match-cup-end-${place ?? "watch"}`} radius={24} style={[styles.card, { alignItems: "center" }]}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>CUP RESULT</T>
      <T testID="match-cup-end-title" variant="title" style={{ color: w.deep, fontFamily: fonts.bold, textAlign: "center" }}>{place === "champion" ? "Champion!" : place === "runner-up" ? "Runner-up" : `${c.champion != null ? who(c, c.champion) : "?"} won the cup`}</T>
      {c.champion != null ? <T variant="caption" tone="secondary">{`Champion: ${who(c, c.champion)}${runner != null ? ` · Runner-up: ${who(c, runner)}` : ""}`}</T> : null}
      {c.reward ? <RewardLine reward={c.reward} testID="match-cup-reward" />
        : <T testID="match-cup-no-prize" variant="caption" tone="secondary">{place === "champion" || place === "runner-up" ? "No prize: cup prizes need more real players." : "No prize this time: the champion and runner-up are paid."}</T>}
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 8 },
  cols: { gap: 12, paddingRight: 8 },
  col: { width: 138, gap: 8 },
  match: { borderWidth: 1.5, borderRadius: 14, padding: 8, gap: 2, backgroundColor: "rgba(255,255,255,0.7)" },
});
