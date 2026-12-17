// Shared pieces of the JEE Advanced / WBJEE tools: the details form (category, PwD, gender or West Bengal domicile,
// TFW, score boxes), round-by-round closing cells and one college-branch row. Text only, in the dark Rank look.
import React, { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { Press, T } from "@/src/components/ui";
import { rankColors as colors, radius, space } from "@/src/theme";
import { fmt, fmtRange } from "./api";
import { SERIF, TAG } from "./tones";
import { NumberField, Tag, Toggle } from "./controls";
import { edgeOf } from "./SeatList";
import { ownList, XCell, XExam, xMeta, XMeta, XProfile, XResult, XRow } from "./xApi";
import { StatePick, StateRankField } from "./XState";

/** The exam's colleges, branches and rules (loaded once per app run). */
export function useXMeta(e: XExam) {
  const [metas, setMetas] = useState<Partial<Record<XExam, XMeta>>>({});
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => {
    let live = true;
    setError(null);
    xMeta(e).then(m => { if (live) setMetas(x => ({ ...x, [e]: m })); }).catch(err => { if (live) setError(err.message); });
    return () => { live = false; };
  }, [e, tries]);
  return { meta: metas[e] ?? null, error, retry: () => setTries(t => t + 1) };
}

/** Category, PwD and the exam's own seat rules: Female (JEE Advanced), West Bengal domicile + TFW (WBJEE). */
export function ProfileFields({ m, p, set, prefix }: { m: XMeta; p: XProfile; set: (x: Partial<XProfile>) => void; prefix: string }) {
  return <>
    <View style={styles.wrap}>
      {m.categories.map(c => <Toggle key={c.key} testID={`${prefix}-cat-${c.key}`} label={c.label} on={p.category === c.key} onPress={() => set({ category: c.key })} />)}
    </View>
    <View style={styles.wrap}>
      <Toggle testID={`${prefix}-pwd`} label="PwD" on={p.pwd} onPress={() => set({ pwd: !p.pwd })} />
      {m.fields.female ? <Toggle testID={`${prefix}-female`} label="Female" on={p.female} onPress={() => set({ female: !p.female })} /> : null}
      {m.fields.home ? <Toggle testID={`${prefix}-home`} label="West Bengal domicile" on={p.home} onPress={() => set({ home: !p.home })} /> : null}
      {m.fields.tfw && p.home ? <Toggle testID={`${prefix}-tfw`} label="TFW eligible" on={p.tfw} onPress={() => set({ tfw: !p.tfw })} /> : null}
    </View>
    {m.fields.state ? <StatePick m={m} p={p} set={set} prefix={prefix} /> : null}
  </>;
}

/** Marks or the rank card's rank, plus the extra ranks this profile needs (category / PwD rank, JEE Main rank for WBJEE's JEE Main seats). */
export function ScoreFields({ m, p, set, prefix, onSubmit, marksOnly }: {
  m: XMeta; p: XProfile; set: (x: Partial<XProfile>) => void; prefix: string; onSubmit?: () => void; marksOnly?: boolean;
}) {
  const cat = m.categories.find(c => c.key === p.category)?.label ?? p.category;
  return <>
    <View style={styles.wrap}>
      <NumberField testID={`${prefix}-marks`} label={m.score.marks} value={p.marks} onChange={v => set({ marks: v })}
        placeholder={m.exam === "adv" ? "e.g. 180" : m.exam === "neet" ? "e.g. 600" : "e.g. 120"} max={4} signed onSubmit={onSubmit} />
      {marksOnly ? null : <NumberField testID={`${prefix}-rank`} label={m.score.rank} value={p.rank} onChange={v => set({ rank: v })} placeholder="e.g. 4500" max={7} onSubmit={onSubmit} />}
    </View>
    {marksOnly || !ownList(m, p) ? null : <View style={styles.wrap}><StateRankField m={m} p={p} set={set} prefix={prefix} onSubmit={onSubmit} /></View>}
    {marksOnly ? null : <View style={styles.wrap}>
      {m.fields.cat_rank && p.category !== "GEN" ? <NumberField testID={`${prefix}-cat-rank`} label={`${cat} rank (optional)`} value={p.catRank}
        onChange={v => set({ catRank: v })} placeholder="rank card se" max={7} onSubmit={onSubmit} /> : null}
      {m.fields.pwd_rank && p.pwd ? <NumberField testID={`${prefix}-pwd-rank`} label={`${p.category === "GEN" ? "CRL-PwD" : `${cat}-PwD`} rank (optional)`} value={p.pwdRank}
        onChange={v => set({ pwdRank: v })} placeholder="rank card se" max={6} onSubmit={onSubmit} /> : null}
      {m.fields.jee_rank ? <NumberField testID={`${prefix}-jee-rank`} label="JEE Main CRL (optional)" value={p.jeeRank} onChange={v => set({ jeeRank: v })}
        placeholder="JEE Main seats ke liye" max={7} onSubmit={onSubmit} /> : null}
    </View>}
    {!marksOnly && p.marks.trim() && p.rank.trim() ? <T size={12} color={colors.muted}>Dono bhare hain, to rank se dikhayenge.</T> : null}
  </>;
}

/** Every round's closing rank; with a score the rounds the student is inside light up; `need` adds the marks for each. */
export function Cells({ rounds, cells, need, testID }: { rounds: string[]; cells: XCell[]; need?: boolean; testID: string }) {
  return <View testID={testID} style={styles.cells}>
    {cells.map((c, i) => {
      const sure = c.in && c.hi !== null && c.close !== null && c.close >= c.hi;
      return <View key={rounds[i]} style={[styles.cell, c.in && (sure ? styles.cellIn : styles.cellEdge)]}>
        <T size={10.5} color={colors.muted}>{rounds[i]}</T>
        <T w="bold" size={12.5} color={c.close ? colors.onSurface : colors.custom_dim}>{c.close ? fmt(c.close) : "—"}</T>
        {need && c.need !== null && c.close ? <T size={10.5} color={colors.custom_softText}>{c.need}+ marks</T> : null}
      </View>;
    })}
  </View>;
}

/** One college-branch: name, seat path, chance, every round, last year and (Target) the marks its closing needed. */
export function RowCard({ row, rounds, title, sub, trend, testID, big, onPress, open, children }: {
  row: XRow; rounds: string[]; title: string; sub: string; trend: string; testID: string; big?: React.ReactNode; onPress?: () => void; open?: boolean; children?: React.ReactNode;
}) {
  const body = <>
    <View style={styles.head}>
      <View style={{ flex: 1, gap: 3 }}>
        <T w="bold" size={14.5} numberOfLines={2}>{title}</T>
        {sub ? <T size={12} color={colors.custom_softText} numberOfLines={2}>{sub}</T> : null}
        <T size={11.5} color={colors.muted} numberOfLines={2}>{row.path} · {row.rank_type}</T>
      </View>
      {big ?? null}
    </View>
    <View style={styles.wrap}>
      {row.tag ? <Tag testID={`${testID}-tag`} label={TAG[row.tag].label} ink={TAG[row.tag].ink} soft={TAG[row.tag].soft} /> : null}
      <T size={11.5} color={colors.muted}>Final {fmt(row.final.close)} ({row.final.label}){row.y25 ? ` · ${trend}: ${fmt(row.y25)}` : ""}</T>
    </View>
  </>;
  return <View style={[styles.row, { borderLeftColor: edgeOf(row.tag, false) }]}>
    {onPress ? <Press testID={testID} onPress={onPress} scaleTo={0.99} accessibilityRole="button" accessibilityState={{ expanded: !!open }}
      accessibilityLabel={`${title}, ${sub}`} style={{ gap: space.sm }}>{body}</Press> : <View testID={testID} style={{ gap: space.sm }}>{body}</View>}
    {children}
  </View>;
}

/** The marks a closing rank needed, big on the right of a row. */
export function Need({ need, max, testID }: { need: number | null; max: number; testID: string }) {
  return <View style={styles.big}>
    <T testID={testID} color={colors.custom_rankSilver} style={styles.serif}>{need === null ? "—" : `${need}+`}</T>
    <T size={10.5} color={colors.muted}>{need === null ? "rank se" : `marks / ${max}`}</T>
  </View>;
}

/** The student's ranks above a list. */
export function YouLine({ r, testID }: { r: XResult; testID: string }) {
  return <View testID={testID} style={styles.you}>
    <T w="semibold" size={13}>{r.summary}</T>
    {r.lines.map(l => <T key={l.label} size={12.5} color={colors.custom_softText}>{l.label}: {fmtRange(l.range)}</T>)}
    {r.lines.length === 0 ? <T size={12.5} color={colors.custom_flame}>Is score se koi rank list nahi bani.</T> : null}
    {[r.spread, r.check].map(n => n ? <T key={n} size={11.5} color={colors.custom_dim}>{n}</T> : null)}
  </View>;
}

export function Notes({ notes }: { notes: (string | undefined)[] }) {
  return <View style={{ gap: 4 }}>{notes.map(n => n ? <T key={n} size={11.5} color={colors.custom_dim}>{n}</T> : null)}</View>;
}

export const xStyles = StyleSheet.create({
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: space.sm, alignItems: "center" },
  pager: { flexDirection: "row", gap: space.sm, justifyContent: "center", paddingTop: space.sm },
  pageBtn: { minHeight: 44, minWidth: 96, borderRadius: radius.pill, borderWidth: 1, borderColor: colors.custom_cardLineStrong, alignItems: "center", justifyContent: "center", paddingHorizontal: space.lg },
  pageOn: { backgroundColor: colors.onSurface, borderColor: colors.onSurface },
});

const styles = StyleSheet.create({
  wrap: xStyles.wrap,
  cells: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  cell: { flexGrow: 1, flexBasis: 54, minWidth: 54, paddingVertical: 6, paddingHorizontal: 8, borderRadius: 10, gap: 1,
    backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine },
  cellIn: { borderColor: TAG.safe.ink, backgroundColor: TAG.safe.soft },
  cellEdge: { borderColor: TAG.borderline.ink, backgroundColor: TAG.borderline.soft },
  row: { gap: space.sm, padding: space.md, borderRadius: 16, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLine, borderLeftWidth: 3 },
  head: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
  big: { alignItems: "flex-end", minWidth: 72 },
  serif: { fontFamily: SERIF, fontSize: 24, lineHeight: 30 },
  you: { gap: 3, padding: space.md, borderRadius: 14, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine },
});
