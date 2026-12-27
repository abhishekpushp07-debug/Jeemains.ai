// Phase 50 (REQ-1172..1175): NEET in Rank, in the same JEELIVE look as the JEE tools: Rank's Strip forms, Switch,
// Toggle, Chooser + CollegeSearch sheet, FormButton, and the JEE Advanced / WBJEE row cards (XParts RowCard + Cells).
// - NEET Cut off: college -> course (MBBS / BDS) -> quota -> category rows (PwD rows apart) -> closing rank per round.
// - NEET College world: AIR + category -> the MCC colleges whose closing rank is at or beyond it, by quota.
// A medical college's Admission row opens Cut off here with its college, quota and category preselected (focus).
import React, { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Linking, StyleSheet, View } from "react-native";
import { ErrorBox, Press, T } from "@/src/jl/components/ui";
import { rankColors as colors, radius, space } from "@/src/jl/theme";
import { Tag as Chance } from "./api";
import { NumberField, Strip, Switch, Toggle } from "./controls";
import { CollegeSearch } from "./CollegeSearch";
import { Chooser, useTarget } from "./TargetMarks";
import { FormButton } from "./accent";
import { Cells, Notes, RowCard } from "./XParts";
import type { XCell, XRow } from "./xApi";
import { catLabel, CAT_LABEL, fmtRank, NeetFocus, NeetMeta, neetCutoff, neetMeta, NeetRound, neetWorld, savedRank, useNeetProfile } from "./neetApi";

const CATS = ["Open", "EWS", "OBC", "SC", "ST"];
const COURSES = [{ key: "MBBS", label: "MBBS" }, { key: "BDS", label: "BDS" }];
const QUOTA_SHORT: Record<string, string> = { "All India": "All India (AIQ)", "Open Seat Quota": "Open Seat (AIQ)", "Deemed/Paid Seats Quota": "Deemed / paid", "Non-Resident Indian": "NRI",
  "Foreign Country Quota": "Foreign national", "Employees State Insurance Scheme(ESI)": "ESI", "Internal -Puducherry UT Domicile": "Puducherry UT" };
const qLabel = (q: string) => QUOTA_SHORT[q] ?? q;
const OPEN_TO_ALL = ["All India", "Open Seat Quota", "Deemed/Paid Seats Quota"]; // the rest need their own eligibility (NRI, ESI, minority, domicile ...)

function useMeta() {
  const [m, setM] = useState<NeetMeta | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tries, setTries] = useState(0);
  useEffect(() => { setError(null); neetMeta().then(setM).catch((e) => setError(e.message)); }, [tries]);
  return { m, error, retry: () => setTries((t) => t + 1) };
}

/** A round-by-round row in the JEE Advanced / WBJEE card: cells light up when the saved AIR is inside that round. */
function toRow(rounds: NeetRound[], cells: Record<string, number>, rank: number | null, extra: Partial<XRow>): { row: XRow; cells: XCell[]; labels: string[] } {
  const shown = rounds.filter((r) => cells[r.key] !== undefined);
  const xc: XCell[] = shown.map((r) => ({ open: null, close: cells[r.key], in: rank !== null && rank <= cells[r.key], mine: null, hi: rank !== null && rank <= cells[r.key] * 0.8 ? cells[r.key] : null, need: null }));
  const last = shown[shown.length - 1];
  const best = Math.max(...shown.map((r) => cells[r.key]));
  const tag: Chance | null = rank === null ? null : rank <= best * 0.8 ? "safe" : rank <= best ? "likely" : rank <= best * 1.1 ? "borderline" : null;
  return { row: { prog: 0, branch: "", degree: "", group: "", path: "MCC 2025", rank_type: "NEET AIR", cells: xc, final: { label: last?.label ?? "", close: last ? cells[last.key] : 0 },
    y25: null, need: null, tag, first_in: null, ...extra }, cells: xc, labels: shown.map((r) => r.label) };
}

export function NeetCutoff({ focus }: { focus?: NeetFocus | null }) {
  const { m, error, retry } = useMeta();
  if (!m) return error ? <ErrorBox error={error} retry={retry} testID="neet-cut-meta-error" /> : <ActivityIndicator testID="neet-cut-loading" color={colors.muted} />;
  return <NeetCutoffBody key={focus?.at ?? 0} m={m} focus={focus ?? null} />;
}

function NeetCutoffBody({ m, focus }: { m: NeetMeta; focus: NeetFocus | null }) {
  const [p] = useNeetProfile();
  const [id, setId] = useState<string | null>(focus?.id ?? null);
  const [course, setCourse] = useState<string>("MBBS");
  const [quota, setQuota] = useState<string | null>(focus?.quota ?? null);
  const [cat, setCat] = useState<string>(focus ? focus.category.replace(/-PwD$/, "") : p.category);
  const [pwd, setPwd] = useState<boolean>(focus ? focus.category.endsWith("-PwD") : p.pwd);
  const [picker, setPicker] = useState(false);
  const t = useTarget(id ? { id, course } : null, neetCutoff);
  const d = id && t.data && t.data.institute.id === id && t.data.course === course ? t.data : null;
  const q = d ? d.quotas.find((x) => x.quota === quota) ?? d.quotas[0] : null;
  const rank = savedRank(p);
  const options = useMemo(() => m.institutes.filter((i) => i.courses.includes(course)).map((i) => ({ key: i.id, title: i.name, sub: i.state ?? "MCC", find: i.name })), [m, course]);
  const chosen = m.institutes.find((i) => i.id === id)?.name ?? null;
  const want = pwd ? `${cat}-PwD` : cat;
  const rows = q ? [...q.rows].sort((a, b) => Number(b.category === want) - Number(a.category === want)) : [];
  return <>
    <Strip form title="Kiska cut off dekhna hai?" testID="neet-cut-form">
      <Switch prefix="neet-cut-course" value={course} onChange={(c) => {
        setCourse(c); setQuota(null);
        if (id && !m.institutes.find((i) => i.id === id)?.courses.includes(c)) setId(null); // that college has no seats in this course
      }} items={COURSES} />
      <Chooser testID="neet-cut-pick" label={chosen} empty="College chuno" onPress={() => setPicker(true)} lines={2} />
      <View style={styles.wrap}>
        {CATS.map((c) => <Toggle key={c} testID={`neet-cut-cat-${c}`} label={CAT_LABEL[c]} on={cat === c} onPress={() => setCat(c)} />)}
        <Toggle testID="neet-cut-pwd" label="PwD" on={pwd} onPress={() => setPwd(!pwd)} />
      </View>
      <T size={11.5} color={colors.custom_dim}>MCC 2025 ke har round ki closing AIR (Round 1, 2, 3, Stray). PwD rows alag. State quota (85 %) neeche alag dikhaya hai.</T>
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="neet-cut-error" />
    {d && !q ? <T testID="neet-cut-none" size={13} color={colors.muted}>{`${d.institute.name}: MCC ${d.year} mein ${course} seats nahi mili.`}</T> : null}
    {d && q ? <Strip title={d.institute.name} titleLines={2} testID="neet-cut-list" right={t.busy ? <ActivityIndicator size="small" color={colors.muted} /> : <T size={12} color={colors.muted}>{`${course} · ${d.year}`}</T>}>
      {d.quotas.length > 1 ? <View style={styles.wrap}>
        {d.quotas.map((x) => <Toggle key={x.quota} testID={`neet-cut-quota-${x.quota.replace(/[^A-Za-z]/g, "")}`} label={qLabel(x.quota)} on={x.quota === q.quota} onPress={() => setQuota(x.quota)} />)}
      </View> : <T size={12.5} color={colors.muted}>{qLabel(q.quota)}</T>}
      {rank ? <T testID="neet-cut-you" size={12.5} color={colors.custom_softText}>{`Aapka NEET AIR ${fmtRank(rank)}: hara box = us round mein aap andar.`}</T> : null}
      {rows.map((r, i) => {
        const cells = Object.fromEntries(Object.entries(r.cells).map(([k, v]) => [k, v.close]));
        const x = toRow(d.rounds, cells, rank, {});
        const on = r.category === want;
        return <View key={r.category} style={on ? styles.picked : undefined} testID={on ? "neet-cut-picked" : undefined}>
          <RowCard row={x.row} rounds={x.labels} trend="" testID={`neet-cut-row-${r.category}`} title={catLabel(r.category)}
            sub={`${qLabel(q.quota)} · ${seatLine(d.rounds, r.cells)}`}>
            <Cells rounds={x.labels} cells={x.cells} testID={`neet-cut-row-${r.category}-cells`} />
          </RowCard>
        </View>;
      })}
      {d.state_quota ? <StateQuota text={d.state_quota.text} url={d.state_quota.url} testID="neet-cut-state" /> : null}
      <Notes notes={d.notes ?? []} />
    </Strip> : id ? (t.error || d ? null : <ActivityIndicator testID="neet-cut-busy" color={colors.muted} />)
      : <T testID="neet-cut-hint" size={13} color={colors.muted}>College chuno: har quota aur category ki MCC 2025 closing AIR, round by round.</T>}
    <CollegeSearch visible={picker} title="College chuno" options={options} hint="College ka naam ya shehar likho" onPick={(k) => { setId(k); setQuota(null); }} onClose={() => setPicker(false)} testID="neet-cut-pick-sheet" />
  </>;
}

/** The seats allotted in the first round this row has (as the college tab says). */
const seatLine = (rounds: NeetRound[], cells: Record<string, { seats: number }>) => {
  const r = rounds.find((x) => cells[x.key]);
  return r ? `${cells[r.key].seats} seats allotted in ${r.label}` : "";
};

function StateQuota({ text, url, testID }: { text: string; url?: string | null; testID: string }) {
  return url ? <Press testID={testID} onPress={() => void Linking.openURL(url)} accessibilityRole="link" style={styles.state}>
    <T w="bold" size={12.5}>{text}</T><T size={11.5} color={colors.custom_softText}>{url.replace(/^https?:\/\/(www\.)?/, "")}</T>
  </Press> : <View testID={testID} style={styles.state}><T w="bold" size={12.5}>{text}</T></View>;
}

const PAGE = 10;
export function NeetWorld() {
  const [p, setP] = useNeetProfile();
  const [text, setText] = useState(p.rank);
  const [problem, setProblem] = useState<string | null>(null);
  const [q, setQ] = useState<{ rank: number; category: string; pwd: boolean; course: string } | null>(null);
  const [more, setMore] = useState<Record<string, number>>({});
  useEffect(() => { setText(p.rank); }, [p.rank]);
  const t = useTarget(q, neetWorld);
  const show = () => {
    const n = Number(text.trim());
    if (!/^\d{1,7}$/.test(text.trim()) || n < 1) { setProblem("NEET AIR: 1 se upar poora ank daalo."); return; }
    setProblem(null); setP({ rank: String(n) }); setMore({});
    setQ({ rank: n, category: p.category, pwd: p.pwd, course: p.course });
  };
  const d = q ? t.data : null;
  return <>
    <Strip form title="Apna NEET rank daalo" testID="neet-world-form">
      <Switch prefix="neet-world-course" value={p.course} onChange={(c) => setP({ course: c })} items={COURSES} />
      <View style={styles.wrap}>
        <NumberField testID="neet-world-rank" label="NEET AIR" value={text} onChange={(v) => { setText(v); setProblem(null); }} placeholder="e.g. 25000" max={7} onSubmit={show} />
      </View>
      <View style={styles.wrap}>
        {CATS.map((c) => <Toggle key={c} testID={`neet-world-cat-${c}`} label={CAT_LABEL[c]} on={p.category === c} onPress={() => setP({ category: c })} />)}
        <Toggle testID="neet-world-pwd" label="PwD" on={p.pwd} onPress={() => setP({ pwd: !p.pwd })} />
      </View>
      <T size={11.5} color={colors.custom_dim}>Aapki category aur General (Open) seats, MCC 2025 ke kisi bhi round mein jahan closing AIR aapke rank ya usse peeche thi. {"Rank save ho jata hai: college pages par \"Your chance\" dikhega."}</T>
      {problem ? <T testID="neet-world-error-text" w="semibold" size={13} color={colors.error}>{problem}</T> : null}
      <FormButton testID="neet-world-show" label="Colleges dikhao" busy={t.busy} onPress={show} />
    </Strip>
    <ErrorBox error={t.error ?? undefined} retry={t.retry} testID="neet-world-error" />
    {d ? <View testID="neet-world-list" style={{ gap: space.lg }}>
      {d.groups.length === 0 ? <T testID="neet-world-empty" size={13.5} color={colors.muted}>Is rank par MCC 2025 mein koi seat nahi mili.</T> : null}
      {d.groups.map((g, gi) => {
        const n = more[g.quota] ?? PAGE;
        return <Strip key={g.quota} title={qLabel(g.quota)} titleLines={2} testID={`neet-world-group-${gi}`} right={<T size={12} color={colors.muted}>{`${g.total} colleges`}</T>}>
          {OPEN_TO_ALL.includes(g.quota) ? null : <T testID={`neet-world-group-${gi}-special`} size={12} color={colors.custom_softText}>Is quota ki apni eligibility hai (MCC rules): sabke liye nahi.</T>}
          {g.items.slice(0, n).map((it, i) => {
            const x = toRow(d.rounds, it.cells, d.rank, {});
            return <RowCard key={`${it.id}-${it.category}`} row={x.row} rounds={x.labels} trend="" testID={`neet-world-${gi}-${i}`} title={it.name} sub={`${it.state ?? "MCC"} · ${catLabel(it.category)} seat · pehli baar ${it.first_in}`}>
              <Cells rounds={x.labels} cells={x.cells} testID={`neet-world-${gi}-${i}-cells`} />
            </RowCard>;
          })}
          {g.items.length > n ? <Press testID={`neet-world-more-${gi}`} onPress={() => setMore({ ...more, [g.quota]: n + PAGE })} style={styles.more} accessibilityRole="button">
            <T w="bold" size={14}>{`Aur dikhao (${g.items.length - n} baaki${g.total > g.items.length ? `, top ${g.items.length} of ${g.total}` : ""})`}</T>
          </Press> : null}
        </Strip>;
      })}
      <StateQuota text={d.state_quota} testID="neet-world-state" />
      <Notes notes={d.notes} />
    </View> : q ? (t.error ? null : <ActivityIndicator testID="neet-world-busy" color={colors.muted} />) : null}
  </>;
}

const styles = StyleSheet.create({
  wrap: { flexDirection: "row", flexWrap: "wrap", gap: space.sm, alignItems: "center" },
  picked: { borderRadius: 18, borderWidth: 2, borderColor: colors.custom_rankSilver, padding: 2 },
  state: { gap: 2, padding: space.md, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_cardRaised, minHeight: 44, justifyContent: "center" },
  more: { minHeight: 48, borderRadius: radius.pill, borderWidth: 1, borderColor: colors.custom_cardLineStrong, alignItems: "center", justifyContent: "center" },
});
