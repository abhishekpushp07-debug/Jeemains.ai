// Phase 96b (REQ-9604/9609): the compact live strip of one seat: name (or the "practice rival" tag), score, tiles left,
// lives as hearts and a progress bar (tiles cleared since the first view). Memoised on the seat's own numbers, so a push
// that changes nothing for this seat never re-renders it; it never touches the board. Fits a 320 pt phone in one row.
import { memo, useRef } from "react";
import { StyleSheet, View } from "react-native";

import type { DuelSeat } from "@/src/match/api/duels";
import { useWorld } from "@/src/match/ui/World";
import { RUBY } from "@/src/match/ui/palette";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Props = { seat: Pick<DuelSeat, "name" | "bot" | "finished" | "forfeit" | "progress">; testID: string; lives0: number };

function Strip({ seat, testID, lives0 }: Props) {
  const { colors } = useTheme(), w = useWorld();
  const p = seat.progress, first = useRef<number | null>(null);
  if (p?.tiles_left != null && (first.current == null || p.tiles_left > first.current)) first.current = p.tiles_left;
  const pct = p?.tiles_left != null && first.current ? Math.max(0, Math.min(1, 1 - p.tiles_left / first.current)) : 0;
  const lives = p?.lives ?? lives0;
  const state = seat.forfeit ? "left" : seat.finished ? "done" : null;
  return (
    <View testID={testID} accessible accessibilityLabel={`${seat.bot ? "Practice rival" : seat.name}: score ${p?.score ?? 0}, ${p?.tiles_left ?? "?"} tiles left, ${lives} lives${state ? `, ${state}` : ""}`}
      style={[styles.box, { backgroundColor: "rgba(255,255,255,0.78)", borderColor: colors.hairline }]}>
      <View style={styles.row}>
        <View style={[styles.av, { backgroundColor: w.deep }]}><T variant="caption" style={styles.avT}>{(seat.bot ? "R" : seat.name.trim()[0] ?? "?").toUpperCase()}</T></View>
        <View style={styles.name}>
          <T testID={`${testID}-name`} variant="label" numberOfLines={1} style={{ color: colors.text, fontFamily: fonts.bold }}>{seat.bot ? "Practice rival" : seat.name}</T>
          <View style={styles.sub}>
            {seat.bot ? <T testID={`${testID}-rival-tag`} variant="caption" numberOfLines={1} style={{ color: w.accentText }}>practice rival · bot</T> : state === "left" ? <T testID={`${testID}-state`} variant="caption" tone="tertiary">forfeited</T> : null}
            {state === "done" ? <View testID={`${testID}-finished`} style={[styles.done, { backgroundColor: w.deep }]}><T variant="caption" style={styles.doneT}>Rival finished</T></View> : null}{/* phase 97: you keep playing */}
          </View>
        </View>
        <T testID={`${testID}-score`} variant="headline" style={[styles.num, { color: w.deep }]}>{(p?.score ?? 0).toLocaleString("en-US")}</T>
        <View style={styles.stat}><T variant="caption" tone="tertiary">tiles</T><T testID={`${testID}-tiles`} variant="label" style={{ color: colors.text }}>{p?.tiles_left ?? "–"}</T></View>
        <T testID={`${testID}-lives`} variant="caption" style={{ color: RUBY }}>{"♥".repeat(Math.max(0, lives))}<T variant="caption" style={{ color: colors.hairline }}>{"♥".repeat(Math.max(0, lives0 - lives))}</T></T>
      </View>
      <View style={[styles.track, { backgroundColor: colors.hairline }]}><View testID={`${testID}-bar`} style={[styles.fill, { width: `${Math.round(pct * 100)}%`, backgroundColor: w.deep }]} /></View>
    </View>
  );
}

const same = (a: Props, b: Props) => a.testID === b.testID && a.lives0 === b.lives0 && a.seat.name === b.seat.name && a.seat.bot === b.seat.bot && a.seat.finished === b.seat.finished && a.seat.forfeit === b.seat.forfeit
  && JSON.stringify(a.seat.progress) === JSON.stringify(b.seat.progress);
export const OpponentStrip = memo(Strip, same);

const styles = StyleSheet.create({
  box: { borderRadius: 16, borderWidth: 1, paddingHorizontal: 10, paddingVertical: 6, gap: 5 },
  row: { flexDirection: "row", alignItems: "center", gap: 8 },
  av: { width: 26, height: 26, borderRadius: 13, alignItems: "center", justifyContent: "center" },
  avT: { color: "#FFFFFF", fontFamily: fonts.bold },
  done: { borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 },
  doneT: { color: "#FFFFFF", fontFamily: fonts.bold, fontSize: 11 },
  name: { flex: 1, minWidth: 0 },
  sub: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", columnGap: 6, rowGap: 2 },
  num: { minWidth: 40, textAlign: "right", fontVariant: ["tabular-nums"] },
  stat: { alignItems: "center", minWidth: 28 },
  track: { height: 4, borderRadius: 2, overflow: "hidden" },
  fill: { height: 4, borderRadius: 2 },
});
