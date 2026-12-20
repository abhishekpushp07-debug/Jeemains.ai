// Phase 56 (REQ-1225, REQ-1226, REQ-1223): engineering v2 segment cards and the Facilities grid. Words come from the
// server's template file or are a verified fact's own value; a college's own claim says "As stated by the college".
import { router } from "expo-router";
import React from "react";
import { Linking, Pressable, StyleSheet, View } from "react-native";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { story as S } from "@/src/theme";
import { T } from "@/src/type/Text";
import { cutLink } from "../api";
import type { GridTile, Row, Segment } from "./fields";

export function Segments({ segs, active }: { segs: Segment[]; active: boolean }) {
  return <View style={styles.list}>{segs.map((g) => <SegmentCard key={g.key + g.title + g.chips[0]} g={g} active={active} />)}</View>;
}

function SegmentCard({ g, active }: { g: Segment; active: boolean }) {
  return <View testID={active ? `college-seg-${g.key}` : undefined} style={[styles.card, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
    <View style={styles.head}>
      <View style={[styles.icon, { borderColor: S.chipRim }]}><Icon name={g.icon as IconName} size={16} color={S.palette.text} /></View>
      <T variant="label" numberOfLines={1} style={[styles.flex, { color: S.palette.text }]}>{g.title}</T>
    </View>
    <View style={styles.chips}>{g.chips.map((c, i) => <View key={`${c}${i}`} style={[styles.chip, { borderColor: S.chipRim }]}>
      <T variant="caption" numberOfLines={1} style={{ color: S.palette.text }}>{c}</T>
    </View>)}</View>
    <View testID={active ? `college-seg-${g.key}-source` : undefined} style={styles.src}>
      {g.claim ? <T testID={active ? `college-seg-${g.key}-claim` : undefined} variant="caption" style={{ color: S.palette.textSecondary }}>{`${g.claim_label} ·`}</T> : null}
      {g.sources.map((s) => <Pressable key={s.url} onPress={() => Linking.openURL(s.url)} hitSlop={{ top: 12, bottom: 12, left: 4, right: 4 }} accessibilityRole="link"
        accessibilityLabel={`Source ${s.label}`} style={styles.srcLink}>
        <Icon name="globe" size={11} color={S.link} /><T variant="caption" numberOfLines={1} style={{ color: S.link }}>{s.label}</T>
      </Pressable>)}
    </View>
  </View>;
}

export function Grid({ tiles, active }: { tiles: GridTile[]; active: boolean }) {
  return <View testID={active ? "college-facilities-grid" : undefined} style={styles.grid}>{tiles.map((t) => <View key={t.key} testID={active ? `college-grid-${t.key}-${t.on ? "on" : "off"}` : undefined}
    style={[styles.tile, { borderColor: t.on ? S.palette.text : S.chipRim, backgroundColor: t.on ? S.chip : "transparent", opacity: t.on ? 1 : 0.55 }]}>
    <Icon name={t.icon as IconName} size={16} color={t.on ? S.palette.text : S.palette.textTertiary} />
    <T variant="caption" numberOfLines={1} style={[styles.flex, { color: t.on ? S.palette.text : S.palette.textTertiary }]}>{t.label}</T>
    {t.on ? <Icon name="check" size={13} color={S.palette.text} /> : null}
  </View>)}</View>;
}

/** A JoSAA / BITSAT closing row that opens Rank -> Cut off with this college, branch and category (REQ-1228). */
export function CutRow({ r, i, active, first, children }: { r: Row; i: number; active: boolean; first: boolean; children: React.ReactNode }) {
  return <PressScale testID={active ? `college-cutoff-row-${i}` : undefined} accessibilityRole="link" accessibilityLabel={`${r.label} Rank mein dekho`}
    onPress={() => { tapFeedback(); router.dismissTo(cutLink(r.link!)); }}
    style={[styles.row, first ? null : { borderTopWidth: StyleSheet.hairlineWidth, borderColor: S.chipRim }]}>
    {children}
    <Icon name="arrowUpRight" size={14} color={S.palette.textSecondary} />
  </PressScale>;
}

// Phase 63c: the liquid-glass edge on the story-style viewer panels (inner top light, lower glow, soft drop shadow)
const GLASS_EDGE = "inset 0 1px 0 rgba(255,255,255,0.32), inset 0 -10px 18px -12px rgba(255,255,255,0.14), 0 8px 24px -14px rgba(0,0,0,0.45)";

const styles = StyleSheet.create({
  list: { gap: 10 },
  card: { borderRadius: 18, borderWidth: 1, padding: 14, gap: 8, boxShadow: GLASS_EDGE },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  icon: { width: 32, height: 32, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  flex: { flex: 1, minWidth: 0 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { minHeight: 28, maxWidth: "100%", paddingHorizontal: 10, justifyContent: "center", borderRadius: 14, borderWidth: 1, boxShadow: GLASS_EDGE },
  src: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 8, minHeight: 20 },
  srcLink: { flexDirection: "row", alignItems: "center", gap: 4, maxWidth: "70%" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  tile: { width: "48%", flexGrow: 1, minHeight: 44, flexDirection: "row", alignItems: "center", gap: 8, paddingHorizontal: 10, borderRadius: 14, borderWidth: 1, boxShadow: GLASS_EDGE },
  row: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 11, minHeight: 48 },
});
