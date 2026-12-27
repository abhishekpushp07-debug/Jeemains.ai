// Rank World (Rank tab, first tile): the reference app's RankPredictor look (dark form, metal Rank Card, paper-type rows, notes) and its
// "My marks / Percentile chart" switch, wired to Wit Cards' Phase 22 maths (/api/rank/estimate, /percentile, /chart).
// Phase 27: JEE Main only (the other exams stay hidden until Phase 30). The answer and inputs live in a module store, so
// switching tools or tabs and coming back keeps them.
import React, { useEffect, useRef, useState } from "react";
import { ActivityIndicator, StyleSheet, TextInput, useWindowDimensions, View } from "react-native";
import Animated, { FadeIn, useReducedMotion } from "react-native-reanimated";
import { ErrorBox, Press, T } from "@/src/jl/components/ui";
import { Glyph } from "@/src/jl/components/Glyph";
import { Pill } from "@/src/jl/components/design";
import { rankColors as colors, fonts, noOutline, space } from "@/src/jl/theme";
import { useWho } from "@/src/duel/api";
import { Category, ChartRow, Estimate, fmt, fmtPct, fmtRange, Level, rk } from "@/src/rank/api";
import { useRankDetails } from "@/src/rank/details";
import { CATEGORY_LABEL, LEVEL, SERIF } from "./tones";
import { Strip, Summary, Switch, Tag, Toggle } from "./controls";
import { CardButtons, Eyebrow, Hairline, MetalCard, Serial, SerifBig, SilverCaps, Small } from "./MetalCard";
import { FormButton, useField } from "./accent";
import { RankShare } from "./RankShare";
import { RankWorldComedk } from "./RankWorldComedk";
import { isX, X_ITEMS, XExam } from "./xApi";
import { XRank } from "./XTools";

// Phase 30: the reference Rank predictor's exam switch (JEE Main, COMEDK, JEE Adv, WBJEE); JEE Main below is unchanged.
type WorldExam = "jee" | "comedk" | XExam;
let worldExam: WorldExam = "jee";

const LEVELS: Level[] = ["tough", "normal", "easy"];
const CATS: Category[] = ["GEN", "EWS", "OBC-NCL", "SC", "ST"];
type Form = { marks: string; level: Level; category: Category; pwd: boolean };
type Query = { kind: "marks"; marks: number; level: Level; category: Category; pwd: boolean } | { kind: "pct"; pct: number; category: Category; pwd: boolean };
const store: { form: Form; query: Query | null; result: Estimate | null; mode: "marks" | "chart"; open: boolean; at: number } =
  { form: { marks: "", level: "normal", category: "GEN", pwd: false }, query: null, result: null, mode: "marks", open: true, at: 0 };

function toQuery(f: Form): Query | string {
  const raw = f.marks.trim();
  const n = Number(raw);
  if (!raw) return "Marks daalo.";
  if (!Number.isInteger(n) || n < -75 || n > 300) return "Marks −75 se 300 ke beech poore ank mein daalo.";
  return { kind: "marks", marks: n, level: f.level, category: f.category, pwd: f.pwd };
}

const summaryOf = (q: Query) => q.kind === "marks"
  ? [`${q.marks} / 300 marks`, `${LEVEL[q.level].label} paper`, CATEGORY_LABEL[q.category], q.pwd ? "PwD" : null, "JEE Main 2026"].filter(Boolean).join(" · ")
  : [`${q.pct} percentile`, CATEGORY_LABEL[q.category], q.pwd ? "PwD" : null, "JEE Main 2026"].filter(Boolean).join(" · ");

/** What "Is score se colleges dekho" hands to COLLEGE WORLD (Phase 28, REQ-723): the score shown on the card. */
export type Handover = { marks?: number; percentile?: number; level?: Level; category: Category; pwd: boolean };

export function RankWorld({ onColleges, onScore, onExam }: { onColleges: (h: Handover) => void; onScore?: (marks: number, at: number) => void;
  onExam?: (exam: "comedk" | XExam, marks?: number) => void }) {
  const [exam, setExamNow] = useState<WorldExam>(worldExam);
  const setExam = (e: WorldExam) => { worldExam = e; setExamNow(e); };
  return <View testID="rank-world" style={{ gap: space.lg }}>
    <Switch prefix="rw-exam" value={exam} onChange={setExam} items={[{ key: "jee", label: "JEE Main" }, { key: "comedk", label: "COMEDK" }, ...X_ITEMS]} />
    {isX(exam) ? <XRank exam={exam} onColleges={e => onExam?.(e)} />
      : exam === "comedk" ? <RankWorldComedk onColleges={m => onExam?.("comedk", m)} />
      : <JeeWorld onColleges={onColleges} onScore={onScore} />}
  </View>;
}

function JeeWorld({ onColleges, onScore }: { onColleges: (h: Handover) => void; onScore?: (marks: number, at: number) => void }) {
  const who = useWho();
  const { details } = useRankDetails();
  const [form, setForm] = useState<Form>(store.form);
  const [query, setQuery] = useState<Query | null>(store.query);
  const [res, setRes] = useState<Estimate | null>(store.result);
  const [mode, setMode] = useState(store.mode);
  const [open, setOpen] = useState(store.open);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [share, setShare] = useState(false);
  const [tries, setTries] = useState(0);
  const field = useField();
  useEffect(() => { Object.assign(store, { form, query, result: res, mode, open }); }, [form, query, res, mode, open]);
  useEffect(() => { // a newer save of Meri details fills the form (the tool's own edits never write back)
    const j = details.jee;
    if (j && details.at > store.at) {
      store.at = details.at;
      setForm(f => ({ ...f, marks: j.marks || f.marks, level: j.level, category: j.category, pwd: j.pwd }));
      setOpen(true);
    }
  }, [details.at]); // eslint-disable-line react-hooks/exhaustive-deps
  const ask = useRef(0);
  useEffect(() => {
    if (!query) return;
    const mine = ++ask.current;
    setBusy(true); setError(null);
    const req = query.kind === "marks"
      ? rk<Estimate>("/rank/estimate", who, { method: "POST", body: { marks: query.marks, level: query.level, category: query.category, pwd: query.pwd } })
      : rk<Omit<Estimate, "levels" | "exam">>("/rank/percentile", who, { method: "POST", body: { percentile: query.pct, category: query.category, pwd: query.pwd } })
        .then(r => ({ exam: "jee" as const, levels: [], ...r }));
    req.then(d => { if (mine === ask.current) setRes(d); }).catch(e => { if (mine === ask.current) setError(e instanceof Error ? e.message : "Kuch gadbad hui."); })
      .finally(() => { if (mine === ask.current) setBusy(false); });
  }, [query, tries]); // eslint-disable-line react-hooks/exhaustive-deps

  const patch = (p: Partial<Form>) => { setForm(f => ({ ...f, ...p })); setProblem(null); };
  const run = (f: Form) => {
    const q = toQuery(f);
    if (typeof q === "string") { setProblem(q); return; }
    setProblem(null); setRes(null); setQuery(q); setOpen(false);
    if (q.kind === "marks") onScore?.(q.marks, Date.now()); // Phase 29 follow-up: Rank World marks are the Dream score too
  };
  const pickLevel = (level: Level) => { const f = { ...form, level }; setForm(f); run(f); };
  const fromChart = (pct: number, category: Category) => {
    setForm(f => ({ ...f, category })); setMode("marks"); setRes(null);
    setQuery({ kind: "pct", pct, category, pwd: form.pwd }); setOpen(false);
  };
  const shown = res && query ? res : null;

  return <View testID="rank-world-jee" style={{ gap: space.lg }}>
    <Switch prefix="rw-mode" value={mode} onChange={setMode} items={[{ key: "marks", label: "My marks" }, { key: "chart", label: "Percentile chart" }]} />
    {mode === "chart" ? <PercentileChart category={form.category} pwd={form.pwd} onPick={fromChart} /> : <>
      {open || !query ? <Strip form title="Your marks" testID="rw-input">
        <View style={{ gap: 4 }}>
          <T w="semibold" size={12} color={colors.muted}>Marks (out of 300)</T>
          <TextInput allowFontScaling={false} testID="rw-marks" value={form.marks} keyboardType="numbers-and-punctuation"
            onChangeText={v => patch({ marks: v.replace(/[^0-9-]/g, "").slice(0, 4) })}
            placeholder="e.g. 180" placeholderTextColor={colors.custom_dim} style={[styles.input, field.style]} keyboardAppearance="dark"
            selectionColor={field.selectionColor} returnKeyType="done" maxLength={4} accessibilityLabel="Marks out of 300" onSubmitEditing={() => run(form)} />
        </View>
        <View style={styles.row}>
          <T w="semibold" size={12} color={colors.muted} style={styles.rowLabel}>Paper</T>
          {LEVELS.map(l => <Toggle key={l} testID={`rw-level-${l}`} label={LEVEL[l].label} on={form.level === l} ink={LEVEL[l].ink} soft={LEVEL[l].soft} onPress={() => patch({ level: l })} />)}
        </View>
        <T size={11.5} color={colors.custom_dim}>Paper type = aapki shift ka paper kaisa tha (pata na ho to Normal rakho).</T>
        <View style={styles.wrap}>
          {CATS.map(c => <Toggle key={c} testID={`rw-cat-${c}`} label={CATEGORY_LABEL[c]} on={form.category === c} onPress={() => patch({ category: c })} />)}
          <Toggle testID="rw-pwd" label="PwD" on={form.pwd} onPress={() => patch({ pwd: !form.pwd })} />
        </View>
        {problem ? <T testID="rw-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
        <FormButton testID="rw-predict" label="Predict rank" busy={busy && !shown} onPress={() => run(form)} />
      </Strip> : <Summary testID="rw-input-collapsed" text={summaryOf(query)} onEdit={() => setOpen(true)} />}
      <ErrorBox error={error ?? undefined} retry={() => setTries(t => t + 1)} testID="rw-net-error" />
      {busy && !shown && query && !open ? <ActivityIndicator testID="rw-loading" color={colors.muted} /> : null}
      {shown && query ? <JeeCard data={shown} level={query.kind === "marks" ? query.level : null} onLevel={pickLevel} busy={busy}
        onColleges={() => onColleges(query.kind === "marks" ? { marks: query.marks, level: query.level, category: query.category, pwd: query.pwd }
          : { percentile: query.pct, category: query.category, pwd: query.pwd })} onShare={() => setShare(true)} /> : null}
    </>}
    <RankShare open={share} onClose={() => setShare(false)} est={shown} />
  </View>;
}

function JeeCard({ data, level, onLevel, busy, onColleges, onShare }: { data: Estimate; level: Level | null; onLevel: (l: Level) => void; busy: boolean; onColleges: () => void; onShare: () => void }) {
  const reduced = useReducedMotion();
  const narrow = useWindowDimensions().width < 360;
  const r = data.result;
  const notes = [r.spread, r.from_marks ? "Sirf marks se ye range estimate ka beech ka hissa hai, guarantee nahi." : null, ...data.notes].filter((n): n is string => !!n);
  return <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} style={{ gap: space.md }}>
    <MetalCard testID="rw-card" badge="JEE MAIN 2026" foot={<>
      <View style={{ flexGrow: 1, flexShrink: 1, gap: 3 }}>
        <Eyebrow>YOUR SCORE</Eyebrow>
        <SilverCaps testID="rw-summary">{r.summary}</SilverCaps>
      </View>
      <Serial testID="rw-of" value={fmt((r.crl[0] + r.crl[1]) / 2)} of={fmt(data.candidates)} />
    </>}>
      <View style={{ gap: 2 }}>
        <Eyebrow>EXPECTED PERCENTILE</Eyebrow>
        <SerifBig testID="rw-percentile">{fmtPct(r.percentile)}</SerifBig>
      </View>
      <Hairline testID="rw-crl" label={`RANK (CRL)  ${fmtRange(r.crl)}`} />
      {r.cat_rank || r.pwd_rank ? <View style={styles.smalls}>
        {r.cat_rank ? <Small testID="rw-cat-rank" label={r.cat_rank.label} value={fmtRange(r.cat_rank.range)} /> : null}
        {r.pwd_rank ? <Small testID="rw-pwd-rank" label={r.pwd_rank.label} value={fmtRange(r.pwd_rank.range)} /> : null}
      </View> : null}
    </MetalCard>
    <View testID="rw-under-card" style={{ gap: space.sm }}>
      <Pill testID="rw-colleges" size="lg" label="Is score se colleges dekho" iconRight="arrow-right" onPress={onColleges}
        bg={colors.custom_cardRaised} ink={colors.onSurface} style={styles.outline} />
      <CardButtons prefix="rw" onShare={async () => onShare()} />
    </View>
    {data.levels.length ? <Strip title="Paper type ke hisaab se" testID="rw-levels" right={busy ? <T size={12} color={colors.muted}>…</T> : undefined}>
      {data.levels.map(l => {
        const on = l.level === level;
        return <Press key={l.level} testID={`rw-level-row-${l.level}`} onPress={() => onLevel(l.level)} accessibilityState={{ selected: on }}
          accessibilityLabel={`${LEVEL[l.level].label} paper: ${fmtPct(l.percentile)} percentile, rank ${fmtRange(l.crl)}`} scaleTo={0.99} style={[styles.level, on && styles.levelOn]}>
          {on ? <View style={styles.levelBar} /> : null}
          <View style={styles.levelHead}>
            <Tag label={LEVEL[l.level].label} ink={LEVEL[l.level].ink} soft={LEVEL[l.level].soft} />
            {on ? <T size={11} w="semibold" color={colors.custom_rankBloodInk}>aapka paper</T> : null}
          </View>
          <View style={styles.levelVals}>
            <View style={{ flex: 1, gap: 2 }}>
              <T color={on ? colors.custom_rankSilver : colors.onSurface} style={[styles.serif, narrow && styles.serifNarrow]}>{fmtPct(l.percentile)}</T>
              <T size={11} color={colors.muted}>percentile</T>
            </View>
            <View style={{ flex: 1, gap: 2, alignItems: "flex-end" }}>
              <T color={on ? colors.custom_rankSilver : colors.onSurface} style={[styles.serif, narrow && styles.serifNarrow]}>{fmtRange(l.crl)}</T>
              <T size={11} color={colors.muted}>rank (CRL)</T>
            </View>
          </View>
        </Press>;
      })}
      <T size={11.5} color={colors.custom_dim}>Same marks par shift ka paper tough tha to percentile zyada aata hai. Kisi bhi row par tap karo, card us paper ke hisaab se badal jayega.</T>
    </Strip> : null}
    <View testID="rw-notes" style={{ gap: 4 }}>
      {notes.map(n => <T key={n} testID={n === r.spread ? "rw-spread" : undefined} size={12.5} color={colors.custom_softText}>{n}</T>)}
    </View>
  </Animated.View>;
}

/** the reference app's Percentile chart look (99.9 to 80, ~rank, ~marks); a tap opens Rank World for that percentile (Phase 22 rule). */
function PercentileChart({ category: start, pwd, onPick }: { category: Category; pwd: boolean; onPick: (pct: number, category: Category) => void }) {
  const who = useWho();
  const [category, setCategory] = useState<Category>(start);
  const [rows, setRows] = useState<ChartRow[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  const ask = useRef(0);
  useEffect(() => {
    const n = ++ask.current;
    setRows(null); setError(null);
    rk<{ items: ChartRow[] }>(`/rank/chart?category=${encodeURIComponent(category)}&pwd=${pwd}`, who)
      .then(x => { if (n === ask.current) setRows(x.items); }).catch(e => { if (n === ask.current) setError(e instanceof Error ? e.message : "Kuch gadbad hui."); });
  }, [category, pwd, tries]); // eslint-disable-line react-hooks/exhaustive-deps
  return <Strip title="Percentile chart" testID="rw-chart">
    <View style={styles.wrap}>
      {CATS.map(c => <Toggle key={c} testID={`rw-chart-cat-${c}`} label={CATEGORY_LABEL[c]} on={category === c} onPress={() => setCategory(c)} />)}
    </View>
    <View style={styles.head}>
      <T w="bold" size={11} color={colors.custom_eyebrow} style={styles.pct}>PERCENTILE</T>
      <T w="bold" size={11} color={colors.custom_eyebrow} style={styles.rank}>~ RANK</T>
      <T w="bold" size={11} color={colors.custom_eyebrow} style={styles.marks}>~ MARKS*</T>
    </View>
    <ErrorBox error={error ?? undefined} retry={() => setTries(t => t + 1)} testID="rw-chart-error" />
    {!rows && !error ? <ActivityIndicator testID="rw-chart-loading" color={colors.muted} style={{ paddingVertical: space.md }} /> : null}
    {rows?.map(l => <Press key={l.pct} testID={`rw-chart-row-${l.pct.toFixed(1)}`} onPress={() => onPick(l.pct, category)} scaleTo={0.99} style={styles.chartRow}
      accessibilityLabel={`${l.pct.toFixed(1)} percentile: rank about ${fmt(l.rank)}, marks about ${l.marks}. Rank World mein dekho`}>
      <T w="bold" size={14.5} style={styles.pct}>{l.pct.toFixed(1)}</T>
      <T size={14} style={styles.rank}>{fmt(l.rank)}</T>
      <T size={14} color={colors.custom_softText} style={styles.marks}>{String(l.marks)}</T>
      <Glyph name="chevron-right" size={16} color={colors.custom_dim} />
    </Press>)}
    <T size={11.5} color={colors.muted}>*Normal paper mein lagbhag marks. Seats: General list se shuru, bina home state, gender-neutral.</T>
  </Strip>;
}

const styles = StyleSheet.create({
  input: { height: 52, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_cardRaised, paddingHorizontal: space.md, fontFamily: fonts.bold, fontSize: 18, color: colors.onSurface, ...noOutline },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm, flexWrap: "wrap" },
  rowLabel: { width: 44 },
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  outline: { borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  smalls: { flexDirection: "row", flexWrap: "wrap", gap: space.md },
  level: { gap: space.sm, paddingVertical: space.md, paddingHorizontal: space.md, borderRadius: 14, overflow: "hidden" },
  levelOn: { backgroundColor: colors.custom_rankBloodSoft },
  levelBar: { position: "absolute", left: 0, top: 10, bottom: 10, width: 2, borderRadius: 1, backgroundColor: colors.custom_rankBlood },
  levelHead: { flexDirection: "row", alignItems: "center", gap: space.sm },
  levelVals: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
  serif: { fontFamily: SERIF, fontSize: 16, lineHeight: 21 },
  serifNarrow: { fontSize: 14.5, lineHeight: 19 },
  head: { flexDirection: "row", alignItems: "center", paddingRight: 20 },
  chartRow: { flexDirection: "row", alignItems: "center", minHeight: 46, borderBottomWidth: 1, borderBottomColor: colors.custom_barLine },
  pct: { flex: 1.1 },
  rank: { flex: 1.2 },
  marks: { flex: 0.9 },
});
