// NEET Rank World (NEET's Rank tab, first tile): JEE's Rank World (src/rank/RankPredictor.tsx) for NEET. Marks, a rank or
// a percentile in; the expected All India Rank (or the marks a rank needs) out, on the pearl Rank Card, worked out from
// NTA's own numbers for 2026, 2025 and 2024 (backend/wc_rank_estimate.py). Every year side by side under the card, as JEE
// shows its paper types; tapping one puts that year on the card. Then "Is score se colleges dekho" and WhatsApp.
import React, { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Linking, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { FadeIn, useReducedMotion } from "react-native-reanimated";
import { ErrorBox, Press, T } from "@/src/components/ui";
import { Pill } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { rankColors as colors, space } from "@/src/theme";
import { storage } from "@/src/utils/storage";
import { fmt } from "@/src/rank/api";
import { SERIF } from "@/src/rank/tones";
import { NumberField, Strip, Summary, Switch, Tag, Toggle } from "@/src/rank/controls";
import { CardButtons, CardNotes } from "@/src/rank/MetalCard";
import { FormButton } from "@/src/rank/accent";
import { shareCard } from "@/src/shareCard";
import { useShareLink } from "@/src/mission/stats";
import { NeetCategory, NeetEstimate, neetEstimate, NeetMode, NeetQuery, NeetSource, NeetYear, pctText, spanText } from "./api";
import { PBig, PCaps, PearlCard, PEyebrow, PRule, PSerial, PSmall } from "./PearlCard";
import { shareNeet } from "./share";
import { Official } from "./Official";

const CATS: NeetCategory[] = ["UR/EWS", "OBC", "SC", "ST"];
const CAT_LABEL: Record<NeetCategory, string> = { "UR/EWS": "General / EWS", OBC: "OBC", SC: "SC", ST: "ST" };
const CAT_ID: Record<NeetCategory, string> = { "UR/EWS": "ur", OBC: "obc", SC: "sc", ST: "st" };
const MODES: { key: NeetMode; label: string }[] = [{ key: "marks", label: "Marks" }, { key: "rank", label: "Rank" }, { key: "percentile", label: "Percentile" }];
const TITLE: Record<NeetMode, string> = { marks: "Marks se rank", rank: "Rank ke liye marks", percentile: "Percentile se rank" };
type Form = { mode: NeetMode; marks: string; rank: string; pct: string; category: NeetCategory; pwbd: boolean };
const DEFAULT: Form = { mode: "marks", marks: "", rank: "", pct: "", category: "UR/EWS", pwbd: false };
const SAVED = "wc.neet.rank.world";

function toQuery(f: Form): NeetQuery | string {
  const raw = (f.mode === "marks" ? f.marks : f.mode === "rank" ? f.rank : f.pct).trim();
  if (!raw) return f.mode === "marks" ? "Marks daalo." : f.mode === "rank" ? "Rank daalo." : "Percentile daalo.";
  const v = Number(raw);
  if (f.mode === "marks" && (!Number.isInteger(v) || v < -180 || v > 720)) return "Marks −180 se 720 ke beech poore ank mein daalo.";
  if (f.mode === "rank" && (!Number.isInteger(v) || v < 1 || v > 2500000)) return "Rank 1 se 25,00,000 ke beech poore ank mein daalo.";
  if (f.mode === "percentile" && (!Number.isFinite(v) || v < 0 || v > 100)) return "Percentile 0 se 100 ke beech daalo.";
  return { mode: f.mode, value: v, category: f.category, pwbd: f.pwbd };
}

// The exam is on the card's badge, so the bar keeps to the score itself (it fits a small phone).
const summaryOf = (q: NeetQuery) => q.mode === "marks"
  ? [`${q.value} / 720 marks`, CAT_LABEL[q.category], q.pwbd ? "PwBD" : null].filter(Boolean).join(" · ")
  : q.mode === "rank" ? `All India Rank ${fmt(q.value)}` : `${q.value} percentile`;

const same = (d: NeetEstimate, q: NeetQuery) => d.mode === q.mode && d.value === q.value && d.category === q.category && d.pwbd === q.pwbd;

export function RankWorld({ onColleges }: { onColleges: () => void }) {
  const [form, setForm] = useState<Form>(DEFAULT);
  const [open, setOpen] = useState(true);
  // One question, answer and chosen year per mode, so switching Marks / Rank / Percentile never shows another's card.
  const [queries, setQueries] = useState<Partial<Record<NeetMode, NeetQuery>>>({});
  const [results, setResults] = useState<Partial<Record<NeetMode, NeetEstimate>>>({});
  const [years, setYears] = useState<Partial<Record<NeetMode, number>>>({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  const query = queries[form.mode] ?? null;

  useEffect(() => {
    storage.getItem<string | null>(SAVED, null).then(raw => {
      if (raw) try { setForm({ ...DEFAULT, ...JSON.parse(raw) }); } catch { /* keep defaults */ }
    });
  }, []);
  useEffect(() => {
    if (!query) return;
    let live = true;
    setBusy(true); setError(null);
    neetEstimate(query).then(d => { if (live) setResults(r => ({ ...r, [query.mode]: d })); })
      .catch(e => { if (live) setError(e instanceof TypeError ? "Internet nahi mila. Retry dabao." : e.message); })
      .finally(() => { if (live) setBusy(false); });
    return () => { live = false; setBusy(false); };
  }, [query, tries]);

  const patch = (p: Partial<Form>) => { setForm(f => ({ ...f, ...p })); setProblem(null); };
  const run = (f: Form) => {
    const q = toQuery(f);
    if (typeof q === "string") { setProblem(q); return; }
    setProblem(null);
    storage.setItem(SAVED, JSON.stringify(f));
    setQueries(m => ({ ...m, [q.mode]: q })); setYears(y => ({ ...y, [q.mode]: undefined })); setOpen(false);
  };
  const switchMode = (mode: NeetMode) => { patch({ mode }); setOpen(!queries[mode]); setError(null); };
  const found = results[form.mode];
  const shown = found && query && same(found, query) ? found : null;
  const year = years[form.mode] ?? shown?.years.find(y => y.ok)?.year;
  const submit = () => run(form);

  return <>
    <Switch prefix="nr-mode" value={form.mode} onChange={switchMode} items={MODES} />
    {open || !query ? <Strip form title={TITLE[form.mode]} testID="nr-input">
      {/* In a row, as on JEE's forms: the field's 130-point base is its width, not its height. */}
      <View style={st.wrap}>{form.mode === "marks" ? <NumberField label="Marks (out of 720)" value={form.marks} onChange={v => patch({ marks: v })} placeholder="e.g. 550" testID="nr-marks-input" max={4} signed onSubmit={submit} />
        : form.mode === "rank" ? <NumberField label="All India Rank" value={form.rank} onChange={v => patch({ rank: v })} placeholder="e.g. 25000" testID="nr-rank-input" max={7} onSubmit={submit} />
        : <NumberField label="Percentile" value={form.pct} onChange={v => patch({ pct: v })} placeholder="e.g. 98.5" testID="nr-pct-input" max={11} decimal onSubmit={submit} />}</View>
      {form.mode === "marks" ? <>
        <View style={st.wrap}>
          {CATS.map(c => <Toggle key={c} testID={`nr-cat-${CAT_ID[c]}`} label={CAT_LABEL[c]} on={form.category === c} onPress={() => patch({ category: c })} />)}
          <Toggle testID="nr-pwbd" label="PwBD" on={form.pwbd} onPress={() => patch({ pwbd: !form.pwbd })} />
        </View>
        <T size={11.5} color={colors.custom_dim}>Category se qualifying marks badalte hain; All India Rank sabki ek hi list hai.</T>
      </> : <T size={11.5} color={colors.custom_dim}>{form.mode === "rank"
        ? "Pichhle saalon mein is rank tak pahunchne ke liye kitne marks lage."
        : "NTA ka percentile = kitne % candidates ke marks aapse kam the."}</T>}
      {problem ? <T testID="nr-input-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="nr-show" label={form.mode === "rank" ? "Marks dekho" : "Predict rank"} busy={busy && !shown} onPress={submit} />
    </Strip> : <Summary testID="nr-input-collapsed" text={summaryOf(query)} onEdit={() => setOpen(true)} />}
    <ErrorBox error={error ?? undefined} retry={() => setTries(t => t + 1)} testID="nr-error" />
    {busy && !shown && !open ? <View testID="nr-loading" style={st.loading}>
      <ActivityIndicator color={colors.brandText} />
      <T size={12.5} color={colors.muted}>NTA ke numbers se nikal rahe hain…</T>
    </View> : null}
    {shown ? <Result data={shown} year={year} onYear={y => setYears(m => ({ ...m, [form.mode]: y }))} onColleges={onColleges} /> : null}
    <Official />
  </>;
}

function Result({ data, year, onYear, onColleges }: { data: NeetEstimate; year?: number; onYear: (y: number) => void; onColleges: () => void }) {
  const reduced = useReducedMotion();
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const link = useShareLink();
  const y = data.years.find(x => x.year === year && x.ok);
  return <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} style={{ gap: space.md }}>
    {y ? <>
      <NeetCard data={data} y={y} cardRef={card} />
      <View testID="nr-under-card" style={{ gap: space.sm }}>
        <Pill testID="nr-colleges" size="lg" label="Is score se colleges dekho" iconRight="arrow-right" onPress={onColleges}
          bg={colors.custom_cardRaised} ink={colors.onSurface} style={st.outline} />
        <CardButtons prefix="nr" onShare={() => shareCard(card, shareNeet(data, y, link))} />
      </View>
    </> : null}
    <YearRows data={data} year={y?.year} onYear={onYear} />
    <CardNotes notes={[data.note, data.mode === "marks" && "Category rank NTA ke scorecard par hota hai; yahan All India Rank ka andaaza hai."]} />
    <Sources list={data.sources} />
  </Animated.View>;
}

function NeetCard({ data, y, cardRef }: { data: NeetEstimate; y: NeetYear; cardRef: React.RefObject<React.ComponentRef<typeof View> | null> }) {
  const badge = `NEET (UG) ${y.year}`;
  const of = y.candidates ? fmt(y.candidates) : undefined;
  if (data.mode === "rank") return <PearlCard testID="nr-card" cardRef={cardRef} badge={badge} foot={<>
    <View style={st.footText}>
      <PEyebrow>YOUR TARGET</PEyebrow>
      <PCaps testID="nr-card-summary">{`All India Rank ${fmt(data.value)}`}</PCaps>
    </View>
    <PSerial testID="nr-card-serial" value={fmt(data.value)} of={of} />
  </>}>
    <View style={{ gap: 2 }}>
      <PEyebrow>MARKS CHAHIYE (LAGBHAG)</PEyebrow>
      <PBig testID="nr-card-marks">{`${spanText(y.marks!)} / 720`}</PBig>
    </View>
    <PRule testID="nr-card-rule" label={`${y.year} MEIN RANK ${fmt(data.value)} TAK`} />
  </PearlCard>;
  const pct = data.mode === "percentile" ? data.value : y.percentile!;
  return <PearlCard testID="nr-card" cardRef={cardRef} badge={badge} foot={<>
    <View style={st.footText}>
      <PEyebrow>YOUR SCORE</PEyebrow>
      <PCaps testID="nr-card-summary">{summaryOf(data)}</PCaps>
    </View>
    <PSerial testID="nr-card-serial" value={fmt(y.rank!.mid)} of={of} />
  </>}>
    <View style={{ gap: 2 }}>
      <PEyebrow>EXPECTED ALL INDIA RANK</PEyebrow>
      <PBig testID="nr-card-rank">{data.mode === "percentile" ? `≤ ${fmt(y.rank!.mid)}` : spanText(y.rank!)}</PBig>
    </View>
    <PRule testID="nr-card-percentile" label={`PERCENTILE  ${pctText(pct)}`} />
    {data.mode === "marks" && y.qualifies ? <View style={st.smalls}>
      <PSmall testID="nr-card-qualify" label={`Qualifying · ${CAT_LABEL[data.category]}${data.pwbd ? " PwBD" : ""}`}
        value={y.qualifies.ok ? `${y.qualifies.cutoff}+ marks · Qualified` : `${y.qualifies.cutoff}+ marks chahiye`} />
    </View> : null}
  </PearlCard>;
}

/** Each year side by side; a year whose official numbers say nothing near these marks says so and cannot be chosen. */
function YearRows({ data, year, onYear }: { data: NeetEstimate; year?: number; onYear: (y: number) => void }) {
  const narrow = useWindowDimensions().width < 360;
  return <Strip title="Saal ke hisaab se" testID="nr-years">
    {data.years.map(x => {
      const on = x.ok && x.year === year;
      const main = !x.ok ? "" : data.mode === "rank" ? spanText(x.marks!) : data.mode === "percentile" ? `≤ ${fmt(x.rank!.mid)}` : spanText(x.rank!);
      return <Press key={x.year} testID={`nr-years-${x.year}`} disabled={!x.ok} onPress={() => onYear(x.year)} accessibilityState={{ selected: on, disabled: !x.ok }}
        accessibilityLabel={x.ok ? `NEET ${x.year}: ${main}` : `NEET ${x.year}: ${x.why}`} scaleTo={x.ok ? 0.99 : 1} style={[st.year, on && st.yearOn]}>
        {on ? <View style={st.yearBar} /> : null}
        <View style={st.yearHead}>
          <Tag label={`NEET ${x.year}`} ink={on ? colors.brandText : colors.onSurface} soft={on ? colors.custom_rankBloodSoft : colors.custom_cardRaised} />
          {on ? <T size={11} w="semibold" color={colors.brandText}>card par</T> : null}
        </View>
        {x.ok ? <View style={st.yearVals}>
          <View style={{ flex: 1, gap: 2 }}>
            <T color={on ? colors.custom_rankSilver : colors.onSurface} style={[st.serif, narrow && st.serifNarrow]}>{main}</T>
            <T size={11} color={colors.muted}>{data.mode === "rank" ? "marks chahiye" : "All India Rank"}</T>
          </View>
          {data.mode === "marks" && x.percentile !== undefined ? <View style={{ flex: 1, gap: 2, alignItems: "flex-end" }}>
            <T color={on ? colors.custom_rankSilver : colors.onSurface} style={[st.serif, narrow && st.serifNarrow]}>{pctText(x.percentile)}</T>
            <T size={11} color={colors.muted}>percentile</T>
          </View> : null}
        </View> : <T size={12} color={colors.custom_softText}>{x.why}</T>}
        {x.ok && data.mode === "marks" && x.qualifies ? <T testID={`nr-years-${x.year}-qualify`} size={11.5} color={x.qualifies.ok ? colors.success : colors.error}>
          {x.qualifies.ok ? `Qualified (cut-off ${x.qualifies.cutoff})` : `Cut-off ${x.qualifies.cutoff}: qualify nahi`}
        </T> : null}
      </Press>;
    })}
    <T size={11.5} color={colors.custom_dim}>Har saal paper aur candidates alag the. Kisi bhi saal par tap karo, card us saal ke hisaab se badal jayega.</T>
  </Strip>;
}

/** NTA's documents the numbers come from, each opening the PDF itself. */
function Sources({ list }: { list: NeetSource[] }) {
  return <Strip title="Kahan se" testID="nr-sources">
    {list.map((s, i) => <Press key={s.url} testID={`nr-source-${i}`} onPress={() => { void Linking.openURL(s.url); }} accessibilityLabel={`Source: ${s.name}`} scaleTo={0.99} style={st.source}>
      <Glyph name="file-document-outline" size={16} color={colors.brandText} />
      <T size={12} color={colors.custom_softText} style={{ flex: 1 }}>{s.name}</T>
    </Press>)}
  </Strip>;
}

const st = StyleSheet.create({
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  outline: { borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  loading: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44 },
  footText: { flexGrow: 1, flexShrink: 1, gap: 3 },
  smalls: { flexDirection: "row", flexWrap: "wrap", gap: space.md },
  year: { gap: space.sm, paddingVertical: space.md, paddingHorizontal: space.md, borderRadius: 14, overflow: "hidden" },
  yearOn: { backgroundColor: colors.custom_rankBloodSoft },
  yearBar: { position: "absolute", left: 0, top: 10, bottom: 10, width: 2, borderRadius: 1, backgroundColor: colors.custom_rankBlood },
  yearHead: { flexDirection: "row", alignItems: "center", gap: space.sm },
  yearVals: { flexDirection: "row", alignItems: "flex-start", gap: space.md },
  serif: { fontFamily: SERIF, fontSize: 16, lineHeight: 21 },
  serifNarrow: { fontSize: 14.5, lineHeight: 19 },
  source: { flexDirection: "row", gap: space.sm, alignItems: "flex-start", paddingVertical: space.sm, minHeight: 44 },
});
