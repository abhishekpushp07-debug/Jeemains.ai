// The "Meri details" bar and form (REQ-525–529; the reference ProfileBar.tsx), JEE Main section, in Wit Cards glass.
import { useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyToggle } from "@/src/kit/controls";
import { GlossyCTA } from "@/src/kit/feedback";
import { CATEGORIES, CATEGORY_LABEL, LEVEL, Level } from "@/src/rank/api";
import { detailsLine, EMPTY_JEE, JeeDetails, readScore, SCORE, useRankDetails } from "@/src/rank/details";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function Chips<V extends string>({ items, value, onChange, testID }: { items: { key: V; label: string }[]; value: V; onChange: (v: V) => void; testID: string }) {
  const { colors } = useTheme();
  return (
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} style={styles.chipRow}>
      {items.map((it) => (
        <PressScale key={it.key} testID={`${testID}-${it.key}`} accessibilityRole="button" accessibilityState={{ selected: value === it.key }} onPress={() => onChange(it.key)}
          style={[styles.chip, { borderColor: value === it.key ? colors.gold : colors.hairline, backgroundColor: value === it.key ? colors.goldFill : undefined }]}>
          <T variant="label">{it.label}</T>
        </PressScale>
      ))}
    </ScrollView>
  );
}

export function Field({ label, value, onChange, hint, testID, len, error }: { label: string; value: string; onChange: (v: string) => void; hint: string; testID: string; len: number; error?: boolean }) {
  const { colors } = useTheme();
  return (
    <View style={styles.field}>
      <T variant="caption" tone="secondary">{label}</T>
      <TextInput testID={testID} value={value} onChangeText={onChange} placeholder={hint} placeholderTextColor={colors.textTertiary} maxLength={len} keyboardType="numbers-and-punctuation"
        style={[styles.input, { color: colors.text, borderColor: error ? colors.ruby : colors.hairline, backgroundColor: colors.glassTop }]} />
    </View>
  );
}

export function DetailsBar() {
  const { colors } = useTheme();
  const { details } = useRankDetails();
  const [open, setOpen] = useState(false);
  const j = details.jee;
  return (
    <>
      <PressScale testID="rank-details-bar" accessibilityRole="button" onPress={() => setOpen(true)}>
        <GlassCard style={[styles.bar, { borderColor: j ? colors.emerald : colors.gold }]}>
          <View style={[styles.dot, { borderColor: j ? colors.emerald : colors.gold }]}><Icon name={j ? "check" : "me"} size={16} color={j ? colors.emerald : colors.gold} /></View>
          <View style={styles.flex}>
            <T variant="label">{j ? "Meri details" : "Add details"}</T>
            <T testID="rank-details-line" variant="caption" tone="secondary" numberOfLines={2}>{j ? detailsLine(j) : "Marks, percentile, rank aur category. Har tool mein pehle se bhare milenge."}</T>
          </View>
          <T variant="label" style={{ color: colors.sapphire }}>{j ? "Edit" : "Click"}</T>
        </GlassCard>
      </PressScale>
      {open ? <DetailsForm onClose={() => setOpen(false)} /> : null}
    </>
  );
}

function DetailsForm({ onClose }: { onClose: () => void }) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const { details, save } = useRankDetails();
  const [p, setP] = useState<JeeDetails>(details.jee ?? EMPTY_JEE);
  const [problem, setProblem] = useState<string | null>(null);
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [statePick, setStatePick] = useState(false);
  const set = (x: Partial<JeeDetails>) => { setP((v) => ({ ...v, ...x })); setProblem(null); setNote(null); };
  const scores = [p.marks, p.pct, p.rank].filter((v) => v.trim()).length;
  const submit = async () => {
    for (const [k, v] of [["marks", p.marks], ["percentile", p.pct], ["rank", p.rank]] as const) {
      const r = readScore(k, v);
      if (typeof r === "string") { setProblem(r); return; }
    }
    setBusy(true);
    try {
      await save({ ...p, marks: p.marks.trim(), pct: p.pct.trim(), rank: p.rank.trim(), level: p.marks.trim() ? p.level : "normal" });
      setNote({ ok: true, text: "Save ho gaya. Har tool mein bhar diya; kisi bhi tool mein alag se badal sakte ho." });
    } catch (e) { setNote({ ok: false, text: e instanceof Error ? e.message : "Kuch gadbad hui." }); } finally { setBusy(false); }
  };
  const remove = async () => {
    setBusy(true);
    try { await save(null); setP(EMPTY_JEE); onClose(); } catch (e) { setNote({ ok: false, text: e instanceof Error ? e.message : "Kuch gadbad hui." }); } finally { setBusy(false); }
  };
  return (
    <Modal visible transparent animationType="fade" onRequestClose={onClose}>
      <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <GlassCard testID="rank-details-form" style={[styles.sheet, { backgroundColor: colors.surface, paddingBottom: insets.bottom + 16, maxHeight: "92%" }]}>
          <View style={styles.row}>
            <T variant="headline" style={styles.flex}>Meri details</T>
            <PressScale testID="rpf-close" accessibilityRole="button" accessibilityLabel="Meri details band karo" onPress={onClose} style={styles.x}><Icon name="close" size={20} color={colors.textSecondary} /></PressScale>
          </View>
          <ScrollView keyboardShouldPersistTaps="handled" contentContainerStyle={styles.gap}>
            <T variant="caption" tone="secondary">Ek baar bharo, sab optional hai. Save karte hi ye har tool mein pehle se bhara milega; kisi bhi tool mein alag se badal sakte ho.</T>
            <T variant="eyebrow" style={{ color: colors.gold }}>JEE MAIN</T>
            <View style={styles.fields}>
              <Field testID="rpf-jee-marks" label={SCORE.marks.label} hint={SCORE.marks.hint} len={SCORE.marks.len} value={p.marks} onChange={(v) => set({ marks: v })} />
              <Field testID="rpf-jee-percentile" label={SCORE.percentile.label} hint={SCORE.percentile.hint} len={SCORE.percentile.len} value={p.pct} onChange={(v) => set({ pct: v })} />
              <Field testID="rpf-jee-rank" label={SCORE.rank.label} hint={SCORE.rank.hint} len={SCORE.rank.len} value={p.rank} onChange={(v) => set({ rank: v })} />
            </View>
            <T testID="rpf-jee-note" variant="caption" tone="tertiary">{scores > 1 ? "Ek se zyada bhare hain: sabse pakka number chalega. Pehle Rank, phir Percentile, phir Marks." : "Jo pata hai wahi bharo, koi ek kaafi hai."}</T>
            {p.marks.trim() ? (
              <>
                <T variant="label">Paper</T>
                <Chips testID="rpf-level" value={p.level} onChange={(v: Level) => set({ level: v })} items={(["tough", "normal", "easy"] as Level[]).map((k) => ({ key: k, label: LEVEL[k].label }))} />
              </>
            ) : null}
            <Chips testID="rpf-cat" value={p.category} onChange={(v) => set({ category: v })} items={CATEGORIES.map((c) => ({ key: c, label: CATEGORY_LABEL[c] }))} />
            <View style={styles.row}><T variant="label" style={styles.flex}>Female</T><GlossyToggle testID="rpf-female" label="Female" value={p.female} onChange={(v) => set({ female: v })} /></View>
            <View style={styles.row}><T variant="label" style={styles.flex}>PwD</T><GlossyToggle testID="rpf-pwd" label="PwD" value={p.pwd} onChange={(v) => set({ pwd: v })} /></View>
            <PressScale testID="rpf-state" accessibilityRole="button" onPress={() => setStatePick(true)} style={[styles.pick, { borderColor: colors.hairline }]}>
              <T variant="caption" tone="secondary">Home state</T><T variant="label" style={styles.flex} numberOfLines={1}>{p.state ?? "No home state"}</T><Icon name="chevronRight" size={16} color={colors.textSecondary} />
            </PressScale>
            {problem ? <T testID="rpf-error" variant="callout" style={{ color: colors.ruby }}>{problem}</T> : null}
            {note ? <T testID="rpf-saved" variant="callout" style={{ color: note.ok ? colors.emerald : colors.ruby }}>{note.text}</T> : null}
            <GlossyCTA testID="rpf-save" label="Save karo" busy={busy} disabled={busy} onPress={() => void submit()} />
            {details.jee ? <PressScale testID="rpf-remove" accessibilityRole="button" onPress={() => void remove()} style={styles.link}><T variant="label" style={{ color: colors.ruby }}>Meri details hatao</T></PressScale> : null}
          </ScrollView>
        </GlassCard>
        {statePick ? <StatePicker value={p.state} onPick={(s) => { set({ state: s }); setStatePick(false); }} onClose={() => setStatePick(false)} /> : null}
      </View>
    </Modal>
  );
}

export const STATES = ["Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
  "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir", "Jharkhand", "Karnataka",
  "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Puducherry",
  "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal"];

function StatePicker({ value, onPick, onClose }: { value: string | null; onPick: (s: string | null) => void; onClose: () => void }) {
  const { colors } = useTheme();
  return (
    <View testID="rpf-state-picker" style={[StyleSheet.absoluteFill, styles.scrim, { backgroundColor: colors.dropShadow }]}>
      <Pressable style={StyleSheet.absoluteFill} onPress={onClose} accessibilityLabel="Close" />
      <GlassCard style={[styles.sheet, { backgroundColor: colors.surface, maxHeight: "70%" }]}>
        <T variant="headline">Home state</T>
        <ScrollView>
          {[null, ...STATES].map((s) => (
            <PressScale key={s ?? "none"} testID={`rpf-state-${s ?? "none"}`} accessibilityRole="button" onPress={() => onPick(s)} style={[styles.stateRow, { borderColor: colors.hairline }]}>
              <T variant="label" style={[styles.flex, { color: s === value ? colors.gold : colors.text }]}>{s ?? "No home state"}</T>
              {s === value ? <Icon name="check" size={16} color={colors.gold} /> : null}
            </PressScale>
          ))}
        </ScrollView>
      </GlassCard>
    </View>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, minWidth: 0 },
  gap: { gap: 10, paddingBottom: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 10 },
  bar: { flexDirection: "row", alignItems: "center", gap: 12, padding: 14, borderWidth: 1 },
  dot: { width: 36, height: 36, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  scrim: { flex: 1, justifyContent: "flex-end" },
  sheet: { margin: 10, padding: 18, gap: 10, maxWidth: 560, width: "100%", alignSelf: "center" },
  x: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  fields: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  field: { flexGrow: 1, flexBasis: 96, gap: 4 },
  input: { position: "relative", minHeight: 48, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, fontSize: 16 },
  chipRow: { flexGrow: 0 },
  chips: { gap: 8, alignItems: "center", paddingVertical: 4 },
  chip: { height: 36, flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, justifyContent: "center" },
  pick: { minHeight: 48, flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12 },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  stateRow: { minHeight: 44, flexDirection: "row", alignItems: "center", borderBottomWidth: StyleSheet.hairlineWidth },
});
