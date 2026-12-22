// Phase 97 (REQ-9710/9713, JRN-9708/9709): the live strips of a room / gang war, above the board without crowding it.
// Room: up to 4 other players. Collapsed (default on narrow phones or with 3+ others): one scrollable row of mini chips
// (initial, score, a "done" tick). Expanded: the full duel strips. Gang war: one bar per side with its live mean score
// and members. Every chip / strip is memoised on its own seat's numbers; none of this touches the board.
import { memo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";

import type { RoomSeat, RoomView, Side } from "@/src/match/api/group";
import { OpponentStrip } from "@/src/match/ui/duel/OpponentStrip";
import { useWorld } from "@/src/match/ui/World";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const seatName = (s: Pick<RoomSeat, "bot" | "name">) => (s.bot ? s.name.replace(/^practice rival/i, "Practice rival") : s.name);

export function StripRow({ v, lives0 }: { v: RoomView; lives0: number }) {
  const { width } = useWindowDimensions(), { colors } = useTheme(), w = useWorld();
  const others = v.seats.filter((s) => !s.you);
  const [open, setOpen] = useState(width >= 400 && others.length <= 2);
  if (v.kind === "gangwar") return <Sides v={v} />;
  return (
    <View testID="match-room-strips" style={{ gap: 6 }}>
      <Pressable testID="match-room-strips-toggle" accessibilityRole="button" accessibilityLabel={open ? "Show compact strips" : "Show full strips"} hitSlop={6} onPress={() => setOpen(!open)} style={styles.toggle}>
        <T variant="caption" style={{ color: w.accentText, fontFamily: fonts.bold }}>{`${others.length} rivals · ${open ? "compact" : "expand"}`}</T>
      </Pressable>
      {open ? others.map((s) => <OpponentStrip key={s.seat} seat={{ ...s, name: seatName(s) }} testID={`match-room-strip-${s.seat}`} lives0={lives0} />)
        : <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips}>{others.map((s) => <Chip key={s.seat} s={s} border={colors.hairline} />)}</ScrollView>}
    </View>
  );
}

const Chip = memo(function Chip({ s, border }: { s: RoomSeat; border: string }) {
  const w = useWorld(), { colors } = useTheme();
  const done = s.finished && !s.forfeit;
  return (
    <View testID={`match-room-chip-${s.seat}`} accessible accessibilityLabel={`${seatName(s)}: score ${s.progress?.score ?? 0}${done ? ", finished" : s.forfeit ? ", left" : ""}`}
      style={[styles.chip, { borderColor: border, opacity: s.forfeit ? 0.5 : 1 }]}>
      <View style={[styles.av, { backgroundColor: w.deep }]}><T variant="caption" style={styles.avT}>{(s.bot ? "R" : s.name.trim()[0] ?? "?").toUpperCase()}</T></View>
      <T variant="caption" numberOfLines={1} style={{ maxWidth: 64, color: colors.text }}>{seatName(s)}</T>
      <T testID={`match-room-chip-${s.seat}-score`} variant="label" style={{ color: w.deep, fontFamily: fonts.bold, fontVariant: ["tabular-nums"] }}>{(s.progress?.score ?? 0).toLocaleString("en-US")}</T>
      {done ? <T testID={`match-room-chip-${s.seat}-done`} variant="caption" style={{ color: w.accentText, fontFamily: fonts.bold }}>✓</T> : null}
    </View>
  );
}, (a, b) => a.border === b.border && a.s.name === b.s.name && a.s.finished === b.s.finished && a.s.forfeit === b.s.forfeit && a.s.progress?.score === b.s.progress?.score);

function Sides({ v }: { v: RoomView }) {
  return (
    <View testID="match-war-sides" style={styles.sides}>
      {(["A", "B"] as Side[]).map((sd) => <SideBar key={sd} side={sd} name={v.gangs?.[sd]?.name ?? `Side ${sd}`} seats={v.seats.filter((s) => s.side === sd)} mine={v.you_seat != null && v.seats[v.you_seat]?.side === sd} />)}
    </View>
  );
}
const key = (s: RoomSeat[]) => s.map((x) => `${x.name}:${x.progress?.score ?? 0}:${x.finished ? 1 : 0}`).join("|");
const SideBar = memo(function SideBar({ side, name, seats, mine }: { side: Side; name: string; seats: RoomSeat[]; mine: boolean }) {
  const w = useWorld(), { colors } = useTheme();
  const mean = seats.length ? Math.round(seats.reduce((t, s) => t + (s.progress?.score ?? 0), 0) / seats.length) : 0; // display only: the server decides with verified scores
  return (
    <View testID={`match-war-side-${side}`} style={[styles.side, { borderColor: mine ? w.deep : colors.hairline }]}>
      <T variant="caption" numberOfLines={1} style={{ color: colors.textTertiary, fontFamily: fonts.bold }}>{`${mine ? "YOUR GANG · " : ""}${name}`}</T>
      <T testID={`match-war-side-${side}-mean`} variant="headline" style={{ color: w.deep, fontFamily: fonts.bold }}>{`${mean.toLocaleString("en-US")} avg`}</T>
      <T variant="caption" numberOfLines={2} tone="secondary">{seats.map((s) => `${s.you ? "You" : s.name} ${s.progress?.score ?? 0}${s.finished ? "✓" : ""}`).join(" · ") || "No one yet"}</T>
    </View>
  );
}, (a, b) => a.name === b.name && a.mine === b.mine && key(a.seats) === key(b.seats));

const styles = StyleSheet.create({
  toggle: { alignSelf: "flex-end", minHeight: 28, justifyContent: "center", paddingHorizontal: 4 },
  chips: { gap: 6, paddingRight: 6 },
  chip: { flexDirection: "row", alignItems: "center", gap: 5, borderWidth: 1, borderRadius: 999, paddingLeft: 3, paddingRight: 10, height: 32, backgroundColor: "rgba(255,255,255,0.78)" },
  av: { width: 24, height: 24, borderRadius: 12, alignItems: "center", justifyContent: "center" },
  avT: { color: "#FFFFFF", fontFamily: fonts.bold, fontSize: 11 },
  sides: { flexDirection: "row", gap: 8 },
  side: { flex: 1, borderWidth: 1.5, borderRadius: 16, padding: 8, gap: 2, backgroundColor: "rgba(255,255,255,0.78)" },
});
