// Phase 112 (REQ-11201..11209): NEET state quota (85 %) in Rank, on medical college pages and in Compare.
// Data comes per state, lazily, filtered by course + the student's seat type, so one view is a few KB. A state whose official
// 2025 data isn't verified shows "Not published" with its official link - never an estimate. Rank wording ("AIR" / "State
// merit rank") is the source's own and is never converted.
import { router } from "expo-router";
import React, { useEffect, useState } from "react";
import { ActivityIndicator, Linking, ScrollView, StyleSheet, TextInput, View } from "react-native";

import { Press, T } from "@/src/jl/components/ui";
import { rankColors as colors, radius, space } from "@/src/jl/theme";
import { fmtRank, savedRank, useNeetProfile } from "./neetApi";
import { storage } from "@/src/utils/storage";
import { AndazaRows, MarksTable, type Andaza } from "./StateAndaza";

const BASE = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/rank/neet/state`;
export type StateMeta = { year: number; label: string; other_link: string; states: { code: string; name: string; body: string; link: string; on: boolean; reason?: string;
  rank_type?: string; category_map?: Record<string, string[]>; andaza?: boolean; source_kind?: string }[]; ux131?: boolean }; // P130 engine fields (additive); P131 flag
type Row = [string, string, string, string, string, number, number, number];
type View_ = { status: "ok"; state: string; name: string; body: string; label: string; rank_label: string; rule: string; rounds: { key: string; label: string; source?: string; title?: string; dated?: string; line?: string }[]; final_round?: string; close_label?: string; info?: string;
  quota_groups?: QGroup[]; printed_ranks?: Record<string, [string, string]>; legend?: string | null; lookup?: { from: string; to: string } | null;
  source: { title: string; url: string; printed_on?: string }; domicile: { text: string; source: string; note?: string }; categories: string[]; rows: Row[];
  colleges: Record<string, { official: string; id: string | null; course: string }>; rank_type?: string; rank_ask?: string; andaza?: Andaza[]; pages?: Record<string, string> }
  | { status: "not_published"; state: string | null; name?: string; body?: string; link: string; note: string }
  | { status: "andaza"; state: string; name: string; body: string; link: string; label: string; note: string; categories: string[]; andaza: Andaza[]; rank_type: string };

let metaP: Promise<StateMeta> | null = null;
// P131 #12 (offline cache): the picker meta and the last state view are kept on the phone; offline, the saved copy is shown, labelled
const LAST = "neet_state_last_v1";
const META = "neet_state_meta_v1";
export const stateMeta = () => (metaP ??= fetch(`${BASE}/meta`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
  .then((j: StateMeta) => { if (j.ux131) void storage.setItem(META, JSON.stringify(j)); return j; })
  .catch(async (e) => { metaP = null; const c = await storage.getItem<string | null>(META, null); if (c) return JSON.parse(c) as StateMeta; throw e; }));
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
  const [saved, setSaved] = useState<number | null>(null); // P131 #12: showing the copy saved on this phone (offline)
  useEffect(() => { void stateMeta().then(setM).catch(() => setErr(true)); }, []);
  const st = p.state && p.state !== "OTHER" ? p.state : "";
  const s = m?.states.find((x) => x.code === st);
  // P130 (REQ-13007/13008): the profile category -> the state's own name (reviewed table); no equivalent -> all categories, no pick
  const mapped = s?.category_map ? (s.category_map[`${p.category}${p.pwd ? "-PwD" : ""}`]?.[0] ?? "") : undefined;
  const cat = cats[st] ?? mapped ?? DEFAULT_CAT[st] ?? ""; // iteration 111: the usual default up front -> one request
  const setCat = (c: string) => setCats((x) => ({ ...x, [st]: c }));
  useEffect(() => {
    if (!st) { setV(null); return; }
    if (!m && !err) return; // P130: the category table comes with the meta - one request, with the right seat type
    let live = true; // an answer for an earlier state / seat type never lands (iteration 98)
    setV(null); setErr(false);
    void stateView(st, p.course || "MBBS", cat).then((r) => {
      if (!live) return;
      if (r.status === "ok" && mapped !== undefined && cat && !r.categories.includes(cat)) { setCats((x) => ({ ...x, [st]: "" })); return; } // P130: not this course's -> all, no pick
      if (r.status === "ok" && mapped === undefined && !r.categories.includes(cat)) { const d = seatOrder(r.categories)[0]; if (d && d !== cat) { setCats((x) => ({ ...x, [st]: d })); return; } } // none yet / not this course's seat type -> its default
      setV(r); setSaved(null);
      if (m?.ux131) void storage.setItem(LAST, JSON.stringify({ k: `${st}|${p.course || "MBBS"}|${cat}`, v: r, at: Date.now() }));
    }).catch(async () => {
      const raw = m?.ux131 ? await storage.getItem<string | null>(LAST, null) : null;
      const c = raw ? (JSON.parse(raw) as { k: string; v: View_; at: number }) : null;
      if (!live) return;
      if (c && c.k === `${st}|${p.course || "MBBS"}|${cat}`) { setV(c.v); setSaved(c.at); } else setErr(true);
    });
    return () => { live = false; };
  }, [st, p.course, cat, tries, m]); // eslint-disable-line react-hooks/exhaustive-deps
  const rank = savedRank(p);
  return <View testID="neet-state-section" style={[styles.card, { borderColor: colors.border, backgroundColor: colors.surface }]}>
    <T size={16} w="bold">State quota 85 %</T>
    <T size={12.5} color={colors.muted}>Apna state chuno. {m?.states.some((x) => x.source_kind) ? "Official 2025 counselling data pehle; jahan official nahi, wahan owner ki research ki andaza range (label ke saath)." : "Sirf official 2025 counselling data, warna \"Not published\"."}</T>
    <StatePicker />
    {m?.ux131 && st ? <Press testID="neet-state-chances" accessibilityRole="button" accessibilityLabel="Meri chances dekho" onPress={() => router.push("/rank-neet-chances" as never)}
      style={[styles.chancesBtn, { backgroundColor: colors.brand }]}><T w="bold" size={14} color={colors.onBrandPrimary}>Meri chances dekho ›</T></Press> : null}
    {p.state === "OTHER" ? <NotPublished testID="neet-state-other" note="Baaki states ka State quota data hum abhi nahi dikhate." link={m?.other_link ?? "https://mcc.nic.in/"} /> : null}
    {st && err ? <Press testID="neet-state-retry" onPress={() => setTries((n) => n + 1)} style={styles.retry}>
      <T size={13} color={colors.muted}>Internet nahi mil raha. Retry dabao.</T></Press> : null}
    {st && !v && !err ? <ActivityIndicator testID="neet-state-loading" color={colors.brand} /> : null}
    {v && saved ? <Press testID="neet-state-offline" onPress={() => setTries((n) => n + 1)} style={styles.retry}>
      <T size={12.5} color={colors.warning}>{`Offline: phone par saved copy (${new Date(saved).toLocaleDateString("en-IN")}). Retry dabao.`}</T></Press> : null}
    {v && v.status === "not_published" ? <NotPublished testID="neet-state-not-published" note={v.note} link={v.link} head={s ? `${s.name} · ${s.body}` : undefined} /> : null}
    {v && v.status === "ok" ? <StateRows key={v.state} v={v} rank={rank} cat={cat} setCat={setCat} link={s?.link ?? v.source.url} mapped={mapped} /> : null}
    {v && v.status === "andaza" ? <AndazaState v={v} rank={rank} cat={cat} setCat={setCat} mapped={mapped} /> : null}
    {m?.states.some((x) => x.rank_type) ? <MarksTable /> : null}
  </View>;
}

const PICKED = new Map<string, string>(); // the round a student picked, per state
// P130 (REQ-13016): each served row opens its college page - the existing page, or the names-only page ("sq-...")
const openPage = (id: string) => router.push((id.startsWith("sq-") ? `/colleges/med/${id}` : `/colleges/${id}`) as never);

function StateRows({ v, rank: air, cat, setCat, link, mapped }: { v: Extract<View_, { status: "ok" }>; rank: number | null; cat: string; setCat: (c: string) => void; link: string; mapped?: string }) {
  const [more, setMore] = useState(false);
  const [allSeats, setAllSeats] = useState(false);
  // P126 (REQ-12611): the latest published round by default, a switch listing only the published rounds
  const [pick, setRound0] = useState(PICKED.get(v.state));
  const [gk, setGk0] = useState(GROUP.get(v.state) ?? v.quota_groups?.[0]?.key ?? ""); // kept across seat-type reloads (iteration 113)
  const setGk = (k: string) => { GROUP.set(v.state, k); setGk0(k); };
  const G = v.quota_groups?.find((g) => g.key === gk);
  const keys = v.rounds.map((r) => r.key).filter((k) => !G || G.rounds.includes(k));
  const round = pick && keys.includes(pick) ? pick : v.final_round && keys.includes(v.final_round) ? v.final_round : keys[keys.length - 1]; // per group (P128) // never a round this state doesn't have (iteration 108)
  const strip = React.useRef<React.ElementRef<typeof ScrollView>>(null); // the selected round chip is scrolled into view (iteration 109)
  useEffect(() => {
    const i = keys.indexOf(round ?? "");
    const t = setTimeout(() => (i === keys.length - 1 ? strip.current?.scrollToEnd({ animated: false }) : strip.current?.scrollTo({ x: Math.max(0, i * 110 - 16), animated: false })), 0);
    return () => clearTimeout(t);
  }, [round]); // eslint-disable-line react-hooks/exhaustive-deps
  const setRound = (r: string) => { PICKED.set(v.state, r); setRound0(r); }; // kept across seat-type reloads (iteration 107)
  const rt = G?.rank_type ?? v.rank_type; // P130 (REQ-13002/13003): one rank type per state / TN group; a band only between the same type
  const isAir = rt ? rt === "AIR" : /AIR/.test(v.rank_label);
  const own = useStateRank(isAir ? null : v.state, air, !!v.lookup); // REQ-12607..12610: a typed state rank wins; else the exact official lookup
  const sameScale = rt ? ["AIR", "KEAM", "TN_MERIT"].includes(rt) : !G || G.typed_rank; // a typed TN merit rank is a GQ rank: never compared with 7.5 % / MQ ranks (root, P128)
  const rank = !sameScale ? null : isAir ? air : rt === "TN_MERIT" ? own.typed : own.rank; // REQ-13005: never a converted rank
  const rankLabel = G?.rank_label ?? v.rank_label;
  const rows = v.rows.filter((r) => (!round || r[4] === round) && (!G || r[2].startsWith(G.label))).sort((a, b) => a[5] - b[5]);
  const fits = rank ? rows.filter((r) => r[5] >= rank) : rows;
  const shownCats = seatOrder(G ? v.categories.filter((c) => G.categories.includes(c)) : v.categories).filter((c, i, all) => allSeats || MAIN.includes(c) || c === cat || !all.some((x) => MAIN.includes(x)));
  const catStrip = React.useRef<React.ElementRef<typeof ScrollView>>(null); // the selected seat type stays in view (iteration 110)
  useEffect(() => {
    const i = shownCats.indexOf(cat);
    const t = setTimeout(() => catStrip.current?.scrollTo({ x: Math.max(0, i * 96 - 16), animated: false }), 0);
    return () => clearTimeout(t);
  }, [cat]); // eslint-disable-line react-hooks/exhaustive-deps
  const rs0 = v.rounds.find((r) => r.key === round); // the selected round's own document (iteration 132)
  const gs = G && round ? G.sources[round] : undefined;
  const rs = rs0 && G ? { ...rs0, source: gs?.url ?? rs0.source, title: gs?.title ?? rs0.title, dated: gs?.dated ?? rs0.dated, line: G.line.replace("{cat}", cat).replace("{round}", rs0.label) } : rs0;
  const pickGroup = (g: QGroup) => { // the group's main seat type first (MQ: "Management Quota", iteration 114)
    setGk(g.key);
    const d = g.categories.includes("Management Quota") ? "Management Quota" : seatOrder(g.categories)[0];
    if (!g.categories.includes(cat) && d) setCat(d);
  };
  const close = v.close_label ?? `Closing ${v.rank_label}`; // P127: allotment-derived rounds say "Last rank allotted"
  return <View style={styles.gap} testID="neet-state-results">
    <T testID="neet-state-label" size={13} w="medium">{v.label}{G ? ` · ${G.label}` : ""}</T>
    {v.quota_groups ? <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-groups">
      {v.quota_groups.map((g) => <Press key={g.key} testID={`neet-state-group-${g.key}`} accessibilityState={{ selected: g.key === gk }} hitSlop={4} onPress={() => pickGroup(g)}
        style={[styles.chip, { borderColor: g.key === gk ? colors.brand : colors.border }]}><T size={12.5} color={g.key === gk ? colors.onSurface : colors.muted}>{g.label}</T></Press>)}
    </ScrollView> : null}
    <ScrollView ref={catStrip} horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-categories">
      {shownCats.map((c) => <Press key={c} testID={`neet-state-cat-${c.replace(/\W+/g, "-")}`} accessibilityState={{ selected: c === cat }} hitSlop={4} onPress={() => setCat(c)}
        style={[styles.chip, { borderColor: c === cat ? colors.brand : colors.border }]}><T size={12.5} color={c === cat ? colors.onSurface : colors.muted}>{c}</T></Press>)}
      {!allSeats && v.categories.some((c) => !MAIN.includes(c)) ? <Press testID="neet-state-cat-more" hitSlop={4} onPress={() => setAllSeats(true)} style={[styles.chip, { borderColor: colors.border }]}><T size={12.5} color={colors.info}>More seat types</T></Press> : null}
    </ScrollView>
    {keys.length > 1 ? <ScrollView ref={strip} horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-rounds">
      {v.rounds.filter((r) => keys.includes(r.key)).map((r) => <Press key={r.key} testID={`neet-state-round-${r.key}`} accessibilityState={{ selected: r.key === round }} hitSlop={4} onPress={() => setRound(r.key)}
        style={[styles.chip, { borderColor: r.key === round ? colors.brand : colors.border }]}><T size={12.5} color={r.key === round ? colors.onSurface : colors.muted}>{r.label}</T></Press>)}
    </ScrollView> : null}
    {mapped !== undefined ? <T testID="neet-state-cat-map" size={12} color={colors.muted}>{mapped ? `Tumhari category → ${v.name}: ${mapped}` : `${v.name} me tumhari category ka seedha naam nahi: sab categories dikh rahi hain (koi default nahi).`}</T> : null}
    {!isAir && sameScale ? <StateRankBox v={v} own={own} /> : null}
    {G && !sameScale ? <T testID="neet-state-group-scale" size={12} color={colors.muted}>{`${G.label}: rank = ${G.rank_label} (alag rank list) · tumhara TN merit rank yahan compare nahi hota`}</T> : null}
    {(G ? G.community_based : true) && v.info ? <T testID="neet-state-info" size={12} color={colors.muted}>{v.info}</T> : null}
    {v.legend && (!G || G.community_based) ? <T testID="neet-state-legend" size={11.5} color={colors.muted}>{v.legend}</T> : null}
    {!rows.length ? <NotPublished testID="neet-state-round-empty" note={`${cat || "Is seat type"} · ${rs?.label ?? round}: official file me koi allotment nahi hai.`} link={link} /> : null}
    {rows.length ? <T size={12} color={colors.muted}>{rank ? `Tumhara ${rankLabel} ${fmtRank(rank)} · ${fits.length} college(s) jinka ${v.close_label ? `last allotted ${rankLabel}` : `closing ${rankLabel}`} isse upar tha` : `${close} (${v.rounds.filter((r) => keys.includes(r.key)).map((r) => r.label).join(", ")})${sameScale ? " · apna rank daalo to apne colleges dikhenge" : ""}`}</T> : null}
    {(rank ? fits : rows).slice(0, more ? undefined : 40).map((r) => {
      const c = v.colleges[r[0]];
      return <View key={`${r[0]}-${r[2]}-${r[3]}-${r[4]}`} testID={`neet-state-row-${r[0]}`} style={[styles.row, { borderColor: colors.border }]}>
        <View style={styles.flex}>{v.pages?.[r[0]] ? <Press testID={`neet-state-college-link-${r[0]}`} accessibilityRole="link" hitSlop={4} onPress={() => openPage(v.pages![r[0]])}>
          <T size={13.5} w="medium" numberOfLines={2} color={colors.info}>{c?.official ?? r[0]}</T></Press> : <T size={13.5} w="medium" numberOfLines={2}>{c?.official ?? r[0]}</T>}<T size={11.5} color={colors.muted}>{r[1]} · {r[2]} · {r[3]} · {v.rounds.find((x) => x.key === r[4])?.label ?? r[4]}</T></View>
        <View style={styles.right}><T size={11} color={colors.muted}>{close}</T><T testID={`neet-state-close-${r[0]}`} size={14} w="bold">{v.printed_ranks?.[r.slice(0, 5).join("|")]?.[0] ?? fmtRank(r[5])}</T></View>
      </View>;
    })}
    {!more && (rank ? fits : rows).length > 40 ? <Press testID="neet-state-more" onPress={() => setMore(true)} style={styles.retry}><T size={13} color={colors.info}>Sab {(rank ? fits : rows).length} dikhao</T></Press> : null}
    {rank && rows.length > 0 && !fits.length ? <T testID="neet-state-none" size={13} color={colors.muted}>Is round aur seat type me koi closing {rankLabel} tumhare rank tak nahi gaya.</T> : null}
    {v.andaza?.some((c) => !G || c.quota === G.key) ? <View testID="neet-state-andaza" style={styles.gap}>
      <T size={13} w="medium">Andaza ranges · sirf jahan official value nahi hai</T>
      <AndazaRows cells={G ? v.andaza.filter((c) => c.quota === G.key) : v.andaza} air={air} tn={v.state === "TN" && rt === "TN_MERIT" ? own.typed : null} />
    </View> : null}
    <T size={11} color={colors.muted}>{v.rule}</T>
    {rs?.line ? <T testID="neet-state-round-line" size={11.5} color={colors.muted}>{rs.line}</T> : null}
    {v.domicile.text ? <T size={11} color={colors.muted}>Domicile: “{v.domicile.text}”</T>
      : <Press testID="neet-state-domicile-link" accessibilityRole="link" onPress={() => void Linking.openURL(v.domicile.source)}><T size={11} color={colors.info}>Domicile rules: {v.domicile.note ?? "official site"}</T></Press>}
    <Press testID="neet-state-source" accessibilityRole="link" onPress={() => void Linking.openURL(rs?.source ?? v.source.url)}><T size={11} color={colors.info}>Source: {rs?.title ?? v.source.title}{(rs?.title ? rs.dated : v.source.printed_on) ? ` (${rs?.title ? rs.dated : v.source.printed_on})` : ""}</T></Press>
  </View>;
}

const GROUP = new Map<string, string>(); // P128: the TN quota group picked per state (survives the StateRows remount on a seat-type change)
const DEFAULT_CAT: Record<string, string> = { MH: "OPEN", BR: "UR · GENERAL", KL: "SM", WB: "UR", TN: "OC", MP: "UR/X/OP", PB: "Open" }; // MP's main seat types lead MAIN (iteration 116)
// P128 Tamil Nadu: GQ / 7.5 % / MQ are separate groups, each ranked on its own list (never compared across scales)
type QGroup = { key: string; label: string; rank_label: string; rank_type?: string; community_based: boolean; typed_rank: boolean; line: string; rounds: string[]; categories: string[];
  sources: Record<string, { url: string; title: string; dated: string }> }; // = seatOrder()[0] for these states

// Main seat types first (the list's own codes), then the women / hilly-area / defence / PwD variants - never a hidden OPEN.
const MAIN = ["UR/X/OP", "EWS/X/OP", "OBC/X/OP", "SC/X/OP", "ST/X/OP", "Open", "Backward Classes", "Scheduled Caste", "SM", "EZ", "MU", "OPEN", "OC", "BC", "BCM", "MBC&DNC", "UR", "OBC-A (Non-Creamy Layer)", "OBC-B (Non-Creamy Layer)", "OBC", "SEBC", "SC", "SCA", "ST", "EWS", "VJA", "NTB", "NTC", "NTD", "OPEN (W)", "OBC (W)", "SC (W)", "ST (W)",
  "UR · GENERAL", "BC · GENERAL", "EBC · GENERAL", "SC · GENERAL", "ST · GENERAL", "EWS · GENERAL", "UR · FEMALE"]; // + Bihar (category · seat type, as printed); UR / OBC-A / OBC-B = West Bengal (P127)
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

/** P130b (REQ-13053/13060): a state with no official file - the owner's andaza ranges only, always labelled, never official style. */
function AndazaState({ v, rank, cat, setCat, mapped }: { v: Extract<View_, { status: "andaza" }>; rank: number | null; cat: string; setCat: (c: string) => void; mapped?: string }) {
  const rows = v.andaza.filter((c) => !cat || c.category === cat);
  return <View testID="neet-state-andaza-only" style={styles.gap}>
    <T testID="neet-state-label" size={13} w="medium">{v.label}</T>
    <T testID="neet-state-andaza-note" size={12} color={colors.muted}>{v.note}</T>
    {mapped !== undefined ? <T testID="neet-state-cat-map" size={12} color={colors.muted}>{mapped ? `Tumhari category → ${v.name}: ${mapped}` : `${v.name} me tumhari category ka seedha naam nahi: sab categories dikh rahi hain (koi default nahi).`}</T> : null}
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="neet-state-categories">
      {v.categories.map((c) => <Press key={c} testID={`neet-state-cat-${c.replace(/\W+/g, "-")}`} accessibilityState={{ selected: c === cat }} hitSlop={4} onPress={() => setCat(c === cat ? "" : c)}
        style={[styles.chip, { borderColor: c === cat ? colors.brand : colors.border }]}><T size={12.5} color={c === cat ? colors.onSurface : colors.muted}>{c}</T></Press>)}
    </ScrollView>
    {rows.length ? <AndazaRows cells={rows} air={rank} tn={null} /> : <NotPublished testID="neet-state-round-empty" note={`${cat || "Is category"}: abhi data nahi mila.`} link={v.link} />}
    <Press testID="neet-state-source" accessibilityRole="link" onPress={() => void Linking.openURL(v.link)}><T size={11} color={colors.info}>Official site: {v.body}</T></Press>
  </View>;
}

/** Medical college page + Compare: this college's rows in every ON state (official name as in the state's file). */
export function useCollegeStates(id: string | undefined) {
  const [s, setS] = useState<Awaited<ReturnType<typeof collegeStates>>["states"] | null>(null);
  useEffect(() => { if (!id) return; let live = true; void collegeStates(id).then((r) => { if (live) setS(r.states); }).catch(() => { if (live) setS([]); }); return () => { live = false; }; }, [id]);
  return s;
}

const styles = StyleSheet.create({
  chancesBtn: { minHeight: 48, borderRadius: 14, alignItems: "center", justifyContent: "center", paddingHorizontal: 16 },
  rankInput: { height: 44, borderWidth: 1, borderRadius: 12, paddingHorizontal: 12, fontSize: 15 },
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

// ---- P126 (REQ-12607..12610): a state-rank state (Kerala: "KEAM rank (state)"). Never a formula: the student's own typed
// state rank (remembered on the phone) wins; else, when the official rank list prints AIR + state rank on every row, the
// exact lookup of the nearest printed row at or below their AIR; else "Apna KEAM rank daalo".
export type Own = { rank: number | null; typed: number | null; line: string | null; setTyped: (n: number | null) => void; short: string };
export function useStateRank(state: string | null, air: number | null, hasLookup: boolean): Own {
  const [typed, setT] = useState<number | null>(null);
  const [look, setLook] = useState<{ rank: number; line: string } | null>(null);
  const key = `neet.state.rank.v1.${state}`;
  useEffect(() => { if (state) void storage.getItem<number | null>(key, null).then((n) => setT(n ? Number(n) : null)); }, [key, state]);
  useEffect(() => {
    setLook(null);
    if (!state || !hasLookup || !air) return;
    let live = true;
    fetch(`${BASE}/lookup?state=${state}&air=${air}`).then((r) => r.json()).then((j) => { if (live && j.status === "ok") setLook({ rank: j.rank, line: j.line }); }).catch(() => {});
    return () => { live = false; };
  }, [state, air, hasLookup]);
  const setTyped = (n: number | null) => { setT(n); void storage.setItem(key, n); };
  return { rank: typed ?? look?.rank ?? null, typed, line: typed ? null : look?.line ?? null, setTyped, short: state === "KL" ? "KEAM rank" : state === "TN" ? "Tamil Nadu merit rank" : "state rank" };
}

function StateRankBox({ v, own }: { v: Extract<View_, { status: "ok" }>; own: Own }) {
  const [txt, setTxt] = useState(own.typed ? String(own.typed) : "");
  useEffect(() => { setTxt(own.typed ? String(own.typed) : ""); }, [own.typed]);
  return <View testID="neet-state-rank-box" style={styles.gap}>
    {own.line ? <T testID="neet-state-lookup-line" size={12.5} color={colors.onSurface}>{own.line} (official list)</T>
      : !own.typed ? <T testID="neet-state-rank-ask" size={12.5} color={colors.onSurface}>{v.rank_ask ?? `Apna ${own.short} daalo`}</T> : null}
    <TextInput testID="neet-state-rank-input" value={txt} onChangeText={(t) => setTxt(t.replace(/\D/g, "").slice(0, 7))} keyboardType="number-pad" returnKeyType="done"
      placeholder={`Apna ${own.short} (jo pata ho)`} placeholderTextColor={colors.muted}
      onSubmitEditing={() => own.setTyped(txt ? Number(txt) : null)} onBlur={() => own.setTyped(txt ? Number(txt) : null)}
      style={[styles.rankInput, { borderColor: colors.border, color: colors.onSurface }]} />
  </View>;
}
