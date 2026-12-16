// JEE Advanced and WBJEE in Cut off, Target marks and College compare.
// Cut off: one college's every branch, or one branch's 100 most wanted college-branches, round by round (a score adds the chance).
// Target marks: one college, every branch: the marks its 2026 closing rank needed, round by round.
// College compare: 2-3 colleges side by side for the student's seat path (toughest, Computer Science, easiest branch).
import React, { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { ErrorBox, T } from "@/src/jl/components/ui";
import { rankColors as colors, space } from "@/src/jl/theme";
import { fmt } from "./api";
import { RemoveButton, Strip, Switch } from "./controls";
import { CollegeSearch } from "./CollegeSearch";
import { Chooser, useTarget } from "./TargetMarks";
import { FormButton } from "./accent";
import { Dash, TableRow, tableStyles } from "./compareKit";
import { Cells, Need, Notes, ProfileFields, RowCard, ScoreFields, useXMeta, YouLine } from "./XParts";
import { toXBody, XBody, xBranch, xCollege, xCompare, XExam, XMeta, X_ITEMS, XSide, loadXProfile, useXProfile } from "./xApi";

function Gate({ exam, prefix, children }: { exam: XExam; prefix: string; children: (m: XMeta) => React.ReactNode }) {
  const { meta, error, retry } = useXMeta(exam);
  if (meta) return <>{children(meta)}</>;
  return error ? <ErrorBox error={error} retry={retry} testID={`${prefix}-meta-error`} /> : <ActivityIndicator testID={`${prefix}-loading`} color={colors.muted} />;
}

const collegeOptions = (m: XMeta) => m.colleges.map(c => ({ key: String(c.id), title: c.short, sub: `${c.kind} · ${c.city} · ${c.programs} branches`, find: c.name }));

export function XCutoff({ exam, focus }: { exam: XExam; focus?: { key: string; at: number; branch?: string; category?: string } | null }) {
  return <Gate exam={exam} prefix="xcut">{m => <XCutoffBody key={`${exam}-${focus?.at ?? 0}`} m={m} start={focus ? Number(focus.key) : null} branch={focus?.branch} category={focus?.category} />}</Gate>;
}

const xLabel = (r: { branch: string; degree: string }) => `${r.branch}${r.degree ? ` (${r.degree})` : ""}`;

function XCutoffBody({ m, start, branch, category }: { m: XMeta; start: number | null; branch?: string; category?: string }) {
  const [p, set] = useXProfile(m.exam);
  // Phase 56 (REQ-1228): a college page's cut-off row: its category (gender-neutral, no PwD) and its branch first, marked
  // (after the saved details are read, or the read would put the old category back)
  useEffect(() => {
    if (category && m.categories.some((x) => x.key === category)) void loadXProfile(m.exam).then((q) => { if (q.category !== category || q.female || q.pwd) set({ category, female: false, pwd: false }); });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const [by, setBy] = useState<"college" | "branch">("college");
  const [college, setCollege] = useState<number | null>(start); // Phase 39b: the College cover's college
  const [group, setGroup] = useState<string | null>(null);
  const [picker, setPicker] = useState(false);
  const [body, setBody] = useState<XBody | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const commit = () => { const b = toXBody(m, p, false); if (typeof b === "string") { setProblem(b); return; } setProblem(null); setBody(b); };
  const base = body ?? (toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "" }, false) as XBody);
  const qc = by === "college" && college !== null ? { ...base, id: college } : null;
  const qb = by === "branch" && group ? { ...base, group } : null;
  const tc = useTarget(qc, b => xCollege(m.exam, b));
  const tb = useTarget(qb, b => xBranch(m.exam, b));
  const t = by === "college" ? tc : tb;
  const d = (by === "college" ? qc : qb) ? t.data : null;
  const options = useMemo(() => by === "college" ? collegeOptions(m) : m.groups.map(g => ({ key: g, title: g, sub: "Top 100 college-branch" })), [by, m]);
  const chosen = by === "college" ? m.colleges.find(c => c.id === college)?.short ?? null : group;
  return <>
    <Strip form title="Kiska cut off dekhna hai?" testID="xcut-form">
      <Switch prefix="xcut-by" value={by} onChange={setBy} items={[{ key: "college", label: "College se" }, { key: "branch", label: "Branch se" }]} />
      <Chooser testID="xcut-pick" label={chosen} empty={by === "college" ? "College chuno" : "Branch chuno"} onPress={() => setPicker(true)} lines={2} />
      <ProfileFields m={m} p={p} set={set} prefix="xcut" />
      <ScoreFields m={m} p={p} set={set} prefix="xcut" onSubmit={commit} />
      <T size={11.5} color={colors.custom_dim}>Score optional hai: daaloge to har row par Safe / Likely / Borderline aur aapke rounds dikhenge.</T>
      {problem ? <T testID="xcut-input-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="xcut-show" label="Cut off dikhao" busy={t.busy} onPress={commit} />
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xcut-error" />
    {d ? <Strip title={d.college?.short ?? d.group ?? ""} titleLines={2} testID="xcut-list" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : <T size={12} color={colors.muted}>{d.rows.length} rows</T>}>
      {d.you ? <YouLine r={d.you} testID="xcut-you" /> : null}
      {d.rows.length === 0 ? <T testID="xcut-empty" size={13.5} color={colors.muted}>Aapki details ke liye yahan 2026 ki koi seat nahi thi.</T> : null}
      {(branch && by === "college" ? [...d.rows.filter((r) => xLabel(r) === branch), ...d.rows.filter((r) => xLabel(r) !== branch)] : d.rows).map((r, i) => <RowCard key={r.prog} row={r} rounds={d.rounds} trend={d.trend_label}
        testID={branch && by === "college" && i === 0 && xLabel(r) === branch ? "xcut-row-focus" : `xcut-row-${i}`}
        title={by === "college" ? `${r.branch}${r.degree ? ` (${r.degree})` : ""}` : r.college ?? ""} sub={by === "college" ? r.group : `${r.branch} · ${r.kind} · ${r.place}`}>
        <Cells rounds={d.rounds} cells={r.cells} testID={`xcut-row-${i}-cells`} />
      </RowCard>)}
      <Notes notes={d.notes} />
    </Strip> : (by === "college" ? qc : qb) ? (t.error ? null : <ActivityIndicator testID="xcut-loading" color={colors.muted} />)
      : <T testID="xcut-hint" size={13} color={colors.muted}>{by === "college" ? "College chuno: uski har branch ka har round ka cut off dikhega." : "Branch chuno: us branch ke top 100 college, har round ke cut off ke saath."}</T>}
    <CollegeSearch key={by} visible={picker} title={by === "college" ? "College chuno" : "Branch chuno"} options={options}
      hint={by === "college" ? "College ka naam ya shehar likho" : "Branch likho, jaise Computer"} onPick={k => (by === "college" ? setCollege(Number(k)) : setGroup(k))}
      onClose={() => setPicker(false)} testID="xcut-pick-sheet" />
  </>;
}

export function XTarget({ exam }: { exam: XExam }) {
  return <Gate exam={exam} prefix="xtm">{m => <XTargetBody key={exam} m={m} />}</Gate>;
}

function XTargetBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [college, setCollege] = useState<number | null>(null);
  const [picker, setPicker] = useState(false);
  const [openRow, setOpenRow] = useState<number | null>(null);
  const base = toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "" }, false) as XBody;
  const q = college !== null ? { ...base, id: college } : null;
  const t = useTarget(q, b => xCollege(m.exam, b));
  const options = useMemo(() => collegeOptions(m), [m]);
  const d = q ? t.data : null;
  return <>
    <Strip form title="Aapki details" testID="xtm-profile">
      <ProfileFields m={m} p={p} set={set} prefix="xtm" />
      <Chooser testID="xtm-college" label={m.colleges.find(c => c.id === college)?.short ?? null} onPress={() => setPicker(true)} lines={2} />
      <T size={11.5} color={colors.custom_dim}>{m.exam === "adv" ? "Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par." : "Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta)."}</T>
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xtm-error" />
    {d ? <Strip title={d.college?.short ?? ""} titleLines={2} testID="xtm-list" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : undefined}>
      <T size={12.5} color={colors.muted}>{d.college?.kind} · {d.college?.city} · {d.rows.length} branches · tap karo, har round ka target</T>
      {d.rows.length === 0 ? <T testID="xtm-empty" size={13.5} color={colors.muted}>Aapki details ke liye is college mein 2026 ki koi seat nahi thi.</T> : null}
      {d.rows.map((r, i) => <RowCard key={r.prog} row={r} rounds={d.rounds} trend={d.trend_label} testID={`xtm-row-${i}`} title={`${r.branch}${r.degree ? ` (${r.degree})` : ""}`}
        sub={r.group} big={<Need need={r.need} max={m.max_marks} testID={`xtm-row-${i}-need`} />} open={openRow === r.prog} onPress={() => setOpenRow(openRow === r.prog ? null : r.prog)}>
        {openRow === r.prog ? <Cells rounds={d.rounds} cells={r.cells} need testID={`xtm-row-${i}-rounds`} /> : null}
      </RowCard>)}
      <Notes notes={d.notes} />
    </Strip> : q ? <ActivityIndicator testID="xtm-loading" color={colors.muted} />
      : <T testID="xtm-hint" size={13} color={colors.muted}>College chuno, phir har branch ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.</T>}
    <CollegeSearch visible={picker} title="College chuno" options={options} onPick={k => { setCollege(Number(k)); setOpenRow(null); }} onClose={() => setPicker(false)} testID="xtm-college-sheet" />
  </>;
}

/** College compare for JEE Advanced / WBJEE: its own exam switch, up to 3 colleges. */
export function XCompare() {
  const [exam, setExam] = useState<XExam>("adv");
  return <>
    <Switch prefix="xcmp-exam" value={exam} onChange={setExam} items={X_ITEMS} />
    <Gate exam={exam} prefix="xcmp">{m => <XCompareBody key={exam} m={m} />}</Gate>
  </>;
}

function XCompareBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [ids, setIds] = useState<number[]>([]);
  const [picker, setPicker] = useState(false);
  const base = toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "" }, false) as XBody;
  const t = useTarget(ids.length >= 2 ? { ...base, ids } : null, b => xCompare(m.exam, b));
  const options = useMemo(() => collegeOptions(m), [m]);
  const cols = ids.length >= 2 && t.data ? t.data.items : null;
  const side = (s: XSide | null | undefined, testID: string) => s ? <View testID={testID} style={{ gap: 1 }}>
    <T w="semibold" size={12.5}>{s.branch}</T>
    <T color={colors.custom_rankSilver} style={tableStyles.serif}>{fmt(s.close)}</T>
    <T size={11} color={colors.muted}>{s.label} · {s.rank_type}{s.need !== null ? ` · ${s.need}+ marks` : ""}</T>
  </View> : <Dash />;
  return <>
    <Strip form title={`${m.name} colleges`} testID="xcmp-form" right={<T w="bold" size={12} color={colors.muted}>{ids.length} / 3</T>}>
      <ProfileFields m={m} p={p} set={set} prefix="xcmp" />
      {ids.map((id, i) => <View key={id} style={{ flexDirection: "row", alignItems: "center", gap: space.sm }}>
        <T w="bold" size={14} style={{ flex: 1 }} numberOfLines={1}>{m.colleges.find(c => c.id === id)?.short}</T>
        <RemoveButton testID={`xcmp-remove-${i}`} label="Compare se hatao" onPress={() => setIds(ids.filter(x => x !== id))} />
      </View>)}
      {ids.length < 3 ? <Chooser testID="xcmp-add" label={null} empty={ids.length ? "Ek aur college jodo" : "College jodo"} onPress={() => setPicker(true)} lines={2} /> : null}
      {ids.length < 2 ? <T testID="xcmp-need" size={12.5} color={colors.muted}>Compare ke liye kam se kam 2 college chuno.</T> : null}
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xcmp-error" />
    {cols ? <Strip title="Side by side" testID="xcmp-table">
      <View style={tableStyles.table}>
        {[["head", null], ["toughest", "Sabse tough branch"], ["cs", "Computer Science"], ["easiest", "Sabse aasaan branch"], ["branches", "Branches"]].map(([key, label]) =>
          <TableRow key={key} id={`xcmp-row-${key}`} label={label} count={cols.length} tight={cols.length === 3} best={-1} cell={i => {
            const c = cols[i];
            if (c.missing) return key === "head" ? <T size={12} color={colors.error}>College nahi mila</T> : <Dash />;
            if (key === "head") return <View style={{ gap: 2 }}><T w="bold" size={13.5} numberOfLines={3}>{c.short}</T><T size={11.5} color={colors.muted}>{c.kind} · {c.city}</T></View>;
            if (key === "branches") return <T w="bold" size={13.5}>{c.branches}{c.cs_count ? ` (CS ${c.cs_count})` : ""}</T>;
            return side(c[key as "toughest" | "cs" | "easiest"], `xcmp-${key}-${i}`);
          }} />)}
      </View>
      <Notes notes={t.data!.notes} />
    </Strip> : ids.length >= 2 ? <ActivityIndicator testID="xcmp-loading" color={colors.muted} /> : null}
    <CollegeSearch visible={picker} title="College jodo" options={options} picked={new Set(ids.map(String))}
      onPick={k => setIds(ids.includes(Number(k)) ? ids.filter(x => x !== Number(k)) : [...ids, Number(k)].slice(0, 3))} onClose={() => setPicker(false)} testID="xcmp-sheet" />
  </>;
}
