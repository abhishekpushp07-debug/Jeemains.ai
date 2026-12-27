// Rank World's COMEDK (Phase 30): the reference RankPredictor's COMEDK form and card, unchanged: marks out of 180 ->
// the expected rank, percentile and what each of the 3 public analyses says, then "Is score se colleges dekho" and WhatsApp.
// The answer and the typed marks live in a module store, so switching tools or tabs and coming back keeps them.
// Each answer is a saved COMEDK score: the COMEDK Dream score (root's Phase 30 rule).
import React, { useEffect, useRef, useState } from "react";
import { StyleSheet, TextInput, View } from "react-native";
import Animated, { FadeIn, useReducedMotion } from "react-native-reanimated";
import { ErrorBox, T } from "@/src/jl/components/ui";
import { Pill } from "@/src/jl/components/design";
import { rankColors as colors, fonts, noOutline, space } from "@/src/jl/theme";
import { shareCard } from "@/src/jl/shareCard";
import { ComedkEstimate, estimate, fmt, fmtPct, fmtRange } from "./api";
import { SERIF } from "./tones";
import { Strip, Summary } from "./controls";
import { CardButtons, CardNotes, Eyebrow, Hairline, MetalCard, Serial, SerifBig, SilverCaps } from "./MetalCard";
import { shareEstimate } from "./share";
import { FormButton, useField } from "./accent";
import { useShareLink } from "./shareLink";
import { recordScore } from "@/src/jl/dream/store";
import { useRankDetails } from "@/src/rank/details";

const store: { marks: string; query: number | null; result: ComedkEstimate | null; open: boolean } = { marks: "", query: null, result: null, open: true };

function toMarks(raw: string): number | string {
  const n = Number(raw.trim());
  if (!raw.trim()) return "Marks daalo.";
  if (!Number.isInteger(n) || n < 0 || n > 180) return "Marks 0 se 180 ke beech poore ank mein daalo.";
  return n;
}

export function RankWorldComedk({ onColleges }: { onColleges: (marks: number) => void }) {
  const [marks, setMarks] = useState(store.marks);
  const [query, setQuery] = useState(store.query);
  const [res, setRes] = useState(store.result);
  const [open, setOpen] = useState(store.open);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const field = useField();
  // Meri details' COMEDK marks start the box, as the reference's saved estimate form does (a tool edit never changes them)
  const { details } = useRankDetails();
  useEffect(() => { if (!store.marks && !marks && details.comedk?.marks) setMarks(details.comedk.marks); }, [details.at]); // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { Object.assign(store, { marks, query, result: res, open }); }, [marks, query, res, open]);
  const ticket = useRef(0);
  const fetchIt = (q: number) => {
    const mine = ++ticket.current;
    setBusy(true); setError(null);
    estimate({ exam: "comedk", marks: q, level: "normal", category: "GEN", pwd: false })
      .then(d => { if (mine === ticket.current) { setRes(d as ComedkEstimate); void recordScore(q, Date.now(), "comedk"); } }).catch(e => { if (mine === ticket.current) setError(e.message); })
      .finally(() => { if (mine === ticket.current) setBusy(false); });
  };
  const run = () => {
    const q = toMarks(marks);
    if (typeof q === "string") { setProblem(q); return; }
    setProblem(null); setRes(null); setQuery(q); setOpen(false); fetchIt(q);
  };
  const shown = res && query !== null ? res : null;
  return <>
    {open || query === null ? <Strip form title="Your marks" testID="rw-comedk-input">
      <View style={{ gap: 4 }}>
        <T w="semibold" size={12} color={colors.muted}>Marks (out of 180)</T>
        <TextInput allowFontScaling={false} testID="rw-comedk-marks" value={marks} keyboardType="numbers-and-punctuation" onChangeText={v => { setMarks(v.replace(/[^0-9]/g, "").slice(0, 3)); setProblem(null); }}
          placeholder="e.g. 110" placeholderTextColor={colors.custom_dim} style={[styles.input, field.style]} keyboardAppearance="dark"
          selectionColor={field.selectionColor} returnKeyType="done" maxLength={4} accessibilityLabel="Marks out of 180" onSubmitEditing={run} />
      </View>
      <T size={12} color={colors.muted}>COMEDK UGET 2026: 180 sawaal, +1 / 0. Sabki ek hi merit list, isliye category aur paper type nahi lagte.</T>
      {problem ? <T testID="rw-comedk-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="rw-comedk-predict" label="Predict rank" busy={busy && !shown} onPress={run} />
    </Strip> : <Summary testID="rw-comedk-collapsed" text={`${query} / 180 marks · COMEDK 2026`} onEdit={() => setOpen(true)} />}
    <ErrorBox error={error ?? undefined} retry={() => { if (query !== null) fetchIt(query); }} testID="rw-comedk-net-error" />
    {shown ? <ComedkCard data={shown} onColleges={() => onColleges(query!)} /> : null}
  </>;
}

function ComedkCard({ data, onColleges }: { data: ComedkEstimate; onColleges: () => void }) {
  const reduced = useReducedMotion();
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const link = useShareLink();
  return <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} style={{ gap: space.md }}>
    <MetalCard testID="rw-comedk-card" cardRef={card} badge="COMEDK 2026" foot={<>
      <View style={{ flexGrow: 1, flexShrink: 1, gap: 3 }}>
        <Eyebrow>YOUR SCORE</Eyebrow>
        <SilverCaps testID="rw-comedk-card-summary">{data.summary}</SilverCaps>
      </View>
      <Serial testID="rw-comedk-card-serial" value={fmt(data.mid)} of={fmt(data.candidates)} />
    </>}>
      <View style={{ gap: 2 }}>
        <Eyebrow>EXPECTED RANK</Eyebrow>
        <SerifBig testID="rw-comedk-card-rank">{fmtRange(data.rank)}</SerifBig>
      </View>
      <Hairline testID="rw-comedk-card-percentile" label={`PERCENTILE  ${fmtPct(data.percentile)}`} />
    </MetalCard>
    <View testID="rw-comedk-under-card" style={{ gap: space.sm }}>
      <Pill testID="rw-comedk-colleges" size="lg" label="Is score se colleges dekho" iconRight="arrow-right" onPress={onColleges}
        bg={colors.custom_cardRaised} ink={colors.onSurface} style={styles.outline} />
      <CardButtons prefix="rw-comedk" onShare={() => shareCard(card, shareEstimate(data, link))} />
    </View>
    <Strip title="3 analyses kya kehte hain" testID="rw-comedk-sources">
      {data.sources.map((s, i) => <View key={s.label} testID={`rw-comedk-sources-${i}`} style={styles.source}>
        <T size={12.5} color={colors.custom_softText} style={{ flex: 1 }} numberOfLines={2}>{s.label}</T>
        <T color={colors.custom_rankSilver} style={styles.serif}>{fmt(s.rank)}</T>
      </View>)}
      <T size={11.5} color={colors.custom_dim}>Beech wala andaaza (№ {fmt(data.mid)}) card par hai; range = sabse achha se sabse kharab andaaza.</T>
    </Strip>
    <CardNotes notes={data.notes} />
  </Animated.View>;
}

const styles = StyleSheet.create({
  input: { height: 52, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_cardRaised, paddingHorizontal: space.md, fontFamily: fonts.bold, fontSize: 18, color: colors.onSurface, ...noOutline },
  outline: { borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  serif: { fontFamily: SERIF, fontSize: 16, lineHeight: 21 },
  source: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 44, borderBottomWidth: 1, borderBottomColor: colors.custom_barLine },
});
