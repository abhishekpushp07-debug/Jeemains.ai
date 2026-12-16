// Phase 50 (REQ-1166..1168): one presented medical tab: the headline sentence, up to 2 more, 1-3 big numbers and one
// visual (NIRF sparkline, category chips, a parts bar or icons). Every word comes from the server's template file
// (data/colleges/templates/medical_copy.json) filled with sourced numbers. Used in place (InPlace.tsx) and in story mode
// (TabView's info panel), so both read the same. A cut-off chip opens Rank -> NEET Cut off, preselected (REQ-1174).
import { bigWraps } from "../viewer/tabs";
import { router } from "expo-router";
import React from "react";
import { Linking, StyleSheet, View } from "react-native";
import Svg, { Circle, Polyline } from "react-native-svg";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { neetLink } from "@/src/jl/rank/neetApi";
import { story as S } from "@/src/theme";
import { T } from "@/src/type/Text";

export type LeadLink = { id: string; quota: string; category: string; round?: string; close?: number };
export type LeadVisual =
  | { kind: "spark"; label: string; invert?: boolean; points: { x: string; y: number }[] }
  | { kind: "chips"; items: { label: string; value?: string; sub?: string; link?: LeadLink }[] }
  | { kind: "bar"; parts: { label: string; value: number }[] }
  | { kind: "icons"; items: { icon: string; label: string }[] };
export type LeadData = { headline: string; lines: string[]; big: { label: string; value: string }[]; visual: LeadVisual; seeAll?: LeadLink | null; seeLabel?: string;
  stateQuota?: { text: string; url: string | null } | null };

const ICONS = new Set<string>(["college", "flask", "medal", "shield", "gem", "globe", "pin", "phone", "mail", "trophy", "star", "sparkle", "bell", "news"]);
const go = (l: LeadLink) => { tapFeedback(); router.dismissTo(neetLink(l)); };

export function LeadBody({ lead, active }: { lead: LeadData; active: boolean }) {
  const id = (s: string) => (active ? s : undefined);
  return <View style={styles.wrap}>
    <T testID={id("college-lead-headline")} variant="headline" style={styles.text}>{lead.headline}</T>
    {lead.lines.map((l, i) => <T key={i} testID={id(`college-lead-line-${i}`)} variant="callout" style={styles.soft}>{l}</T>)}
    <View testID={id("college-lead-big")} style={[styles.bigRow, bigWraps(lead) !== "row" && styles.bigWrap]}>
      {lead.big.map((b, i) => <View key={`${b.label}${i}`} style={[styles.big, bigWraps(lead) === "half" && styles.bigHalf, bigWraps(lead) === "full" && styles.bigFull, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
        <T variant="title" numberOfLines={1} adjustsFontSizeToFit minimumFontScale={0.6} style={styles.num}>{b.value}</T>
        <T variant="caption" numberOfLines={3} style={styles.faint}>{b.label}</T>
      </View>)}
    </View>
    <Visual v={lead.visual} active={active} />
    {lead.stateQuota ? <StateQuota q={lead.stateQuota} testID={id("college-lead-state-quota")} /> : null}
    {lead.seeAll ? <PressScale testID={id("college-lead-see-all")} accessibilityRole="link" onPress={() => go(lead.seeAll!)} style={[styles.row, styles.see, { borderColor: S.palette.text }]}>
      <T variant="label" style={styles.text}>{lead.seeLabel}</T><Icon name="arrowRight" size={16} color={S.palette.text} />
    </PressScale> : null}
  </View>;
}

function StateQuota({ q, testID }: { q: { text: string; url: string | null }; testID?: string }) {
  const body = <>
    <Icon name="pin" size={15} color={S.palette.text} />
    <T variant="caption" style={[styles.flex, styles.text]}>{q.text}{q.url ? ` · ${q.url.replace(/^https?:\/\/(www\.)?/, "")}` : ""}</T>
  </>;
  const box = [styles.row, { borderColor: S.chipRim, backgroundColor: S.chip }];
  return q.url ? <PressScale testID={testID} accessibilityRole="link" onPress={() => void Linking.openURL(q.url!)} style={box}>{body}</PressScale> : <View testID={testID} style={box}>{body}</View>;
}

function Visual({ v, active }: { v: LeadVisual; active: boolean }) {
  const id = active ? `college-lead-visual-${v.kind}` : undefined;
  if (v.kind === "chips") return <View testID={id} style={styles.chips}>{v.items.map((c, i) => {
    const body = <>
      <T variant="caption" numberOfLines={1} style={styles.soft}>{c.label}</T>
      {c.value ? <T variant="label" style={styles.text}>{c.value}</T> : null}
      {c.sub ? <T variant="caption" numberOfLines={1} style={styles.faint}>{c.sub}</T> : null}
    </>;
    return c.link ? <PressScale key={`${c.label}${i}`} testID={active ? `college-lead-chip-${c.link.category}` : undefined} accessibilityRole="link"
      accessibilityLabel={`${c.label} ${c.value ?? ""}, Rank mein dekho`} onPress={() => go(c.link!)} style={[styles.chip, { borderColor: S.palette.textTertiary, backgroundColor: S.chip }]}>{body}</PressScale>
      : <View key={`${c.label}${i}`} style={[styles.chip, { borderColor: S.chipRim, backgroundColor: S.chip }]}>{body}</View>;
  })}</View>;
  if (v.kind === "bar") {
    const total = v.parts.reduce((n, p) => n + p.value, 0) || 1;
    const shade = [S.palette.text, S.palette.textSecondary, S.palette.textTertiary, S.chipRim];
    return <View testID={id} style={{ gap: 8 }}>
      <View style={[styles.bar, { borderColor: S.chipRim }]}>{v.parts.map((p, i) => <View key={i} style={{ flex: Math.max(0.03, p.value / total), backgroundColor: shade[i % shade.length] }} />)}</View>
      <View style={styles.legend}>{v.parts.slice(0, 4).map((p, i) => <View key={i} style={styles.legendItem}>
        <View style={[styles.swatch, { backgroundColor: shade[i % shade.length] }]} /><T variant="caption" numberOfLines={1} style={styles.soft}>{`${p.label} ${p.value.toLocaleString("en-IN")}`}</T>
      </View>)}</View>
    </View>;
  }
  if (v.kind === "icons") return <View testID={id} style={styles.chips}>{v.items.map((x, i) => <View key={i} style={[styles.iconItem, { borderColor: S.chipRim, backgroundColor: S.chip }]}>
    <Icon name={(ICONS.has(x.icon) ? x.icon : "info") as IconName} size={16} color={S.palette.text} /><T variant="caption" numberOfLines={1} style={styles.text}>{x.label}</T>
  </View>)}</View>;
  return <Spark v={v} testID={id} />;
}

/** NIRF rank over the years: a small line, rank 1 at the top (invert), each year's rank under its dot. */
function Spark({ v, testID }: { v: Extract<LeadVisual, { kind: "spark" }>; testID?: string }) {
  const W = 260, H = 56, pad = 10;
  const ys = v.points.map((p) => p.y);
  const lo = Math.min(...ys), hi = Math.max(...ys);
  const x = (i: number) => (v.points.length === 1 ? W / 2 : pad + (i * (W - 2 * pad)) / (v.points.length - 1));
  const y = (r: number) => (hi === lo ? H / 2 : pad + ((v.invert ? r - lo : hi - r) * (H - 2 * pad)) / (hi - lo));
  return <View testID={testID} style={{ gap: 4 }}>
    <T variant="caption" style={styles.faint}>{v.label}</T>
    <Svg width="100%" height={H} viewBox={`0 0 ${W} ${H}`}>
      <Polyline points={v.points.map((p, i) => `${x(i)},${y(p.y)}`).join(" ")} fill="none" stroke={S.palette.text} strokeWidth={2} />
      {v.points.map((p, i) => <Circle key={p.x} cx={x(i)} cy={y(p.y)} r={4} fill={S.palette.text} />)}
    </Svg>
    <View style={styles.legend}>{v.points.map((p) => <T key={p.x} variant="caption" style={styles.soft}>{`${p.x}: #${p.y}`}</T>)}</View>
  </View>;
}

const styles = StyleSheet.create({
  wrap: { gap: 8 },
  text: { color: S.palette.text },
  soft: { color: S.palette.textSecondary },
  faint: { color: S.palette.textTertiary },
  flex: { flex: 1, flexShrink: 1 },
  bigRow: { flexDirection: "row", gap: 8 },
  bigWrap: { flexWrap: "wrap" },
  bigHalf: { flexGrow: 1, flexBasis: "45%" },
  bigFull: { flexBasis: "100%" },
  big: { flex: 1, minWidth: 0, borderRadius: 14, borderWidth: 1, paddingHorizontal: 10, paddingVertical: 6, gap: 1 },
  num: { color: S.palette.text, fontSize: 21, lineHeight: 25, fontVariant: ["tabular-nums"] },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  chip: { minWidth: 76, flexGrow: 1, flexBasis: "22%", borderRadius: 12, borderWidth: 1, paddingHorizontal: 8, paddingVertical: 4, minHeight: 44, justifyContent: "center" },
  bar: { height: 12, borderRadius: 6, borderWidth: 1, overflow: "hidden", flexDirection: "row" },
  legend: { flexDirection: "row", flexWrap: "wrap", justifyContent: "space-between", columnGap: 10, rowGap: 2 },
  legendItem: { flexDirection: "row", alignItems: "center", gap: 5, maxWidth: "100%" },
  swatch: { width: 8, height: 8, borderRadius: 4 },
  iconItem: { flexDirection: "row", alignItems: "center", gap: 6, borderRadius: 12, borderWidth: 1, paddingHorizontal: 10, minHeight: 36 },
  row: { flexDirection: "row", alignItems: "center", gap: 8, borderRadius: 14, borderWidth: 1, paddingHorizontal: 12, minHeight: 44 },
  see: { justifyContent: "space-between" },
});
