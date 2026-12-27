// Phase 50 (REQ-1169..1171): the medical college hero's type chip + 3 sourced stat chips, and the "Your chance" card.
// Words come from the server's template file (c.medical: hero chips, the chance bands and lines); the numbers are the
// MCC 2025 rows Rank shows. Your chance is never a promise: its footnote says so.
import { router } from "expo-router";
import React from "react";
import { Linking, ScrollView, StyleSheet, View } from "react-native";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Chance, chanceOf, catLabel, fmtRank, neetLink, savedRank, useNeetProfile } from "@/src/jl/rank/neetApi";
import type { NeetCutoff } from "@/src/jl/rank/neetApi";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { cutLink, type College } from "../api";

type CutL = { exam: string; college: string; branch: string; category: string }; // Phase 56: an engineering v2 cut-off chip

export type Medical = {
  hero: { type_chip: string; chips: { key: string; label: string; source?: string | null; link?: { id: string; quota: string; category: string } }[] };
  admission: NeetCutoff | null;
  chance: { safe: number; close: number; reach: number; labels: Record<Chance, string>; title: string; line: string; row: string; footnote: string; cta: string; cta_sub: string; none: string };
  micro: Record<string, string>; quota_short: Record<string, string>;
};
const fill = (t: string, v: Record<string, string | number>) => t.replace(/\{(\w+)\}/g, (_, k) => String(v[k] ?? ""));

/** On the hero photo: white glass chips (the photo's dark gradient is under them in both themes). */
export function HeroChips({ m }: { m: Medical }) {
  // one row that scrolls sideways (chrome, not content): the hero text never grows into the photo / initials
  return <ScrollView horizontal showsHorizontalScrollIndicator={false} testID="college-hero-chips" contentContainerStyle={styles.chips} style={styles.chipRow}>
    <View testID="college-type-chip" style={[styles.chip, styles.typeChip]}><T variant="caption" style={styles.typeInk}>{m.hero.type_chip}</T></View>
    {m.hero.chips.map((c) => <PressScale key={c.key} testID={`college-stat-${c.key}`} hitSlop={7} accessibilityRole="link"
      onPress={() => { tapFeedback(); if (c.link && "exam" in c.link) router.dismissTo(cutLink(c.link as unknown as CutL)); else if (c.link) router.dismissTo(neetLink(c.link)); else if (c.source) void Linking.openURL(c.source); }} style={styles.chip}>
      <T variant="caption" numberOfLines={1} style={styles.white}>{c.label}</T>
    </PressScale>)}
  </ScrollView>;
}

const MAIN = ["All India", "Open Seat Quota", "Deemed/Paid Seats Quota"]; // the quotas any NEET candidate can use

export function ChanceCard({ c, m }: { c: College; m: Medical }) {
  const { colors } = useTheme();
  const [p] = useNeetProfile();
  const rank = savedRank(p);
  const a = m.admission;
  if (!a) return null;
  const ink: Record<Chance, string> = { safe: colors.success, close: colors.brandPrimary, reach: colors.warning, tough: colors.error };
  if (!rank) return <PressScale testID="college-chance-cta" accessibilityRole="link" onPress={() => { tapFeedback(); router.dismissTo(`/rank?tool=college&exam=neet&at=${Date.now()}`); }}
    style={[styles.card, { backgroundColor: colors.glassTop, borderColor: colors.brandPrimary }]}>
    <View style={styles.head}><Icon name="target" size={18} color={colors.brandPrimary} /><T variant="headline" style={styles.flex}>{m.chance.cta}</T><Icon name="arrowRight" size={16} color={colors.brandPrimary} /></View>
    <T variant="caption" tone="secondary">{m.chance.cta_sub}</T>
  </PressScale>;
  const cats = [p.pwd ? `${p.category}-PwD` : p.category, ...(p.category !== "Open" ? [p.pwd ? "Open-PwD" : "Open"] : [])];
  const rows = a.quotas.filter((q) => MAIN.includes(q.quota)).flatMap((q) => q.rows.filter((r) => cats.includes(r.category)).map((r) => {
    const last = [...a.rounds].reverse().find((x) => r.cells[x.key]);
    return last ? { q: q.quota, cat: r.category, close: r.cells[last.key].close, round: last.label } : null;
  })).filter((x): x is NonNullable<typeof x> => !!x).slice(0, 4);
  return <View testID="college-chance" style={[styles.card, { backgroundColor: colors.glassTop, borderColor: colors.border }]}>
    <View style={styles.head}><Icon name="target" size={18} color={colors.text} /><T variant="headline" style={styles.flex}>{m.chance.title}</T></View>
    <T testID="college-chance-line" variant="callout" tone="secondary">{fill(m.chance.line, { rank: fmtRank(rank), category: catLabel(cats[0]) })}</T>
    {rows.map((r) => {
      const ch = chanceOf(rank, r.close, m.chance);
      return <PressScale key={`${r.q}-${r.cat}`} testID={`college-chance-row-${r.cat}`} accessibilityRole="link" onPress={() => { tapFeedback(); router.dismissTo(neetLink({ id: a.institute.id, quota: r.q, category: r.cat })); }}
        style={[styles.row, { borderColor: colors.border }]}>
        <View testID={`college-chance-${ch}`} style={[styles.tag, { borderColor: ink[ch] }]}><T variant="caption" style={{ color: ink[ch] }}>{m.chance.labels[ch]}</T></View>
        <T variant="caption" style={styles.flex}>{fill(m.chance.row, { quota: m.quota_short[r.q] ?? r.q, category: catLabel(r.cat), close: fmtRank(r.close), round: r.round, year: a.year })}</T>
      </PressScale>;
    })}
    {rows.length === 0 ? <T testID="college-chance-none" variant="caption" tone="tertiary">{fill(m.chance.none, { college: c.short })}</T> : null}
    <T testID="college-chance-footnote" variant="caption" tone="tertiary">{m.chance.footnote}</T>
  </View>;
}

const styles = StyleSheet.create({
  chipRow: { flexGrow: 0, marginTop: 4, marginHorizontal: -space.lg },
  chips: { flexDirection: "row", gap: 6, paddingHorizontal: space.lg },
  chip: { flexShrink: 0, height: 30, paddingHorizontal: 10, borderRadius: radius.pill, borderWidth: 1, borderColor: "rgba(255,255,255,0.45)", backgroundColor: "rgba(10,14,30,0.55)", justifyContent: "center" },
  typeChip: { backgroundColor: "#FFFFFF", borderColor: "#FFFFFF" }, // on the photo, both themes
  typeInk: { color: "#0A0E1E" },
  white: { color: "#FFFFFF" },
  card: { borderRadius: radius.lg, borderWidth: 1, padding: space.lg, gap: space.sm },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm },
  flex: { flex: 1, minWidth: 0 },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44, borderTopWidth: StyleSheet.hairlineWidth, paddingTop: 6 },
  tag: { minWidth: 60, paddingHorizontal: 8, paddingVertical: 3, borderRadius: radius.pill, borderWidth: 1, alignItems: "center" },
});
