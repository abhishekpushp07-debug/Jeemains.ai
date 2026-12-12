// COLLEGE WORLD (Rank tab tile, Phase 28 port of the reference College predictor, JEE Main pane): the student's score ->
// the Rank Card, the college-branch list (Safe / Likely / Borderline, by college type and branch), the college sheet with
// every round and seat path, the shortlist and the PDF. Every figure is a 2026-data estimate from our server (/api/rank).
// The other exams in the switch say "Jald aa raha hai" (REQ-726). The form starts from Meri details (./profile).
import React, { useCallback, useEffect, useRef, useState } from "react";
import { View } from "react-native";
import { ErrorBox, T } from "@/src/jl/components/ui";
import { rankColors as colors } from "@/src/jl/theme";
import { storage } from "@/src/utils/storage";
import { CollegeReq, fmt, FormBody, getMeta, Meta, predict, PredictOut, Seat, Segment } from "./api";
import { CATEGORY_LABEL, LEVEL } from "./tones";
import { branchLabel, DEFAULT_FORM, FormState, InputCard, toBody } from "./InputCard";
import { ResultCard } from "./ResultCard";
import { SeatList } from "./SeatList";
import { CollegeSheet } from "./CollegeSheet";
import { PercentileChart } from "./PercentileChart";
import { Picker, Strip, Switch } from "./controls";
import { ShortlistSheet } from "./ShortlistSheet";
import { PdfButton } from "./PdfButton";
import { shareJee } from "./share";
import { shareCard } from "@/src/jl/shareCard";
import { useShareLink } from "./shareLink";
import { useShortlist } from "./shortlist";
import { SAVED, useProfileSaves } from "./profile";
import { LATER, Later, SoonBody } from "./Soon";
import type { Handover } from "./RankWorld";
import { setJeeProfile } from "@/src/jl/dream/need";

function summaryOf(b: FormBody) {
  const marks = b.rank === undefined && b.percentile === undefined;
  return [b.rank !== undefined ? `Rank ${fmt(b.rank)}` : marks ? `${b.marks} marks` : `${b.percentile} percentile`, marks ? LEVEL[b.level].label : null,
    CATEGORY_LABEL[b.category], b.female ? "Female" : null, b.pwd ? "PwD" : null, b.state].filter(Boolean).join(" · ");
}

/** `seed` = a Rank World result handed over (REQ-723); `at` makes each tap a new handover. */
export function CollegeWorld({ seed, onWorld }: { seed: (Handover & { at: number }) | null; onWorld: () => void }) {
  const [later, setLater] = useState<Later | null>(null);
  const [mode, setMode] = useState<"marks" | "chart">("marks");
  const [meta, setMeta] = useState<Meta | null>(null);
  const [metaError, setMetaError] = useState<string | null>(null);
  const [form, setForm] = useState<FormState>(DEFAULT_FORM);
  const [open, setOpen] = useState(true);
  const [query, setQuery] = useState<FormBody | null>(null);
  const [segment, setSegment] = useState<Segment>("all");
  const [page, setPage] = useState(1);
  const [res, setRes] = useState<PredictOut | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [detail, setDetail] = useState<CollegeReq | null>(null);
  const [branchPicker, setBranchPicker] = useState(false);
  const [shortOpen, setShortOpen] = useState(false);
  const saved = useShortlist();
  const ticket = useRef(0);
  const jeeCard = useRef<React.ComponentRef<typeof View>>(null); // the Rank Card: shared as a photo, and with the PDF
  const link = useShareLink();

  const loadMeta = useCallback(() => {
    setMetaError(null);
    getMeta().then(setMeta).catch(e => setMetaError(e.message));
  }, []);
  useEffect(() => { loadMeta(); }, [loadMeta]);
  // The saved form is read when the tool opens and again after "Meri details" is saved (that fills every tool's form).
  const saves = useProfileSaves();
  useEffect(() => {
    storage.getItem<string | null>(SAVED.college, null).then(raw => {
      if (raw) try { setForm({ ...DEFAULT_FORM, ...JSON.parse(raw) }); } catch { /* keep defaults */ }
      if (saves) setOpen(true);
    });
  }, [saves]);

  const run = useCallback((q: FormBody, seg: Segment, pg: number) => {
    const mine = ++ticket.current;
    setBusy(true); setError(null);
    predict({ ...q, segment: seg, page: pg })
      .then(d => { if (mine === ticket.current) setRes(d); })
      .catch(e => { if (mine === ticket.current) setError(e.message); })
      .finally(() => { if (mine === ticket.current) setBusy(false); });
  }, []);
  useEffect(() => { if (query) run(query, segment, page); }, [query, segment, page, run]);

  // Rank World -> COLLEGE WORLD with the same score already filled in and shown (the reference goColleges).
  useEffect(() => {
    if (!seed) return;
    setForm(f => {
      const nf: FormState = { ...f, marks: seed.marks !== undefined ? String(seed.marks) : "", pct: seed.percentile !== undefined ? String(seed.percentile) : "", rank: "",
        level: seed.level ?? f.level, category: seed.category, pwd: seed.pwd };
      const body = toBody(nf);
      if (typeof body !== "string") { storage.setItem(SAVED.college, JSON.stringify(nf)); setSegment("all"); setPage(1); setQuery(body); setOpen(false); }
      return nf;
    });
    setLater(null); setMode("marks");
  }, [seed?.at]); // eslint-disable-line react-hooks/exhaustive-deps

  // A JEE dream pinned from this list needs marks for this form's category, gender, PwD and state (the reference rule).
  useEffect(() => { setJeeProfile({ category: form.category, female: form.female, pwd: form.pwd, state: form.state }); }, [form.category, form.female, form.pwd, form.state]);
  const patch = (p: Partial<FormState>) => setForm(f => ({ ...f, ...p }));
  const show = (body: FormBody) => {
    storage.setItem(SAVED.college, JSON.stringify(form));
    setPage(1); setQuery(body); setOpen(false);
  };
  const setBranches = (branches: string[]) => {
    patch({ branches });
    setQuery(q => (q ? { ...q, branches } : q));
    setPage(1);
  };
  const openSeat = (s: Seat, body: FormBody | null = query) => {
    if (body) setDetail({ ...body, inst: s.inst, prog: s.prog, quota: s.quota, gender: s.gender, seat: s.seat });
  };

  return <>
    <Switch prefix="rank-exam" value={later ?? "jee"} onChange={e => setLater(e === "jee" ? null : e as Later)} items={[{ key: "jee", label: "JEE Main" }, ...LATER]} />
    {later ? <Strip form title="Your score" testID={`rank-exam-soon-${later}`}>
      <SoonBody text="Jald aa raha hai" line={`${LATER.find(l => l.key === later)?.label} ke colleges Wit Cards par jald aa rahe hain. Tab tak JEE Main ke colleges dekho.`} onWorld={onWorld} />
    </Strip> : <>
      <Switch prefix="rank-mode" value={mode} onChange={setMode} items={[{ key: "marks", label: "My marks" }, { key: "chart", label: "Percentile chart" }]} />
      <ErrorBox error={metaError ?? undefined} retry={loadMeta} testID="rank-meta-error" />

      {mode === "marks" ? <>
        <InputCard form={form} onChange={patch} states={meta?.states ?? []} branches={meta?.branches ?? []} open={open}
          summary={query ? summaryOf(query) : ""} onShow={show} onEdit={() => setOpen(true)} busy={busy && !res} />
        <ErrorBox error={error ?? undefined} retry={() => query && run(query, segment, page)} testID="rank-error" />
        {res && query ? <>
          <ResultCard result={res.result} candidates={meta?.candidates} saved={saved.length} onShortlist={() => setShortOpen(true)}
            cardRef={jeeCard} onShare={() => shareCard(jeeCard, shareJee(res.result, res.items, link))} />
          <SeatList data={res} segment={segment} onSegment={s => { setSegment(s); setPage(1); }} page={page} onPage={setPage}
            branchText={branchLabel(form.branches)} onBranch={() => setBranchPicker(true)} onOpen={s => openSeat(s)} busy={busy}
            tools={<PdfButton testID="rank-pdf" path="/jee" body={{ ...query, segment }} label="Top 50 ki PDF" card={jeeCard} />} />
        </> : null}
      </> : meta ? <PercentileChart lines={meta.chart} branches={form.branches} branchText={branchLabel(form.branches)}
        onBranch={() => setBranchPicker(true)} onOpen={(s, body) => openSeat(s, body)} /> : null}

      <View style={{ gap: 4 }}>
        <T size={12} color={colors.muted}>{meta?.note ?? "2026 ke data par estimate. Asli cutoff har saal badalta hai."}</T>
        <T size={11.5} color={colors.custom_dim}>Data: NTA JEE Main 2026, JoSAA 2026 Round 1–5, CSAB Special 2026 Round 1–2, JAC Delhi 2026 Round 1–4. Trend: JoSAA 2025 final round.</T>
        {meta?.missing.map(m => <T key={m} size={11.5} color={colors.custom_dim}>{m}</T>)}
      </View>
    </>}
    <Picker visible={branchPicker} title="Branch" options={meta?.branches ?? []} value={form.branches} multi allLabel="All branches"
      onChange={setBranches} onClose={() => setBranchPicker(false)} testID="rank-list-branch-picker" />
    <ShortlistSheet visible={shortOpen} onClose={() => setShortOpen(false)} onOpen={query ? s => openSeat(s) : undefined} />
    {detail ? <CollegeSheet key={`${detail.inst}-${detail.prog}-${detail.rank}-${detail.percentile}-${detail.marks}`} req={detail} onClose={() => setDetail(null)} /> : null}
  </>;
}
