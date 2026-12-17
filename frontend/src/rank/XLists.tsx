// JEE Advanced and WBJEE in Cut off, Target marks and College compare.
// Cut off: one college's every branch, or one branch's 100 most wanted college-branches, round by round (a score adds the chance).
// Target marks: one college, every branch: the marks its 2026 closing rank needed, round by round.
// College compare: 2-3 colleges side by side for the student's seat path (toughest, Computer Science, easiest branch).
import React, { useMemo, useState } from "react";
import { ActivityIndicator, View } from "react-native";
import { ErrorBox, T } from "@/src/components/ui";
import { rankColors as colors, space } from "@/src/theme";
import { fmt } from "./api";
import { RemoveButton, Strip, Switch } from "./controls";
import { CollegeSearch } from "./CollegeSearch";
import { Chooser, useTarget } from "./TargetMarks";
import { FormButton } from "./accent";
import { Dash, TableRow, tableStyles } from "./compareKit";
import { Cells, Need, Notes, ProfileFields, RowCard, ScoreFields, useXMeta, YouLine } from "./XParts";
import { countOf, groupSub, toXBody, unitOf, XBody, xBranch, xCollege, xCompare, XExam, XMeta, X_ITEMS, XSide, useXProfile } from "./xApi";

function Gate({ exam, prefix, children }: { exam: XExam; prefix: string; children: (m: XMeta) => React.ReactNode }) {
  const { meta, error, retry } = useXMeta(exam);
  if (meta) return <>{children(meta)}</>;
  return error ? <ErrorBox error={error} retry={retry} testID={`${prefix}-meta-error`} /> : <ActivityIndicator testID={`${prefix}-loading`} color={colors.muted} />;
}

const collegeOptions = (m: XMeta) => m.colleges.map(c => ({ key: String(c.id), title: c.short, sub: `${c.kind} · ${c.city} · ${countOf(m.exam, c.programs ?? 0)}`, find: c.name }));

export function XCutoff({ exam }: { exam: XExam }) {
  return <Gate exam={exam} prefix="xcut">{m => <XCutoffBody key={exam} m={m} />}</Gate>;
}

function XCutoffBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [by, setBy] = useState<"college" | "branch">("college");
  const [college, setCollege] = useState<number | null>(null);
  const [group, setGroup] = useState<string | null>(null);
  const [picker, setPicker] = useState(false);
  const [body, setBody] = useState<XBody | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  const commit = () => { const b = toXBody(m, p, false); if (typeof b === "string") { setProblem(b); return; } setProblem(null); setBody(b); };
  const base = body ?? (toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "", stateRank: "" }, false) as XBody);
  const qc = by === "college" && college !== null ? { ...base, id: college } : null;
  const qb = by === "branch" && group ? { ...base, group } : null;
  const tc = useTarget(qc, b => xCollege(m.exam, b));
  const tb = useTarget(qb, b => xBranch(m.exam, b));
  const t = by === "college" ? tc : tb;
  const d = (by === "college" ? qc : qb) ? t.data : null;
  const options = useMemo(() => by === "college" ? collegeOptions(m) : m.groups.map(g => ({ key: g, title: g, sub: "Top 100 college" })), [by, m]);
  const chosen = by === "college" ? m.colleges.find(c => c.id === college)?.short ?? null : group;
  const u = unitOf(m.exam);
  return <>
    <Strip form title="Kiska cut off dekhna hai?" testID="xcut-form">
      <Switch prefix="xcut-by" value={by} onChange={setBy} items={[{ key: "college", label: "College se" }, { key: "branch", label: `${u.One} se` }]} />
      <Chooser testID="xcut-pick" label={chosen} empty={by === "college" ? "College chuno" : `${u.One} chuno`} onPress={() => setPicker(true)} />
      <ProfileFields m={m} p={p} set={set} prefix="xcut" />
      <ScoreFields m={m} p={p} set={set} prefix="xcut" onSubmit={commit} />
      <T size={11.5} color={colors.custom_dim}>Score optional hai: daaloge to har row par Safe / Likely / Borderline aur aapke rounds dikhenge.</T>
      {problem ? <T testID="xcut-input-error" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="xcut-show" label="Cut off dikhao" busy={t.busy} onPress={commit} />
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xcut-error" />
    {d ? <Strip title={d.college?.short ?? d.group ?? ""} testID="xcut-list" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : <T size={12} color={colors.muted}>{d.rows.length} rows</T>}>
      {d.you ? <YouLine r={d.you} testID="xcut-you" /> : null}
      {d.rows.length === 0 ? <T testID="xcut-empty" size={13.5} color={colors.muted}>Aapki details ke liye yahan 2026 ki koi seat nahi thi.</T> : null}
      {d.rows.map((r, i) => <RowCard key={r.prog} row={r} rounds={d.rounds} trend={d.trend_label} testID={`xcut-row-${i}`}
        title={by === "college" ? `${r.branch}${r.degree ? ` (${r.degree})` : ""}` : r.college ?? ""} sub={by === "college" ? groupSub(r) : `${r.branch} · ${r.kind} · ${r.place}`}>
        <Cells rounds={d.rounds} cells={r.cells} testID={`xcut-row-${i}-cells`} />
      </RowCard>)}
      <Notes notes={d.notes} />
    </Strip> : (by === "college" ? qc : qb) ? (t.error ? null : <ActivityIndicator testID="xcut-loading" color={colors.muted} />)
      : <T testID="xcut-hint" size={13} color={colors.muted}>{by === "college" ? `College chuno: uske har ${u.one} ka har round ka cut off dikhega.` : `${u.One} chuno: us ${u.one} ke top 100 college, har round ke cut off ke saath.`}</T>}
    <CollegeSearch key={by} visible={picker} title={by === "college" ? "College chuno" : `${u.One} chuno`} options={options}
      hint={by === "college" ? "College ka naam ya shehar likho" : m.exam === "neet" ? "MBBS ya BDS" : "Branch likho, jaise Computer"} onPick={k => (by === "college" ? setCollege(Number(k)) : setGroup(k))}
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
  const base = toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "", stateRank: "" }, false) as XBody;
  const q = college !== null ? { ...base, id: college } : null;
  const t = useTarget(q, b => xCollege(m.exam, b));
  const options = useMemo(() => collegeOptions(m), [m]);
  const d = q ? t.data : null;
  return <>
    <Strip form title="Aapki details" testID="xtm-profile">
      <ProfileFields m={m} p={p} set={set} prefix="xtm" />
      <Chooser testID="xtm-college" label={m.colleges.find(c => c.id === college)?.short ?? null} onPress={() => setPicker(true)} />
      <T size={11.5} color={colors.custom_dim}>{m.exam === "adv" ? "Marks = JEE (Advanced) 2026 ki official report se, us list ki closing rank par."
        : m.exam === "neet" ? "Marks = NTA NEET (UG) 2026 ke official numbers se andaaza, us seat ki closing AIR par."
        : "Marks = 3 public analyses ka beech wala andaaza (WBJEEB marks-rank publish nahi karta)."}</T>
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xtm-error" />
    {d ? <Strip title={d.college?.short ?? ""} testID="xtm-list" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : undefined}>
      <T size={12.5} color={colors.muted}>{d.college?.kind} · {d.college?.city} · {countOf(m.exam, d.rows.length)} · tap karo, har round ka target</T>
      {d.rows.length === 0 ? <T testID="xtm-empty" size={13.5} color={colors.muted}>Aapki details ke liye is college mein 2026 ki koi seat nahi thi.</T> : null}
      {d.rows.map((r, i) => <RowCard key={r.prog} row={r} rounds={d.rounds} trend={d.trend_label} testID={`xtm-row-${i}`} title={`${r.branch}${r.degree ? ` (${r.degree})` : ""}`}
        sub={groupSub(r)} big={<Need need={r.need} max={m.max_marks} testID={`xtm-row-${i}-need`} />} open={openRow === r.prog} onPress={() => setOpenRow(openRow === r.prog ? null : r.prog)}>
        {openRow === r.prog ? <Cells rounds={d.rounds} cells={r.cells} need testID={`xtm-row-${i}-rounds`} /> : null}
      </RowCard>)}
      <Notes notes={d.notes} />
    </Strip> : q ? <ActivityIndicator testID="xtm-loading" color={colors.muted} />
      : <T testID="xtm-hint" size={13} color={colors.muted}>{`College chuno, phir har ${unitOf(m.exam).one} ke liye dikhega ki 2026 ki closing rank ke liye lagbhag kitne marks chahiye the.`}</T>}
    <CollegeSearch visible={picker} title="College chuno" options={options} onPick={k => { setCollege(Number(k)); setOpenRow(null); }} onClose={() => setPicker(false)} testID="xtm-college-sheet" />
  </>;
}

/** College compare: JEE Advanced / WBJEE with its own exam switch, or one fixed exam (NEET's tab); up to 3 colleges. */
export function XCompare({ exam: fixed }: { exam?: XExam } = {}) {
  const [exam, setExam] = useState<XExam>(fixed ?? "adv");
  return <>
    {fixed ? null : <Switch prefix="xcmp-exam" value={exam} onChange={setExam} items={X_ITEMS} />}
    <Gate exam={exam} prefix="xcmp">{m => <XCompareBody key={exam} m={m} />}</Gate>
  </>;
}

function XCompareBody({ m }: { m: XMeta }) {
  const [p, set] = useXProfile(m.exam);
  const [ids, setIds] = useState<number[]>([]);
  const [picker, setPicker] = useState(false);
  const base = toXBody(m, { ...p, marks: "", rank: "", catRank: "", pwdRank: "", jeeRank: "", stateRank: "" }, false) as XBody;
  const t = useTarget(ids.length >= 2 ? { ...base, ids } : null, b => xCompare(m.exam, b));
  const options = useMemo(() => collegeOptions(m), [m]);
  const cols = ids.length >= 2 && t.data ? t.data.items : null;
  const side = (s: XSide | null | undefined, testID: string) => s ? <View testID={testID} style={{ gap: 1 }}>
    <T w="semibold" size={12.5} numberOfLines={3}>{s.branch}</T>
    <T color={colors.custom_rankSilver} style={tableStyles.serif}>{fmt(s.close)}</T>
    <T size={11} color={colors.muted}>{s.label} · {s.rank_type}{s.need !== null ? ` · ${s.need}+ marks` : ""}</T>
  </View> : <Dash />;
  const many = unitOf(m.exam).many.replace(/^./, ch => ch.toUpperCase());
  // NEET: a college is mostly one course, so the rows are the seat path, round 1 against the last round, and last year.
  const rows = m.exam === "neet"
    ? [["head", null], ["path", "Aapka seat path"], ["first", "Pehla round"], ["final", "Aakhri round"], ["y25", m.trend_label], ["branches", many]]
    : [["head", null], ["toughest", `Sabse tough ${unitOf(m.exam).one}`], ["cs", m.headline ?? "Computer Science"], ["easiest", `Sabse aasaan ${unitOf(m.exam).one}`], ["branches", many]];
  return <>
    <Strip form title={`${m.name} colleges`} testID="xcmp-form" right={<T w="bold" size={12} color={colors.muted}>{ids.length} / 3</T>}>
      <ProfileFields m={m} p={p} set={set} prefix="xcmp" />
      {ids.map((id, i) => <View key={id} style={{ flexDirection: "row", alignItems: "center", gap: space.sm }}>
        <T w="bold" size={14} style={{ flex: 1 }} numberOfLines={2}>{m.colleges.find(c => c.id === id)?.short}</T>
        <RemoveButton testID={`xcmp-remove-${i}`} label="Compare se hatao" onPress={() => setIds(ids.filter(x => x !== id))} />
      </View>)}
      {ids.length < 3 ? <Chooser testID="xcmp-add" label={null} empty={ids.length ? "Ek aur college jodo" : "College jodo"} onPress={() => setPicker(true)} /> : null}
      {ids.length < 2 ? <T testID="xcmp-need" size={12.5} color={colors.muted}>Compare ke liye kam se kam 2 college chuno.</T> : null}
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="xcmp-error" />
    {cols ? <Strip title="Side by side" testID="xcmp-table">
      <View style={tableStyles.table}>
        {rows.map(([key, label]) =>
          <TableRow key={key} id={`xcmp-row-${key}`} label={label} count={cols.length} tight={cols.length === 3} best={-1} cell={i => {
            const c = cols[i];
            if (c.missing) return key === "head" ? <T size={12} color={colors.error}>College nahi mila</T> : <Dash />;
            if (key === "head") return <View style={{ gap: 2 }}><T w="bold" size={cols.length === 3 ? 12.5 : 13.5} numberOfLines={5}>{c.short}</T><T size={11.5} color={colors.muted}>{c.kind} · {c.city}</T></View>;
            if (key === "branches") return <T w="bold" size={13.5}>{c.branches}{c.cs_count && m.exam !== "neet" ? ` (CS ${c.cs_count})` : ""}</T>;
            if (key === "path") return c.path ? <T testID={`xcmp-path-${i}`} size={cols.length === 3 ? 11 : 12} numberOfLines={7}>{c.path}</T> : <Dash />;
            if (key === "y25") return c.y25 ? <T testID={`xcmp-y25-${i}`} color={colors.custom_rankSilver} style={tableStyles.serif}>{fmt(c.y25)}</T> : <Dash />;
            return side(c[key as "toughest" | "cs" | "easiest" | "first" | "final"], `xcmp-${key}-${i}`);
          }} />)}
      </View>
      <Notes notes={t.data!.notes} />
    </Strip> : ids.length >= 2 ? <ActivityIndicator testID="xcmp-loading" color={colors.muted} /> : null}
    <CollegeSearch visible={picker} title="College jodo" options={options} picked={new Set(ids.map(String))}
      onPick={k => setIds(ids.includes(Number(k)) ? ids.filter(x => x !== Number(k)) : [...ids, Number(k)].slice(0, 3))} onClose={() => setPicker(false)} testID="xcmp-sheet" />
  </>;
}
