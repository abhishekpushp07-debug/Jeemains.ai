// Phase 112 (REQ-11201..11209): NEET state quota (85 %) in Rank, on medical college pages and in Compare.
// Data comes per state, lazily, filtered by course + the student's seat type, so one view is a few KB. A state whose official
// 2025 data isn't verified shows "Not published" with its official link - never an estimate. Rank wording ("AIR" / "State
// merit rank") is the source's own and is never converted.
import React, { useEffect, useState } from "react";
import { ActivityIndicator, Linking, ScrollView, StyleSheet, View } from "react-native";

import { Press, T } from "@/src/jl/components/ui";
import { rankColors as colors, radius, space } from "@/src/jl/theme";
import { fmtRank, savedRank, useNeetProfile } from "./neetApi";

const BASE = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/rank/neet/state`;
export type StateMeta = { year: number; label: string; other_link: string; states: { code: string; name: string; body: string; link: string; on: boolean; reason?: string }[] };
type Row = [string, string, string, string, string, number, number, number];
type View_ = { status: "ok"; state: string; name: string; body: string; label: string; rank_label: string; rule: string; rounds: { key: string; label: string }[];
  source: { title: string; url: string; printed_on?: string }; domicile: { text: string; source: string; note?: string }; categories: string[]; rows: Row[];
  colleges: Record<string, { official: string; id: string | null; course: string }> } | { status: "not_published"; state: string | null; name?: string; body?: string; link: string; note: string };

let metaP: Promise<StateMeta> | null = null;
export const stateMeta = () => (metaP ??= fetch(`${BASE}/meta`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); }).catch((e) => { metaP = null; throw e; }));
const viewCache = new Map<string, Promise<View_>>();
export const stateView = (state: string, course: string, category?: string) => {
  const k = `${state}|${course}|${category ?? ""}`;
  if (!viewCache.has(k)) viewCache.set(k, fetch(`${BASE}?state=${state}&course=${course}${category ? `&category=${encodeURIComponent(category)}` : ""}`).then((r) => {
    if (!r.ok) throw new Error(String(r.status)); return r.json();
  }).catch((e) => { viewCache.delete(k); throw e; }));
  return viewCache.get(k)!;
};
export const collegeStates = (id: string) => fetch(`${BASE}/college/${encodeURIComponent(id)}`).then((r) => r.json() as Promise<{ states: { state: string; name: string; label: string; rank_label: string; official_name: string; rows: Row[]; rounds: { key: string; label: string }[] }[] }>);

/** The picker: 9 states + Other, remembered with the student's NEET profile. */
export function StatePicker() {
  const [p, set] = useNeetProfile();
  const [m, setM] = useState<StateMeta | null>(null);
  useEffect(() => { void stateMeta().then(setM).catch(() => setM(null)); }, []);
  if (!m) return null;
  const opts = [...m.states.map((s) => ({ code: s.code, name: s.name })), { code: "OTHER", name: "Other" }];
  return <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-picker">
    {opts.map((o) => {
      const on = (p.state || "") === o.code;
      return <Press key={o.code} testID={`neet-state-${o.code}`} accessibilityState={{ selected: on }} hitSlop={4} onPress={() => set({ state: on ? "" : o.code })}
        style={[styles.chip, { borderColor: on ? colors.brand : colors.border }]}>
        <T size={13} w="medium" color={on ? colors.onSurface : colors.muted}>{o.name}</T>
      </Press>;
    })}
  </ScrollView>;
}

/** Beside the MCC results: "State quota 85 % · <body> · 2025" for the picked state, the student's seat type, their rank. */
export function StateQuotaSection() {
  const [p] = useNeetProfile();
  const [m, setM] = useState<StateMeta | null>(null);
  const [cats, setCats] = useState<Record<string, string>>({}); // the seat type per state ("" = the state's own default: MH OPEN, BR UR · GENERAL)
  const [v, setV] = useState<View_ | null>(null);
  const [err, setErr] = useState(false);
  const [tries, setTries] = useState(0);
  useEffect(() => { void stateMeta().then(setM).catch(() => setErr(true)); }, []);
  const st = p.state && p.state !== "OTHER" ? p.state : "";
  const cat = cats[st] ?? "";
  const setCat = (c: string) => setCats((x) => ({ ...x, [st]: c }));
  useEffect(() => {
    if (!st) { setV(null); return; }
    let live = true; // an answer for an earlier state / seat type never lands (iteration 98)
    setV(null); setErr(false);
    void stateView(st, p.course || "MBBS", cat).then((r) => {
      if (!live) return;
      if (!cat && r.status === "ok") { const d = seatOrder(r.categories)[0]; if (d) { setCats((x) => ({ ...x, [st]: d })); return; } } // first answer: the state's default, then ask for it
      setV(r);
    }).catch(() => { if (live) setErr(true); });
    return () => { live = false; };
  }, [st, p.course, cat, tries]);
  const rank = savedRank(p);
  const s = m?.states.find((x) => x.code === st);
  return <View testID="neet-state-section" style={[styles.card, { borderColor: colors.border, backgroundColor: colors.surface }]}>
    <T size={16} w="bold">State quota 85 %</T>
    <T size={12.5} color={colors.muted}>Apna state chuno. {"Sirf official 2025 counselling data, warna \"Not published\"."}</T>
    <StatePicker />
    {p.state === "OTHER" ? <NotPublished testID="neet-state-other" note="Baaki states ka State quota data hum abhi nahi dikhate." link={m?.other_link ?? "https://mcc.nic.in/"} /> : null}
    {st && err ? <Press testID="neet-state-retry" onPress={() => setTries((n) => n + 1)} style={styles.retry}>
      <T size={13} color={colors.muted}>Internet nahi mil raha. Retry dabao.</T></Press> : null}
    {st && !v && !err ? <ActivityIndicator testID="neet-state-loading" color={colors.brand} /> : null}
    {v && v.status === "not_published" ? <NotPublished testID="neet-state-not-published" note={v.note} link={v.link} head={s ? `${s.name} · ${s.body}` : undefined} /> : null}
    {v && v.status === "ok" ? <StateRows v={v} rank={rank} cat={cat} setCat={setCat} /> : null}
  </View>;
}

function StateRows({ v, rank, cat, setCat }: { v: Extract<View_, { status: "ok" }>; rank: number | null; cat: string; setCat: (c: string) => void }) {
  const [more, setMore] = useState(false);
  const [allSeats, setAllSeats] = useState(false);
  const rows = [...v.rows].sort((a, b) => a[5] - b[5]);
  const fits = rank ? rows.filter((r) => r[5] >= rank) : rows;
  return <View style={styles.gap} testID="neet-state-results">
    <T testID="neet-state-label" size={13} w="medium">{v.label}</T>
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-categories">
      {seatOrder(v.categories).filter((c, i, all) => allSeats || MAIN.includes(c) || c === cat || !all.some((x) => MAIN.includes(x))).map((c) => <Press key={c} testID={`neet-state-cat-${c.replace(/\W+/g, "-")}`} hitSlop={4} onPress={() => setCat(c)}
        style={[styles.chip, { borderColor: c === cat ? colors.brand : colors.border }]}><T size={12.5} color={c === cat ? colors.onSurface : colors.muted}>{c}</T></Press>)}
      {!allSeats && v.categories.some((c) => !MAIN.includes(c)) ? <Press testID="neet-state-cat-more" hitSlop={4} onPress={() => setAllSeats(true)} style={[styles.chip, { borderColor: colors.border }]}><T size={12.5} color={colors.info}>More seat types</T></Press> : null}
    </ScrollView>
    <T size={12} color={colors.muted}>{rank ? `Tumhara ${v.rank_label} ${fmtRank(rank)} · ${fits.length} college(s) jinka closing ${v.rank_label} isse upar tha` : `Closing ${v.rank_label} (${v.rounds.map((r) => r.label).join(", ")}) · apna rank daalo to apne colleges dikhenge`}</T>
    {(rank ? fits : rows).slice(0, more ? undefined : 40).map((r) => {
      const c = v.colleges[r[0]];
      return <View key={`${r[0]}-${r[3]}-${r[4]}`} testID={`neet-state-row-${r[0]}`} style={[styles.row, { borderColor: colors.border }]}>
        <View style={styles.flex}><T size={13.5} w="medium" numberOfLines={2}>{c?.official ?? r[0]}</T><T size={11.5} color={colors.muted}>{r[1]} · {r[2]} · {r[3]} · {r[4]}</T></View>
        <View style={styles.right}><T size={11} color={colors.muted}>Closing {v.rank_label}</T><T testID={`neet-state-close-${r[0]}`} size={14} w="bold">{fmtRank(r[5])}</T></View>
      </View>;
    })}
    {!more && (rank ? fits : rows).length > 40 ? <Press testID="neet-state-more" onPress={() => setMore(true)} style={styles.retry}><T size={13} color={colors.info}>Sab {(rank ? fits : rows).length} dikhao</T></Press> : null}
    {rank && !fits.length ? <T testID="neet-state-none" size={13} color={colors.muted}>Is seat type me Round 1 ka koi closing {v.rank_label} tumhare rank tak nahi gaya.</T> : null}
    <T size={11} color={colors.muted}>{v.rule}</T>
    <T size={11} color={colors.muted}>Domicile: “{v.domicile.text}”</T>
    <Press testID="neet-state-source" accessibilityRole="link" onPress={() => void Linking.openURL(v.source.url)}><T size={11} color={colors.info}>Source: {v.source.title}{v.source.printed_on ? ` (${v.source.printed_on})` : ""}</T></Press>
  </View>;
}

// Main seat types first (the list's own codes), then the women / hilly-area / defence / PwD variants - never a hidden OPEN.
const MAIN = ["OPEN", "OBC", "SEBC", "SC", "ST", "EWS", "VJA", "NTB", "NTC", "NTD", "OPEN (W)", "OBC (W)", "SC (W)", "ST (W)",
  "UR · GENERAL", "BC · GENERAL", "EBC · GENERAL", "SC · GENERAL", "ST · GENERAL", "EWS · GENERAL", "UR · FEMALE"]; // + Bihar (category · seat type, as printed)
function seatOrder(cats: string[]) {
  const main = MAIN.filter((c) => cats.includes(c));
  return [...main, ...cats.filter((c) => !main.includes(c))];
}

function NotPublished({ note, link, head, testID }: { note: string; link: string; head?: string; testID: string }) {
  return <View testID={testID} style={[styles.np, { borderColor: colors.border }]}>
    <T size={14} w="bold">{head ? `${head} · Not published` : "Not published"}</T>
    <T size={12.5} color={colors.muted}>{note}</T>
    <Press testID={`${testID}-link`} accessibilityRole="link" onPress={() => void Linking.openURL(link)}><T size={13} color={colors.info}>Official site kholo</T></Press>
  </View>;
}

/** Medical college page + Compare: this college's rows in every ON state (official name as in the state's file). */
export function useCollegeStates(id: string | undefined) {
  const [s, setS] = useState<Awaited<ReturnType<typeof collegeStates>>["states"] | null>(null);
  useEffect(() => { if (!id) return; let live = true; void collegeStates(id).then((r) => { if (live) setS(r.states); }).catch(() => { if (live) setS([]); }); return () => { live = false; }; }, [id]);
  return s;
}

const styles = StyleSheet.create({
  card: { borderWidth: 1, borderRadius: radius.lg, padding: space.lg, gap: space.sm },
  gap: { gap: 8 },
  chips: { gap: 8, paddingVertical: 4 },
  chip: { height: 36, paddingHorizontal: 14, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center", flexShrink: 0 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, borderTopWidth: StyleSheet.hairlineWidth, paddingVertical: 10 },
  flex: { flex: 1 },
  right: { alignItems: "flex-end" },
  np: { borderWidth: 1, borderRadius: 12, padding: 12, gap: 6 },
  retry: { minHeight: 44, justifyContent: "center" },
});
