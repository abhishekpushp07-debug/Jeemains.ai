// JEE Main Rank World (REQ-535–540) with the Percentile chart (REQ-545–547) and the share card (REQ-550). The answer and
// inputs live in a module store, so switching tools or tabs and coming back keeps them.
import { useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";

import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyToggle } from "@/src/kit/controls";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { Category, CATEGORIES, CATEGORY_LABEL, ChartRow, Estimate, fmt, fmtPct, fmtRange, Level, LEVEL, rk } from "@/src/rank/api";
import { Chips, Field } from "@/src/rank/DetailsBar";
import { useRankDetails } from "@/src/rank/details";
import { RankShare } from "@/src/rank/RankShare";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type In = { marks: string; level: Level; category: Category; pwd: boolean };
const store: { input: In; result: Estimate | null; chart: boolean; at: number } = { input: { marks: "", level: "normal", category: "GEN", pwd: false }, result: null, chart: false, at: 0 };
const N_TEXT = "15,38,468";

export function RankWorld({ onColleges }: { onColleges: () => void }) {
  const { colors } = useTheme();
  const who = useWho();
  const { details } = useRankDetails();
  const [inp, setInp] = useState<In>(store.input);
  const [res, setRes] = useState<Estimate | null>(store.result);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [chart, setChart] = useState(store.chart);
  const [share, setShare] = useState(false);
  useEffect(() => { store.input = inp; store.result = res; store.chart = chart; }, [inp, res, chart]);
  useEffect(() => { // a newer save of Meri details prefills the tool (tool edits never write back)
    const j = details.jee;
    if (j && details.at > store.at) {
      store.at = details.at;
      setInp((v) => ({ ...v, marks: j.marks || v.marks, level: j.level, category: j.category, pwd: j.pwd }));
    }
  }, [details.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const predict = async (over?: Partial<In>) => {
    const q = { ...inp, ...over };
    setInp(q); setErr("");
    const m = q.marks.trim();
    if (!m) { setErr("Marks daalo."); return; }
    const n = Number(m);
    if (!Number.isInteger(n) || n < -75 || n > 300) { setErr("Marks −75 se 300 ke beech poore ank mein daalo."); return; }
    setBusy(true);
    try { setRes(await rk<Estimate>("/rank/estimate", who, { method: "POST", body: { marks: n, level: q.level, category: q.category, pwd: q.pwd } })); }
    catch (e) { setErr(e instanceof Error ? e.message : "Kuch gadbad hui."); } finally { setBusy(false); }
  };
  const fromChart = async (pct: number) => {
    setChart(false); setBusy(true); setErr("");
    try {
      const r = await rk<{ result: Estimate["result"]; candidates: number; notes: string[] }>("/rank/percentile", who, { method: "POST", body: { percentile: pct, category: inp.category, pwd: inp.pwd } });
      setRes({ exam: "jee", result: r.result, levels: [], candidates: r.candidates, notes: r.notes });
    } catch (e) { setErr(e instanceof Error ? e.message : "Kuch gadbad hui."); } finally { setBusy(false); }
  };
  const r = res?.result;
  return (
    <View testID="rank-world" style={styles.gap}>
      <GlassCard style={styles.card}>
        <T variant="eyebrow" style={{ color: colors.gold }}>RANK WORLD · JEE MAIN 2026</T>
        <Field testID="rw-marks" label="Your marks" hint="e.g. 180" len={4} value={inp.marks} error={!!err} onChange={(v) => { setInp({ ...inp, marks: v }); setErr(""); }} />
        <T variant="caption" tone="secondary">Paper</T>
        <Chips testID="rw-level" value={inp.level} onChange={(v: Level) => setInp({ ...inp, level: v })} items={(["tough", "normal", "easy"] as Level[]).map((k) => ({ key: k, label: LEVEL[k].label }))} />
        <Chips testID="rw-cat" value={inp.category} onChange={(v) => setInp({ ...inp, category: v })} items={CATEGORIES.map((c) => ({ key: c, label: CATEGORY_LABEL[c] }))} />
        <View style={styles.row}><T variant="label" style={styles.flex}>PwD</T><GlossyToggle testID="rw-pwd" label="PwD" value={inp.pwd} onChange={(v) => setInp({ ...inp, pwd: v })} /></View>
        {err ? <T testID="rw-error" variant="callout" style={{ color: colors.ruby }}>{err}</T> : null}
        <GlossyCTA testID="rw-predict" label="Predict rank" icon="target" busy={busy} disabled={busy} onPress={() => void predict()} />
        <PressScale testID="rw-chart-open" accessibilityRole="button" onPress={() => setChart(!chart)} style={styles.link}>
          <T variant="label" style={{ color: colors.sapphire }}>{chart ? "Chart band karo" : "Percentile chart"}</T>
        </PressScale>
      </GlassCard>
      {chart ? <PercentileChart category={inp.category} pwd={inp.pwd} onCategory={(c) => setInp({ ...inp, category: c })} onPick={(p) => void fromChart(p)} /> : null}
      {busy && !r ? <Skeleton rows={2} height={120} testID="rw-loading" /> : null}
      {r ? (
        <Animated.View entering={FadeInDown.duration(220)} style={styles.gap}>
          <MetalCard testID="rw-card">
            <T variant="eyebrow" style={{ color: colors.gold, letterSpacing: 2 }}>JEE MAIN 2026</T>
            <T variant="caption" tone="secondary" style={styles.top}>EXPECTED PERCENTILE</T>
            <T testID="rw-percentile" variant="display" style={styles.num}>{fmtPct(r.percentile)}</T>
            <T variant="caption" tone="secondary" style={styles.top}>RANK (CRL)</T>
            <T testID="rw-crl" variant="title" style={[styles.num, { color: colors.gold }]}>{fmtRange(r.crl)}</T>
            {r.cat_rank ? <T testID="rw-cat-rank" variant="label">{`${r.cat_rank.label}: ${fmtRange(r.cat_rank.range)}`}</T> : null}
            {r.pwd_rank ? <T testID="rw-pwd-rank" variant="label">{`${r.pwd_rank.label}: ${fmtRange(r.pwd_rank.range)}`}</T> : null}
            <View style={[styles.rule, { backgroundColor: colors.hairline }]} />
            <T variant="caption" tone="tertiary">YOUR SCORE</T>
            <T testID="rw-summary" variant="label" numberOfLines={2} style={styles.center}>{r.summary}</T>
            <T testID="rw-of" variant="caption" tone="secondary">{`№ ${fmt(Math.round((r.crl[0] + r.crl[1]) / 2))} of ${N_TEXT}`}</T>
            <T variant="caption" tone="tertiary" style={styles.center}>Ye 2026 ke data par andaaza hai, guarantee nahi.</T>
          </MetalCard>
          <View style={styles.row}>
            <View style={styles.flex}><GlossyCTA testID="rw-colleges" label="Is score se colleges dekho" onPress={onColleges} /></View>
            <PressScale testID="rw-share" accessibilityRole="button" accessibilityLabel="Share" onPress={() => setShare(true)} style={[styles.shareBtn, { borderColor: colors.emerald }]}>
              <Icon name="share" size={20} color={colors.emerald} />
            </PressScale>
          </View>
          {res && res.levels.length ? (
            <GlassCard testID="rw-levels" style={styles.card}>
              <T variant="label">Paper type ke hisaab se</T>
              {res.levels.map((l) => (
                <PressScale key={l.level} testID={`rw-level-row-${l.level}`} accessibilityRole="button" onPress={() => void predict({ level: l.level })}
                  style={[styles.levelRow, { borderColor: l.level === inp.level ? colors.gold : colors.hairline, backgroundColor: l.level === inp.level ? colors.goldFill : undefined }]}>
                  <View style={styles.row}>
                    <T variant="label" numberOfLines={1}>{`${LEVEL[l.level].label} paper`}</T>
                    {l.level === inp.level ? <T variant="caption" numberOfLines={1} style={{ color: colors.gold }}>· aapka paper</T> : null}
                  </View>
                  <View style={styles.row}>
                    <View style={styles.flex}><T variant="label" style={styles.num} numberOfLines={1}>{fmtPct(l.percentile)}</T><T variant="caption" tone="tertiary">percentile</T></View>
                    <View style={[styles.flex, styles.right]}><T variant="label" style={styles.num} numberOfLines={1}>{fmtRange(l.crl)}</T><T variant="caption" tone="tertiary">rank (CRL)</T></View>
                  </View>
                </PressScale>
              ))}
              {r.spread ? <T testID="rw-spread" variant="caption" tone="secondary">{r.spread}</T> : null}
            </GlassCard>
          ) : null}
          <View testID="rw-notes" style={styles.notes}>
            {[...(r.from_marks ? ["Sirf marks se ye range estimate ka beech ka hissa hai, guarantee nahi."] : []), ...(res?.notes ?? [])].map((n) => (
              <View key={n} style={styles.row}><Icon name="sparkle" size={12} color={colors.textTertiary} /><T variant="caption" tone="tertiary" style={styles.flex}>{n}</T></View>
            ))}
          </View>
          <RankShare open={share} onClose={() => setShare(false)} est={res} />
        </Animated.View>
      ) : null}
    </View>
  );
}

/** The premium rank card: a brushed-metal glass slab with a gold rim and a soft sheen (after the reference MetalCard). */
export function MetalCard({ children, testID }: { children: React.ReactNode; testID?: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={[styles.metal, { borderColor: colors.gold, backgroundColor: colors.surface, boxShadow: `0 10px 30px ${colors.dropShadow}` }]}>
      <View pointerEvents="none" style={[styles.sheen, { backgroundColor: colors.goldFill }]} />
      <View pointerEvents="none" style={[styles.inner, { borderColor: colors.hairline }]} />
      {children}
    </View>
  );
}

function PercentileChart({ category, pwd, onCategory, onPick }: { category: Category; pwd: boolean; onCategory: (c: Category) => void; onPick: (p: number) => void }) {
  const { colors } = useTheme();
  const [rows, setRows] = useState<ChartRow[] | null>(null);
  const who = useWho();
  const ask = useRef(0);
  useEffect(() => {
    const n = ++ask.current;
    setRows(null);
    void rk<{ items: ChartRow[] }>(`/rank/chart?category=${encodeURIComponent(category)}&pwd=${pwd}`, who).then((x) => { if (n === ask.current) setRows(x.items); }).catch(() => setRows([]));
  }, [category, pwd]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <GlassCard testID="rw-chart" style={styles.card}>
      <T variant="label">Percentile chart</T>
      <Chips testID="rw-chart-cat" value={category} onChange={onCategory} items={CATEGORIES.map((c) => ({ key: c, label: CATEGORY_LABEL[c] }))} />
      <View style={[styles.chartHead, { borderColor: colors.hairline }]}>
        <T variant="caption" tone="tertiary" style={styles.c1}>PERCENTILE</T><T variant="caption" tone="tertiary" style={styles.c2}>~ RANK</T><T variant="caption" tone="tertiary" style={styles.c3}>~ MARKS*</T>
      </View>
      {!rows ? <Skeleton rows={6} height={36} testID="rw-chart-loading" /> : rows.map((x) => (
        <PressScale key={x.pct} testID={`rw-chart-row-${x.pct.toFixed(1)}`} accessibilityRole="button" onPress={() => onPick(x.pct)} style={[styles.chartRow, { borderColor: colors.hairline }]}>
          <T variant="label" style={[styles.c1, styles.num]}>{x.pct.toFixed(1)}</T>
          <T variant="label" style={[styles.c2, styles.num, { color: colors.gold }]}>{fmt(x.rank)}</T>
          <T variant="label" tone="secondary" style={[styles.c3, styles.num]}>{String(x.marks)}</T>
        </PressScale>
      ))}
      <T variant="caption" tone="tertiary">*Normal paper mein lagbhag marks. Seats: General list se shuru, bina home state, gender-neutral.</T>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  gap: { gap: 10 },
  flex: { flex: 1, minWidth: 0 },
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 10 },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  metal: { borderWidth: 1, borderRadius: 26, padding: 20, alignItems: "center", gap: 4, overflow: "hidden" },
  sheen: { position: "absolute", top: -60, left: -40, width: "70%", height: 160, borderRadius: 120, transform: [{ rotate: "-18deg" }] },
  inner: { position: "absolute", top: 6, left: 6, right: 6, bottom: 6, borderRadius: 21, borderWidth: 1 },
  top: { marginTop: 8, letterSpacing: 1.5 },
  num: { fontVariant: ["tabular-nums"] },
  center: { textAlign: "center" },
  rule: { height: 1, alignSelf: "stretch", marginVertical: 8 },
  shareBtn: { width: 52, height: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  levelRow: { gap: 4, minHeight: 56, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, paddingVertical: 8 },
  right: { alignItems: "flex-end" },
  notes: { gap: 6, paddingHorizontal: 4 },
  chartHead: { flexDirection: "row", borderBottomWidth: 1, paddingVertical: 6 },
  chartRow: { flexDirection: "row", alignItems: "center", minHeight: 40, borderBottomWidth: StyleSheet.hairlineWidth },
  c1: { flex: 1 }, c2: { flex: 1.2, textAlign: "right" }, c3: { flex: 1, textAlign: "right" },
});
