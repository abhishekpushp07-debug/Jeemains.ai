// "Meri details" at the top of the Rank tab: the reference app's ProfileBar (closed: the baby pink bar with a row of lights; open:
// the dark form), copied for the look and wired to Wit Cards' Phase 22 details (one copy on the phone and on the account,
// newest save wins). Phase 27: JEE Main only; BITSAT / COMEDK and the exam switch stay hidden until Phase 30.
import React, { useState } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import { Press, T } from "@/src/jl/components/ui";
import { Glyph } from "@/src/jl/components/Glyph";
import { Shine } from "@/src/jl/analysis/Shine";
import { colors as base, dotEdges, rankColors as colors, radius, space, tabEdges } from "@/src/jl/theme";
import { Category, Level } from "@/src/rank/api";
import { detailsLine, EMPTY_JEE, JeeDetails, readScore, SCORE, useRankDetails } from "@/src/rank/details";
import { CATEGORY_LABEL, LEVEL } from "./tones";
import { NumberField, Picker, RemoveButton, Strip, Toggle } from "./controls";
import { FormButton } from "./accent";

const LEVELS: Level[] = ["tough", "normal", "easy"];
const CATS: Category[] = ["GEN", "EWS", "OBC-NCL", "SC", "ST"];
export const STATES = ["Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
  "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka",
  "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry",
  "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"];

/** The series streak card's baby pink (reference src/components/series/looks.tsx `pinkShine`). */
const pinkShine = {
  ring: 2, tones: [base.custom_seriesPink, base.custom_seriesPinkDeep], edge: tabEdges.pink,
  gloss: base.custom_seriesPastelGloss, glint: base.custom_seriesPastelGlint, band: 84, part: 46, corner: true,
} as const;

export function ProfileBar() {
  const { details } = useRankDetails();
  const [open, setOpen] = useState(false);
  const [saved, setSaved] = useState(false);
  const narrow = useWindowDimensions().width < 360; // the reference app's 340 picture: the line in 11.5 so it fits its three lines
  if (open) return <ProfileForm onClose={done => { setOpen(false); setSaved(done); }} />;
  const j = details.jee;
  return <Press testID="rank-details-bar" onPress={() => { setSaved(false); setOpen(true); }} scaleTo={0.99} style={styles.press} accessibilityRole="button"
    accessibilityLabel={j ? `Meri details: ${detailsLine(j)}. Edit karo` : "Add details"}>
    <Shine {...pinkShine} radius={20} ring={6} band={64} edge={dotEdges.details} dots={colors.custom_rankBg} face={styles.bar}>
      <View style={styles.icon}><Glyph name="account-outline" size={17} color={colors.custom_tabInk} stroke={1.5} /></View>
      <View style={{ flex: 1, minWidth: 0, gap: 2 }}>
        <T testID="rank-details-title" w="bold" size={14} color={colors.custom_tabInk}>{j ? "Meri details" : "Add details"}</T>
        <T testID="rank-details-line" size={narrow ? 11.5 : 12} color={colors.custom_seriesPinkInk} numberOfLines={3}>
          {j ? detailsLine(j) : "Marks, percentile, rank aur category. Har tool mein pehle se bhare milenge."}
        </T>
        {saved ? <T testID="rpf-saved" w="semibold" size={11.5} color={colors.custom_tabInk}>Save ho gaya. Har tool mein bhar diya; kisi bhi tool mein alag se badal sakte ho.</T> : null}
      </View>
      <View testID="rank-details-edit" style={styles.edit}>
        <Glyph name={j ? "pencil" : "plus"} size={14} color={colors.onBrandPrimary} stroke={2} />
        <T w="heavy" size={13} color={colors.onBrandPrimary}>{j ? "Edit" : "Click"}</T>
      </View>
    </Shine>
  </Press>;
}

function ProfileForm({ onClose }: { onClose: (saved: boolean) => void }) {
  const { details, save } = useRankDetails();
  const [p, setP] = useState<JeeDetails>(details.jee ?? EMPTY_JEE);
  const [picker, setPicker] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const jee = (x: Partial<JeeDetails>) => { setP(v => ({ ...v, ...x })); setProblem(null); };
  const submit = async () => {
    for (const [k, v] of [["marks", p.marks], ["percentile", p.pct], ["rank", p.rank]] as const) {
      const r = readScore(k, v);
      if (typeof r === "string") { setProblem(r); return; }
    }
    setBusy(true);
    try {
      await save({ ...p, marks: p.marks.trim(), pct: p.pct.trim(), rank: p.rank.trim(), level: p.marks.trim() ? p.level : "normal" });
      onClose(true);
    } catch (e) { setProblem(e instanceof Error ? e.message : "Kuch gadbad hui."); setBusy(false); }
  };
  const remove = async () => {
    setBusy(true);
    try { await save(null); onClose(false); } catch (e) { setProblem(e instanceof Error ? e.message : "Kuch gadbad hui."); setBusy(false); }
  };
  const box = (testID: string, kind: keyof typeof SCORE, value: string, onChange: (v: string) => void) => {
    const r = SCORE[kind];
    return <NumberField testID={testID} label={r.label} placeholder={r.hint} value={value} onChange={onChange} max={r.len} decimal={r.decimal} signed={kind === "marks"} />;
  };
  const scores = [p.marks, p.pct, p.rank].filter(v => v.trim()).length;
  return <Strip title="Meri details" testID="rank-details-form" right={<RemoveButton testID="rpf-close" label="Meri details band karo" onPress={() => onClose(false)} />}>
    <T size={12.5} color={colors.custom_softText}>Ek baar bharo, sab optional hai. Save karte hi ye har tool mein pehle se bhara milega; kisi bhi tool mein alag se badal sakte ho.</T>
    <View style={styles.wrap}>
      {box("rpf-jee-marks", "marks", p.marks, v => jee({ marks: v }))}
      {box("rpf-jee-percentile", "percentile", p.pct, v => jee({ pct: v }))}
      {box("rpf-jee-rank", "rank", p.rank, v => jee({ rank: v }))}
    </View>
    <T testID="rpf-jee-note" size={11.5} color={colors.custom_dim}>
      {scores > 1 ? "Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks." : "Jo pata hai wahi bharo, koi ek kaafi hai."}
    </T>
    {p.marks.trim() ? <View style={styles.row}>
      <T w="semibold" size={12} color={colors.muted} style={styles.rowLabel}>Paper</T>
      {LEVELS.map(l => <Toggle key={l} testID={`rpf-level-${l}`} label={LEVEL[l].label} on={p.level === l} ink={LEVEL[l].ink} soft={LEVEL[l].soft} onPress={() => jee({ level: l })} />)}
    </View> : null}
    <View style={styles.wrap}>
      {CATS.map(c => <Toggle key={c} testID={`rpf-cat-${c}`} label={CATEGORY_LABEL[c]} on={p.category === c} onPress={() => jee({ category: c })} />)}
    </View>
    <View style={styles.wrap}>
      <Toggle testID="rpf-female" label="Female" on={p.female} onPress={() => jee({ female: !p.female })} />
      <Toggle testID="rpf-pwd" label="PwD" on={p.pwd} onPress={() => jee({ pwd: !p.pwd })} />
      <Toggle testID="rpf-state" label={p.state ?? "Home state"} on={!!p.state} caret onPress={() => setPicker(true)} />
    </View>
    {problem ? <T testID="rpf-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
    <FormButton testID="rpf-save" label="Save karo" busy={busy} onPress={() => void submit()} />
    {details.jee ? <Press testID="rpf-remove" onPress={() => void remove()} style={styles.link} accessibilityRole="button">
      <T w="bold" size={13} color={colors.custom_softText}>Meri details hatao</T>
    </Press> : null}
    <Picker visible={picker} title="Home state" options={STATES} value={p.state ? [p.state] : []} allLabel="No home state"
      onChange={v => jee({ state: v[0] ?? null })} onClose={() => setPicker(false)} testID="rpf-state-picker" />
  </Strip>;
}

const styles = StyleSheet.create({
  press: { borderRadius: 20 },
  bar: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 56, paddingVertical: space.sm, paddingHorizontal: 10 },
  icon: { width: 34, height: 34, borderRadius: 17, backgroundColor: colors.custom_tabChip, alignItems: "center", justifyContent: "center" },
  edit: { flexDirection: "row", alignItems: "center", gap: 5, minHeight: 44, paddingHorizontal: 14, borderRadius: radius.pill, backgroundColor: colors.custom_tabInk },
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm, flexWrap: "wrap" },
  rowLabel: { width: 44 },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
});
