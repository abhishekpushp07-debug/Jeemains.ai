// Phase 96b (REQ-9605/9607/9610): the duel's result, only from the server's settlement: Win / Lose / Tie / Forfeit by the
// server's winner_seat + reason, both seats' VERIFIED score, stars and time, the head-to-head (when the rival's player id
// is known: a friend), Rematch and Share, Back to Match.
import { useEffect, useState } from "react";
import { Share, StyleSheet, View } from "react-native";

import type { DuelH2H, DuelView } from "@/src/match/api/duels";
import { duelMessage, duels } from "@/src/match/state/duels";
import type { Who } from "@/src/match/state/api";
import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { Star } from "@/src/match/ui/game/HudV5";
import { RewardLine } from "@/src/match/ui/reward/RewardLine";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const REASON: Record<string, string> = { forfeit: "by forfeit", cleared: "cleared the board", score: "higher score", stars: "more stars", elapsed_ms: "faster time", tie: "dead level" };
const secs = (ms: number | null) => (ms == null ? "–" : `${Math.round(ms / 1000)} s`);

export function DuelResult({ d, who, title, onRematch, onBack, onCup }: { d: DuelView; who: Who; title: string; onRematch: (id: string) => void; onBack: () => void; onCup?: () => void }) {
  const { colors } = useTheme(), w = useWorld();
  const res = d.result!, me = d.you_seat ?? 0, op = 1 - me;
  const mine = d.seats[me], theirs = d.seats[op];
  const outcome = mine?.forfeit ? "Forfeit" : res.winner_seat == null ? "Tie" : res.winner_seat === me ? "Win" : "Lose";
  const [h2h, setH2h] = useState<DuelH2H | null>(null), [busy, setBusy] = useState(false), [note, setNote] = useState("");
  useEffect(() => { void duels.h2h(who, d.duel_id).then(setH2h).catch(() => {}); }, [d.duel_id]); // eslint-disable-line react-hooks/exhaustive-deps -- every pairing path; 409 no_opponent / offline: quietly none
  const rematch = async () => {
    setBusy(true); setNote("");
    try { const v = await duels.rematch(who, d.duel_id); onRematch(v.duel_id); } catch (e) { setNote(duelMessage(e)); } finally { setBusy(false); }
  };
  const share = () => void Share.share({ message: `Match duel on Wit Cards (${title}, L${d.level}): ${outcome === "Win" ? "I won" : outcome === "Lose" ? "I lost" : outcome === "Tie" ? "a tie" : "I forfeited"}, ${res.seats[me]?.score ?? 0} vs ${res.seats[op]?.score ?? 0}. Open Wit Cards → Match to duel me!` }).catch(() => {});
  return (
    <GlassCard testID="match-duel-result" radius={24} style={styles.card}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>DUEL RESULT · VERIFIED BY THE SERVER</T>
      <T testID="match-duel-outcome" variant="title" style={{ color: w.deep, fontFamily: fonts.bold }}>{outcome === "Win" ? "You win!" : outcome === "Lose" ? "You lose" : outcome === "Tie" ? "It's a tie" : "You forfeited"}</T>
      <T testID="match-duel-reason" variant="caption" tone="secondary">{res.reason === "forfeit" && outcome === "Win" ? "Your rival forfeited." : REASON[res.reason] ?? ""}</T>
      {[me, op].map((i) => { const s = res.seats[i], seat = d.seats[i]; return (
        <View key={i} testID={`match-duel-result-seat-${i === me ? "you" : "rival"}`} style={[styles.row, { borderColor: colors.hairline }]}>
          <View style={{ flex: 1, minWidth: 0 }}>
            <T variant="label" numberOfLines={1} style={{ color: colors.text, fontFamily: fonts.bold }}>{i === me ? "You" : seat?.bot ? "Practice rival" : seat?.name ?? "Rival"}</T>
            <T variant="caption" tone="tertiary">{`${s?.cleared ? "cleared · " : ""}${secs(s?.elapsed_ms ?? null)}${s?.from && s.from !== "finish" ? ` · ${s.from === "checkpoint" ? "last checkpoint" : s.from}` : ""}`}</T>
          </View>
          <View style={styles.stars}>{[1, 2, 3].map((n) => <Star key={n} on={(s?.stars ?? 0) >= n} size={14} />)}</View>
          <T testID={`match-duel-result-score-${i === me ? "you" : "rival"}`} variant="headline" style={[styles.score, { color: w.deep }]}>{(s?.score ?? 0).toLocaleString("en-US")}</T>
        </View>); })}
      {h2h ? <T testID="match-duel-h2h" variant="caption" tone="secondary">{`${h2h.vs_practice_rival ? "Your record vs practice rival" : `Head-to-head vs ${h2h.opponent.name}`}: ${h2h.wins} won · ${h2h.losses} lost · ${h2h.ties} tied`}</T> : null}
      <RewardLine reward={res.reward} testID="match-duel-reward" />
      {onCup && !res.reward ? <T testID="match-duel-cup-pay-note" variant="caption" tone="secondary">A cup match pays nothing on its own: the champion and runner-up get the cup prize.</T> : null}{/* phase 97 REQ-9709 (a cup match pays nothing itself: the cup's prize does) */}
      {note ? <T testID="match-duel-result-note" variant="caption" tone="secondary">{note}</T> : null}
      {onCup ? <GlossyCTA testID="match-duel-back-bracket" label="Back to the bracket" icon="arrowRight" onPress={onCup} />
        : <GlossyCTA testID="match-duel-rematch" label={theirs?.bot ? "Rematch the rival" : "Rematch"} icon="arrowRight" busy={busy} onPress={() => void rematch()} />}
      <View style={styles.btns}>
        <GlossyCTA testID="match-duel-share" label="Share" onPress={share} style={{ flex: 1 }} />
        <GlossyCTA testID="match-duel-back" label="Back to Match" onPress={onBack} style={{ flex: 1 }} />
      </View>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 18, gap: 10 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, borderTopWidth: StyleSheet.hairlineWidth, paddingTop: 8 },
  stars: { flexDirection: "row", gap: 1 },
  score: { minWidth: 56, textAlign: "right", fontVariant: ["tabular-nums"] },
  btns: { flexDirection: "row", gap: 10 },
});
