// "Random sawaal": the "Zyada ×2" chip (the same on the chapter list and here), and a subject's ticked chapters under
// its count, each with its chip and, where the website takes it, a count of its own (− / +). The list is shut until
// it is tapped, so the screen stays short.
import React from "react";
import { StyleSheet, View } from "react-native";
import { Glyph } from "@/src/components/Glyph";
import { Icon, Press, T } from "@/src/components/ui";
import { colors, space } from "@/src/theme";
import { Subject } from "./api";
import { Row } from "./plan";

/** "Zyada ×2" on a chapter: outlined while off, filled with a tick while on. */
export function MoreChip({ testID, on, onPress }: { testID: string; on: boolean; onPress: () => void }) {
  return <Press testID={testID} onPress={onPress} hitSlop={6} scaleTo={0.96} accessibilityRole="switch" accessibilityState={{ checked: on }}
    accessibilityLabel={`Zyada, dugna chance${on ? ", laga hua" : ""}`} style={[styles.chip, on && styles.chipOn]}>
    {on ? <Glyph name="check" size={12} color={colors.onSurfaceInverse} stroke={2.8} /> : null}
    <T w="heavy" size={11.5} color={on ? colors.onSurfaceInverse : colors.custom_softText}>Zyada ×2</T>
  </Press>;
}

/** A chapter's own count: −, the number, +. A button rests where nothing can be taken or added. 0 = no count (random). */
function OwnCount({ id, value, top, onSet }: { id: string; value: number; top: number; onSet: (n: number) => void }) {
  const button = (by: number) => <Press testID={`${id}-${by < 0 ? "less" : "plus"}`} disabled={by < 0 ? value <= 0 : value >= top} onPress={() => onSet(value + by)} hitSlop={4}
    accessibilityLabel={`Is chapter se 1 sawaal ${by < 0 ? "kam" : "zyada"}`} style={styles.step}>
    <Icon name={by < 0 ? "minus" : "plus"} size={18} color={colors.onSurface} />
  </Press>;
  return <View style={styles.own}>
    {button(-1)}
    <T testID={`${id}-count`} w="heavy" size={16} color={value ? colors.onSurface : colors.custom_dim} style={styles.number}>{value}</T>
    {button(1)}
  </View>;
}

/** A subject's ticked chapters: a bar that opens them, then one row a chapter. `exact` = a chapter can be given a
 *  count of its own (`top` = the most it can be now); without it a row is the chapter and its chip only. */
export function ChapterList({ subject, rows, open, onOpen, onMore, exact, top, onFixed }: {
  subject: Subject; rows: Row[]; open: boolean; onOpen: () => void; onMore: (id: string) => void; exact?: boolean; top?: (row: Row) => number; onFixed?: (id: string, n: number) => void;
}) {
  const id = `choice-shuffle-${subject.toLowerCase()}-chapters`;
  const marked = rows.filter(r => r.more).length, fixed = rows.filter(r => r.fixed).length;
  const state = (r: Row) => (r.fixed ? <T testID={`choice-shuffle-chapter-${r.id}-state`} w="heavy" size={11.5} color={colors.custom_softText}>Pakki ginti</T>
    : r.canMore ? <MoreChip testID={`choice-shuffle-chapter-${r.id}-more`} on={r.more} onPress={() => onMore(r.id)} />
      : <T testID={`choice-shuffle-chapter-${r.id}-state`} size={11.5} color={colors.muted}>Random</T>);
  return <View testID={id} style={styles.list}>
    <Press testID={`${id}-toggle`} onPress={onOpen} scaleTo={0.99} haptic={false} accessibilityState={{ expanded: open }}
      accessibilityLabel={`${rows.length} chapter${rows.length === 1 ? "" : "s"}${open ? " band karo" : " kholo"}`} style={styles.head}>
      <T testID={`${id}-count`} w="bold" size={12.5} color={colors.custom_softText} style={styles.grow}>Chapters · {rows.length}{fixed ? ` · ${fixed} pakke` : ""}{marked ? ` · ${marked} Zyada ×2` : ""}</T>
      <View style={open ? styles.up : undefined}><Glyph name="chevron-down" size={18} color={colors.muted} stroke={2} /></View>
    </Press>
    {open ? rows.map(r => (exact && top && onFixed ? <View key={r.id} testID={`choice-shuffle-chapter-${r.id}`} style={styles.tall}>
      <View style={styles.line}>
        <T w="bold" size={13.5} numberOfLines={2} style={styles.grow}>{r.title}</T>
        <T size={11.5} color={colors.muted}>{r.count} sawaal</T>
      </View>
      <View style={styles.line}>
        {state(r)}
        <View style={styles.grow} />
        <OwnCount id={`choice-shuffle-chapter-${r.id}`} value={r.fixed} top={top(r)} onSet={n => onFixed(r.id, n)} />
      </View>
    </View> : <View key={r.id} testID={`choice-shuffle-chapter-${r.id}`} style={styles.row}>
      <View style={styles.grow}>
        <T w="bold" size={13.5} numberOfLines={2}>{r.title}</T>
        <T size={11.5} color={colors.muted}>{r.count} sawaal</T>
      </View>
      {state(r)}
    </View>)) : null}
    {open && marked > 1 && rows.every(r => r.more || !r.canMore) ? <T testID={`${id}-equal`} size={11.5} color={colors.muted} style={styles.equal}>Sab random chapters par Zyada hai: sabka chance barabar rahega.</T> : null}
    {open && fixed === rows.length ? <T testID={`${id}-all-fixed`} size={11.5} color={colors.muted} style={styles.equal}>Sab chapters ki ginti pakki hai: subject ki ginti inhi ka jod hai.</T> : null}
  </View>;
}

const styles = StyleSheet.create({
  chip: { flexDirection: "row", alignItems: "center", gap: 4, height: 32, paddingHorizontal: 11, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card },
  chipOn: { borderColor: colors.onSurface, backgroundColor: colors.onSurface },
  list: { borderRadius: 14, backgroundColor: colors.custom_cardRaised, paddingHorizontal: space.md },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44 },
  up: { transform: [{ rotate: "180deg" }] },
  grow: { flex: 1, minWidth: 0 },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 52, paddingVertical: 8, borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  equal: { paddingBottom: 10 },
  tall: { gap: 6, paddingVertical: 10, borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  line: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 20 },
  own: { flexDirection: "row", alignItems: "center", gap: 4 },
  step: { width: 36, height: 36, borderRadius: 18, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card, alignItems: "center", justifyContent: "center" },
  number: { minWidth: 34, textAlign: "center" },
});
