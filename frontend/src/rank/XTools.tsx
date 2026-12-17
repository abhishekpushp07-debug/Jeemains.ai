// JEE Advanced and WBJEE in the Rank predictor and the College predictor.
// Rank predictor: marks -> every rank list the student is on (JEE Advanced: official 2026 report tables; WBJEE: 3 public analyses).
// College predictor: details + score -> the college-branches in reach (Safe / Likely / Borderline), "bas thoda sa door" ones,
// and any college's every branch, round by round. The server does all the working out (/api/rank/x/...).
import React, { useEffect, useRef, useState } from "react";
import { ActivityIndicator, ScrollView, View } from "react-native";
import Animated, { FadeIn, useReducedMotion } from "react-native-reanimated";
import { ErrorBox, Press, T } from "@/src/components/ui";
import { DSheet, Pill } from "@/src/components/design";
import { rankColors as colors, space } from "@/src/theme";
import { CardRef, shareCard } from "@/src/shareCard";
import { useShareLink } from "@/src/mission/stats";
import { fmt, fmtRange } from "./api";
import { TAG } from "./tones";
import { Picker, Strip, Summary, Tag, Toggle } from "./controls";
import { CardButtons, CardNotes, Eyebrow, Hairline, MetalCard, SerifBig, SilverCaps, Small } from "./MetalCard";
import { CardsHeading } from "./CollegeCard";
import { FormButton } from "./accent";
import { useTarget } from "./TargetMarks";
import { branchLabel } from "./InputCard";
import { shareX } from "./share";
import { Cells, Notes, ProfileFields, RowCard, ScoreFields, useXMeta, xStyles, YouLine } from "./XParts";
import { countOf, groupSub, toXBody, unitOf, XBody, xCollege, xEstimate, XExam, XItem, XMeta, xPredict, XResult, useXProfile } from "./xApi";

const groupLabel = (e: XExam, b: string[]) => e !== "neet" ? branchLabel(b) : b.length === 0 ? "All courses" : b.length === 1 ? b[0] : `${b.length} courses`;

function MetaGate({ exam, prefix, children }: { exam: XExam; prefix: string; children: (m: XMeta) => React.ReactNode }) {
  const { meta, error, retry } = useXMeta(exam);
  if (meta) return <>{children(meta)}</>;
  return error ? <ErrorBox error={error} retry={retry} testID={`${prefix}-meta-error`} /> : <ActivityIndicator testID={`${prefix}-loading`} color={colors.muted} />;
}

/** The rank card: the main rank list big, the student's other lists small. */
function XCard({ m, r, cardRef, testID }: { m: XMeta; r: XResult; cardRef: CardRef; testID: string }) {
  return <MetalCard testID={testID} cardRef={cardRef} badge={`${m.name.toUpperCase()} ${m.year}`} foot={<View style={{ flexGrow: 1, flexShrink: 1, gap: 3 }}>
    <Eyebrow>YOUR SCORE</Eyebrow>
    <SilverCaps testID={`${testID}-summary`}>{r.summary}</SilverCaps>
  </View>}>
    <View style={{ gap: 2 }}>
      <Eyebrow>{r.main ? `${r.from_marks ? "EXPECTED" : "YOUR"} ${r.main.label.toUpperCase()}` : "RANK LIST"}</Eyebrow>
      <SerifBig testID={`${testID}-rank`}>{r.main ? fmtRange(r.main.range) : "List mein nahi"}</SerifBig>
    </View>
    {r.lines.length > 1 ? <View style={{ flexDirection: "row", flexWrap: "wrap", gap: space.md }}>
      {r.lines.slice(1).map(l => <Small key={l.label} label={l.label} value={fmtRange(l.range)} />)}
    </View> : null}
    {r.total ? <Hairline testID={`${testID}-reach`} label={`${r.in_reach} OF ${r.total} COLLEGE-${unitOf(m.exam).one.toUpperCase()} IN REACH`} /> : null}
  </MetalCard>;
}

export function XRank({ exam, onColleges }: { exam: XExam; onColleges: (e: XExam) => void }) {
  return <MetaGate exam={exam} prefix="xr">{m => <XRankBody key={exam} m={m} onColleges={onColleges} />}</MetaGate>;
}

function XRankBody({ m, onColleges }: { m: XMeta; onColleges: (e: XExam) => void }) {
  const [p, set] = useXProfile(m.exam);
  const [open, setOpen] = useState(true);
  const [q, setQ] = useState<XBody | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const t = useTarget(q, b => xEstimate(m.exam, b));
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const link = useShareLink();
  const reduced = useReducedMotion();
  const run = () => {
    const b = toXBody(m, { ...p, rank: "", catRank: "", pwdRank: "", jeeRank: "" }, true);
    if (typeof b === "string" || b.marks === undefined) { setProblem(typeof b === "string" ? b : "Marks daalo."); return; }
    setProblem(null); setQ(b); setOpen(false);
  };
  const d = t.data && q ? t.data : null;
  return <>
    {open || !q ? <Strip form title="Your marks" testID="xr-input">
      <ScoreFields m={m} p={p} set={set} prefix="xr" onSubmit={run} marksOnly />
      <ProfileFields m={m} p={p} set={set} prefix="xr" />
      {problem ? <T testID="xr-input-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="xr-show" label="Predict rank" busy={t.busy && !d} onPress={run} />
    </Strip> : <Summary testID="xr-input-collapsed" text={d?.summary ?? `${q.marks} marks · ${m.name}`} onEdit={() => setOpen(true)} />}
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xr-error" />
    {d ? <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} style={{ gap: space.md }}>
      <XCard m={m} r={d} cardRef={card} testID="xr-card" />
      <Pill testID="xr-colleges" size="lg" label="Is score se colleges dekho" iconRight="arrow-right" bg={colors.custom_cardRaised} ink={colors.onSurface}
        onPress={() => { set({ marks: String(q!.marks), rank: "", go: Date.now() }); onColleges(m.exam); }} />
      <CardButtons prefix="xr" onShare={() => shareCard(card, shareX(m.name, d, link))} />
      {d.sources ? <Strip title="3 analyses kya kehte hain" testID="xr-sources">
        {d.sources.map((s, i) => <View key={s.label} testID={`xr-sources-${i}`} style={xStyles.wrap}>
          <T size={12.5} color={colors.custom_softText} style={{ flex: 1 }} numberOfLines={2}>{s.label}</T>
          <T w="bold" size={14} color={colors.custom_rankSilver}>{fmt(s.rank)}</T>
        </View>)}
      </Strip> : null}
      {d.qualify ? <Strip title="Rank list mein aane ke liye" testID="xr-qualify">
        {d.qualify.map(x => <View key={x.label} style={xStyles.wrap}>
          <T size={12.5} color={colors.custom_softText} style={{ flex: 1 }}>{x.label}</T>
          <T w="bold" size={13.5}>{x.marks}+ marks</T>
        </View>)}
        <T size={11.5} color={colors.custom_dim}>JEE (Advanced) 2026 report: har list ke aakhri rank ke marks.</T>
      </Strip> : null}
      <CardNotes notes={[d.spread, d.check, ...d.notes]} />
    </Animated.View> : null}
  </>;
}

export function XColleges({ exam }: { exam: XExam }) {
  return <MetaGate exam={exam} prefix="xc">{m => <XCollegesBody key={exam} m={m} />}</MetaGate>;
}

function XCollegesBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [open, setOpen] = useState(true);
  const [body, setBody] = useState<XBody | null>(null);
  const [branches, setBranches] = useState<string[]>([]);
  const [kind, setKind] = useState("all");
  const [page, setPage] = useState(1);
  const [picker, setPicker] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const [sheet, setSheet] = useState<number | null>(null);
  const q = body ? { ...body, branches, kind, page } : null;
  const t = useTarget(q, b => xPredict(m.exam, b));
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const show = (src = p) => {
    const b = toXBody(m, src, true);
    if (typeof b === "string") { setProblem(b); setOpen(true); return; }
    setProblem(null); setPage(1); setBody(b); setOpen(false);
  };
  // The Rank predictor's "Is score se colleges dekho" hands its marks over: show straight away.
  useEffect(() => { if (p.go) show(p); }, [p.go]); // eslint-disable-line react-hooks/exhaustive-deps
  const d = t.data && q ? t.data : null;
  const row = (it: XItem, testID: string, n?: number) => <XItemCard key={`${testID}-${it.id}`} it={it} n={n} trend={d!.trend_label} testID={testID} onPress={() => setSheet(it.inst)} />;
  return <>
    {open || !body ? <Strip form title={`Your ${m.name} score`} testID="xc-input">
      <ProfileFields m={m} p={p} set={set} prefix="xc" />
      <ScoreFields m={m} p={p} set={set} prefix="xc" onSubmit={() => show()} />
      <View style={xStyles.wrap}><Toggle testID="xc-branch" label={groupLabel(m.exam, branches)} on={branches.length > 0} caret onPress={() => setPicker(true)} /></View>
      {problem ? <T testID="xc-input-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="xc-show" label="Show" busy={t.busy && !d} onPress={() => show()} />
    </Strip> : <Summary testID="xc-input-collapsed" text={d?.result.summary ?? m.name} onEdit={() => setOpen(true)} />}
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xc-error" />
    {d ? <>
      <XCard m={m} r={d.result} cardRef={card} testID="xc-card" />
      <CardNotes notes={[d.result.spread, d.result.check, "In reach = Safe + Likely + Borderline (Borderline pakki nahi)."]} />
      <Strip title={`Top college-${unitOf(m.exam).one}`} testID="xc-list-head" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : <T size={12} color={colors.muted}>Top {d.total}</T>}>
        {m.kinds.length ? <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: space.sm }}>
          {["all", ...m.kinds].map(k => <Toggle key={k} testID={`xc-kind-${k}`} label={k === "all" ? "All" : k} on={kind === k} onPress={() => { setKind(k); setPage(1); }} />)}
        </ScrollView> : null}
        <View style={xStyles.wrap}><Toggle testID="xc-list-branch" label={groupLabel(m.exam, branches)} caret on={branches.length > 0} onPress={() => setPicker(true)} /></View>
      </Strip>
      {d.items.length === 0 ? <T testID="xc-empty" size={13.5} color={colors.muted}>Is filter mein 2026 ki koi seat aapki rank tak nahi gayi. Branch ya filter badal kar dekho.</T>
        : d.items.map((it, i) => row(it, `xc-seat-${(page - 1) * 25 + i}`, (page - 1) * 25 + i + 1))}
      {d.pages > 1 ? <View style={xStyles.pager}>
        {Array.from({ length: d.pages }, (_, i) => i + 1).map(n => <Press key={n} testID={`xc-page-${n}`} onPress={() => setPage(n)} accessibilityState={{ selected: n === page }}
          style={[xStyles.pageBtn, n === page && xStyles.pageOn]}>
          <T w="bold" size={13.5} color={n === page ? colors.onSurfaceInverse : colors.onSurface}>Page {n}</T>
        </Press>)}
      </View> : null}
      {d.near.length ? <View testID="xc-near" style={{ gap: space.md }}>
        <CardsHeading icon="flag-checkered" title="BAS THODA SA DOOR" sub="Thode aur marks, aur ye seats bhi aapki" ink={colors.custom_flame} />
        {d.near.map((it, i) => row(it, `xc-near-${i}`))}
      </View> : null}
      <Notes notes={d.notes} />
    </> : null}
    <T size={11.5} color={colors.custom_dim}>Data: {m.sources.map(s => s.label).join(" · ")}.</T>
    <Picker visible={picker} title={unitOf(m.exam).One} options={m.groups} value={branches} multi allLabel={`All ${unitOf(m.exam).many}`}
      onChange={b => { setBranches(b); setPage(1); }} onClose={() => setPicker(false)} testID="xc-branch-picker" />
    {sheet !== null && body ? <XCollegeSheet m={m} id={sheet} body={body} onClose={() => setSheet(null)} /> : null}
  </>;
}

function XItemCard({ it, n, trend, testID, onPress }: { it: XItem; n?: number; trend: string; testID: string; onPress: () => void }) {
  return <Press testID={testID} onPress={onPress} scaleTo={0.99} accessibilityRole="button" accessibilityLabel={`${it.college}, ${it.branch}. Har round ka cutoff`}
    style={{ gap: 6, padding: space.md, borderRadius: 16, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLine, borderLeftWidth: 3,
      borderLeftColor: it.tag ? TAG[it.tag].ink : colors.custom_flame }}>
    <View style={xStyles.wrap}>
      {n ? <T w="heavy" size={12} color={colors.custom_eyebrow}>#{n}</T> : null}
      {it.tag ? <Tag testID={`${testID}-tag`} label={TAG[it.tag].label} ink={TAG[it.tag].ink} soft={TAG[it.tag].soft} /> : null}
      <T size={11.5} color={colors.muted}>{it.kind} · {it.place}</T>
    </View>
    <T w="bold" size={15} numberOfLines={2}>{it.college}</T>
    <T size={12.5} color={colors.custom_softText} numberOfLines={2}>{it.branch}{it.degree ? ` (${it.degree})` : ""}</T>
    <T size={12} color={colors.muted} numberOfLines={2}>{it.path} · closing {fmt(it.close)} {it.rank_type} ({it.round}){it.y25 ? ` · ${trend}: ${fmt(it.y25)}` : ""}</T>
    {it.gap ? <T w="semibold" size={12} color={colors.custom_flame}>{it.gap}</T> : null}
    <T w="semibold" size={12} color={colors.custom_rankSilver}>Har round ka cutoff ›</T>
  </Press>;
}

/** One college, every branch on the student's best seat path, round by round. */
function XCollegeSheet({ m, id, body, onClose }: { m: XMeta; id: number; body: XBody; onClose: () => void }) {
  const t = useTarget({ ...body, id }, b => xCollege(m.exam, b));
  const d = t.data;
  return <DSheet visible onClose={onClose} title={d?.college?.short ?? "College"} testID="xc-sheet">
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xc-sheet-error" />
    {d ? <View style={{ gap: space.md }}>
      <T size={12.5} color={colors.muted}>{d.college?.kind} · {d.college?.city}, {d.college?.state} · {countOf(m.exam, d.rows.length)}</T>
      {d.you ? <YouLine r={d.you} testID="xc-sheet-you" /> : null}
      {d.rows.map((r, i) => <RowCard key={r.prog} row={r} rounds={d.rounds} title={`${r.branch}${r.degree ? ` (${r.degree})` : ""}`} sub={groupSub(r)} trend={d.trend_label} testID={`xc-sheet-row-${i}`}>
        <Cells rounds={d.rounds} cells={r.cells} testID={`xc-sheet-row-${i}-cells`} />
      </RowCard>)}
      <Notes notes={d.notes} />
    </View> : <ActivityIndicator testID="xc-sheet-loading" color={colors.muted} />}
  </DSheet>;
}
