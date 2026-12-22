// Phase 97 (REQ-9712/9714): a room / gang war result, only from the server's settlement. Room: places 1..n (equal keys
// share a place: "=2nd"), each seat's verified score, stars and time. Gang war: the winning side and why (mean score,
// members cleared, or a tie), both sides' means, the Match gang record. Then your reward (or its zero reason).
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { GangRecord, RoomView, Side } from "@/src/match/api/group";
import type { Who } from "@/src/match/state/api";
import { wars } from "@/src/match/state/group";
import { Star } from "@/src/match/ui/game/HudV5";
import { RewardLine } from "@/src/match/ui/reward/RewardLine";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { seatName } from "./StripRow";

const ord = (n: number) => `${n}${n % 10 === 1 && n % 100 !== 11 ? "st" : n % 10 === 2 && n % 100 !== 12 ? "nd" : n % 10 === 3 && n % 100 !== 13 ? "rd" : "th"}`;
const secs = (ms: number | null) => (ms == null ? "–" : `${Math.round(ms / 1000)} s`);
const WHY: Record<string, string> = { "mean score": "higher mean score", "members cleared": "more members cleared the board", tie: "dead level" };

export function RoomResult({ v, who, onBack }: { v: RoomView; who: Who; onBack: () => void }) {
  const { colors } = useTheme(), w = useWorld();
  const res = v.result!, war = v.kind === "gangwar", me = v.you_seat;
  const places = res.places ?? [];
  const order = v.seats.map((s, i) => i).sort((a, b) => (places[a] ?? 99) - (places[b] ?? 99) || a - b);
  const shared = (i: number) => places.filter((p) => p === places[i]).length > 1;
  const mySide = me != null ? v.seats[me]?.side ?? null : null;
  const [rec, setRec] = useState<GangRecord | null>(null);
  useEffect(() => { const g = mySide && v.gangs?.[mySide]?.id; if (war && g) void wars.record(who, g).then(setRec).catch(() => {}); }, [war, mySide]); // eslint-disable-line react-hooks/exhaustive-deps
  const head = war ? (res.winner_side == null ? "It's a tie" : res.winner_side === mySide ? "Your gang wins!" : `${v.gangs?.[res.winner_side]?.name ?? res.winner_side} wins`)
    : me != null && places[me] ? (places[me] === 1 ? (shared(me) ? "Shared 1st place!" : "You came 1st!") : `You came ${shared(me) ? "=" : ""}${ord(places[me])}`) : "Room result";
  return (
    <GlassCard testID="match-room-result" radius={24} style={styles.card}>
      <T variant="eyebrow" style={{ color: w.accentText, letterSpacing: 1.4 }}>{war ? "GANG WAR RESULT · VERIFIED" : "ROOM RESULT · VERIFIED BY THE SERVER"}</T>
      <T testID="match-room-outcome" variant="title" style={{ color: w.deep, fontFamily: fonts.bold }}>{head}</T>
      {war && res.reason ? <T testID="match-war-reason" variant="caption" tone="secondary">{WHY[res.reason] ?? res.reason}</T> : null}
      {war && res.sides ? <View style={styles.sides}>{(["A", "B"] as Side[]).map((sd) => (
        <View key={sd} testID={`match-war-result-side-${sd}`} style={[styles.side, { borderColor: res.winner_side === sd ? w.deep : colors.hairline }]}>
          <T variant="label" numberOfLines={1} style={{ fontFamily: fonts.bold }}>{v.gangs?.[sd]?.name ?? sd}</T>
          <T variant="headline" style={{ color: w.deep, fontFamily: fonts.bold }}>{`${Math.round(res.sides![sd].mean).toLocaleString("en-US")} avg`}</T>
          <T variant="caption" tone="secondary">{`${res.sides![sd].cleared} of ${res.sides![sd].seated} cleared`}</T>
        </View>))}</View> : null}
      {order.map((i) => { const s = res.seats[i], seat = v.seats[i]; return (
        <View key={i} testID={`match-room-result-seat-${i}`} style={[styles.row, { borderColor: colors.hairline }]}>
          {!war ? <T testID={`match-room-place-${i}`} variant="headline" style={[styles.place, { color: w.deep }]}>{places[i] ? `${shared(i) ? "=" : ""}${places[i]}` : "–"}</T> : <T variant="caption" style={[styles.place, { color: w.accentText }]}>{seat?.side ?? ""}</T>}
          <View style={{ flex: 1, minWidth: 0 }}>
            <T variant="label" numberOfLines={1} style={{ color: colors.text, fontFamily: fonts.bold }}>{seat?.you ? "You" : seat ? seatName(seat) : "Player"}</T>
            <T variant="caption" tone="tertiary">{`${s?.cleared ? "cleared · " : ""}${secs(s?.elapsed_ms ?? null)}${s?.from && s.from !== "finish" ? ` · ${s.from === "checkpoint" ? "last checkpoint" : s.from === "forfeit" ? "left" : s.from}` : ""}`}</T>
          </View>
          <View style={styles.stars}>{[1, 2, 3].map((n) => <Star key={n} on={(s?.stars ?? 0) >= n} size={13} />)}</View>
          <T testID={`match-room-result-score-${i}`} variant="headline" style={[styles.score, { color: w.deep }]}>{(s?.score ?? 0).toLocaleString("en-US")}</T>
        </View>); })}
      {rec ? <T testID="match-war-record" variant="caption" tone="secondary">{`Your gang's Match Gang War record: ${rec.w} won · ${rec.l} lost · ${rec.t} tied`}</T> : null}
      <RewardLine reward={res.reward} testID="match-room-reward" />
      <GlossyCTA testID="match-room-back" label="Back to Match" onPress={onBack} />
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 18, gap: 10 },
  sides: { flexDirection: "row", gap: 8 },
  side: { flex: 1, borderWidth: 1.5, borderRadius: 16, padding: 10, gap: 2 },
  row: { flexDirection: "row", alignItems: "center", gap: 8, borderTopWidth: StyleSheet.hairlineWidth, paddingTop: 8 },
  place: { width: 30, textAlign: "center", fontFamily: fonts.bold },
  stars: { flexDirection: "row", gap: 1 },
  score: { minWidth: 52, textAlign: "right", fontVariant: ["tabular-nums"] },
});
