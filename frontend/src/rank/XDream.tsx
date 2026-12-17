// Dream college for an exam whose numbers live on our server (NEET's Rank tab): up to 5 dream colleges, each with every
// course's 2026 closing rank, the marks it needed, and how far the student's own marks are from it.
// The dream list is kept on the phone per exam; the details (category, PwD, score) are the same saved ones every tool uses.
import React, { useEffect, useMemo, useState, useSyncExternalStore } from "react";
import { ActivityIndicator } from "react-native";
import { ErrorBox, T } from "@/src/components/ui";
import { rankColors as colors } from "@/src/theme";
import { storage } from "@/src/utils/storage";
import { RemoveButton, Strip } from "./controls";
import { CollegeSearch } from "./CollegeSearch";
import { Chooser, useTarget } from "./TargetMarks";
import { Cells, Need, ProfileFields, RowCard, ScoreFields, useXMeta } from "./XParts";
import { toXBody, unitOf, XBody, xCollege, XExam, XMeta, XRow, useXProfile } from "./xApi";

const MAX = 5;
const KEY = (e: XExam) => `rank.x.${e}.dream.v1`;
const NONE: number[] = [];
const dreams: Partial<Record<XExam, number[]>> = {};
const loaded = new Set<XExam>();
const listeners = new Set<() => void>();
const emit = () => listeners.forEach(l => l());

export function useXDreams(e: XExam): [number[], (ids: number[]) => void] {
  useEffect(() => {
    if (loaded.has(e)) return;
    loaded.add(e);
    storage.getItem<string | null>(KEY(e), null).then(raw => {
      if (!raw) return;
      try {
        const ids = JSON.parse(raw);
        if (Array.isArray(ids)) { dreams[e] = ids.filter(Number.isInteger).slice(0, MAX); emit(); }
      } catch { /* keep none */ }
    });
  }, [e]);
  const ids = useSyncExternalStore(l => { listeners.add(l); return () => { listeners.delete(l); }; }, () => dreams[e] ?? NONE);
  return [ids, next => { dreams[e] = next; storage.setItem(KEY(e), JSON.stringify(next)); emit(); }];
}

export function XDream({ exam }: { exam: XExam }) {
  const { meta, error, retry } = useXMeta(exam);
  if (meta) return <XDreamBody key={exam} m={meta} />;
  return error ? <ErrorBox error={error} retry={retry} testID="xdr-meta-error" /> : <ActivityIndicator testID="xdr-loading" color={colors.muted} />;
}

function XDreamBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [ids, setIds] = useXDreams(m.exam);
  const [picker, setPicker] = useState(false);
  const typed = toXBody(m, p, false);
  // A score that does not check out still lets the dream list show its marks; the line under the form says what to fix.
  const body = typeof typed === "string" ? toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "", stateRank: "" }, false) as XBody : typed;
  const options = useMemo(() => m.colleges.map(c => ({ key: String(c.id), title: c.short, sub: `${c.kind} · ${c.city}`, find: c.name })), [m]);
  const full = ids.length >= MAX;
  const pick = (k: string) => {
    const id = Number(k);
    if (ids.includes(id)) setIds(ids.filter(x => x !== id));
    else if (!full) setIds([...ids, id]);
  };
  return <>
    <Strip form title="Aapki details" testID="xdr-profile">
      <ProfileFields m={m} p={p} set={set} prefix="xdr" />
      <ScoreFields m={m} p={p} set={set} prefix="xdr" />
      {typeof typed === "string" ? <T testID="xdr-check" size={12.5} color={colors.error}>{typed}</T> : null}
      <Chooser testID="xdr-add" label={null} empty={full ? `${MAX} chune ja chuke` : "Dream college jodo"} onPress={() => setPicker(true)} />
      <T size={11.5} color={colors.custom_dim}>{`${MAX} tak college. Har ${unitOf(m.exam).one} ki 2026 closing rank, uske liye lagbhag kitne marks chahiye the, aur aapke marks kitne door.`}</T>
    </Strip>
    {ids.length === 0 ? <T testID="xdr-empty" size={13} color={colors.muted}>Abhi koi dream college nahi. Upar se jodo.</T> : null}
    {ids.map((id, i) => <DreamCard key={id} m={m} id={id} i={i} body={body} marks={body.rank === undefined ? body.marks : undefined}
      onRemove={() => setIds(ids.filter(x => x !== id))} />)}
    <CollegeSearch visible={picker} title={full ? `${MAX} chune ja chuke: hatane ke liye tap karo` : "Dream college chuno"} options={options}
      picked={new Set(ids.map(String))} onPick={pick} onClose={() => setPicker(false)} testID="xdr-college-sheet" />
  </>;
}

/** How far typed marks are from what a course's 2026 closing needed. */
function gap(r: XRow, marks: number | undefined) {
  if (r.need === null) return "Marks ka andaaza nahi: rank se dekho";
  if (marks === undefined) return "Marks daalo to dikhega kitne door";
  return marks >= r.need ? `Aapke ${marks} marks: 2026 ki closing tak pahunch` : `Aur lagbhag ${r.need - marks} marks chahiye`;
}

function DreamCard({ m, id, i, body, marks, onRemove }: { m: XMeta; id: number; i: number; body: XBody; marks?: number; onRemove: () => void }) {
  const t = useTarget({ ...body, id }, b => xCollege(m.exam, b));
  const [open, setOpen] = useState<number | null>(null);
  const c = m.colleges.find(x => x.id === id);
  const d = t.data;
  return <Strip title={c?.short ?? "College"} testID={`xdr-card-${i}`} right={<RemoveButton testID={`xdr-remove-${i}`} label="Dream se hatao" onPress={onRemove} />}>
    {c ? <T size={12.5} color={colors.muted}>{c.kind} · {c.city}</T> : null}
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID={`xdr-card-${i}-error`} />
    {!d ? (t.error ? null : <ActivityIndicator testID={`xdr-card-${i}-loading`} color={colors.muted} />)
      : d.rows.length === 0 ? <T testID={`xdr-card-${i}-empty`} size={13} color={colors.muted}>Aapki details ke liye is college mein 2026 ki koi seat nahi thi.</T>
      : d.rows.map((r, j) => <RowCard key={r.prog} row={r} rounds={d.rounds} trend={d.trend_label} testID={`xdr-card-${i}-row-${j}`}
        title={`${r.branch}${r.degree ? ` (${r.degree})` : ""}`} sub={gap(r, marks)} big={<Need need={r.need} max={m.max_marks} testID={`xdr-card-${i}-row-${j}-need`} />}
        open={open === r.prog} onPress={() => setOpen(open === r.prog ? null : r.prog)}>
        {open === r.prog ? <Cells rounds={d.rounds} cells={r.cells} need testID={`xdr-card-${i}-row-${j}-rounds`} /> : null}
      </RowCard>)}
  </Strip>;
}
