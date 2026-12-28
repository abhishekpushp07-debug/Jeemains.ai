// Phase 131 (REQ-13101..13116): NEET "Meri chances" - MCC AIQ + the chosen state in one list, Safe / Possible / Reach by the one
// band rule (same rank type only, andaza always chipped), rounds per college, filters, sort, Sources + Domicile cards, offline copy, share.
import { router } from "expo-router";
import React, { useEffect, useMemo, useRef, useState } from "react";
import { ActivityIndicator, FlatList, Linking, Platform, ScrollView, StyleSheet, TextInput, View } from "react-native";
import { captureRef } from "react-native-view-shot";
import * as Sharing from "expo-sharing";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Header, Press, T } from "@/src/jl/components/ui";
import { DSheet } from "@/src/jl/components/design";
import { PaletteContext, rankColors as colors } from "@/src/jl/theme";
import { storage } from "@/src/utils/storage";
import { fmtRank, savedRank, setNeetProfile, useNeetProfile } from "../neetApi";
import { stateMeta, useStateRank, type StateMeta } from "../StateQuota";
import { bandOf, rankBand, type Band, type Item } from "./band";

type Resp = { status: "ok"; state: string; name: string; body: string; link: string; course: string; category: string; source_kind: string; rank_type: string;
  rank_ask?: string; rule: { official: string; andaza: string; note: string }; items: Item[]; empty_note: string;
  sources: { official: { title: string; url: string; dated: string; body: string }[]; andaza_sites: string[]; link: string | null };
  domicile: { text: string; source: string | null; note: string } };
const BASE = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/rank/neet/chances`;
const LAST = "neet_chances_last_v1";
const PAGE = { ...colors, surfaceSecondary: colors.custom_cardRaised };
const BANDS: Band[] = ["Safe", "Possible", "Reach"];
const ROW_H = 96, HEAD_H = 48;
// root iteration 137: a row with no printed city sorts LAST
const byCity = (a: string | null, b: string | null) => (a && b ? a.localeCompare(b) : a ? -1 : b ? 1 : 0);
const TAG: Record<string, string> = { official: "official", andaza: "andaza", none: "not found" };
type Line = { kind: "head"; band: Band; n: number } | { kind: "row"; it: Item; band: Band; andaza: boolean; via?: string; i: number };

export function ChancesScreen() {
  const insets = useSafeAreaInsets();
  const [p] = useNeetProfile();
  const [m, setM] = useState<StateMeta | null>(null);
  const [d, setD] = useState<Resp | null>(null);
  const [saved, setSaved] = useState<number | null>(null);
  const [err, setErr] = useState(false);
  const [tries, setTries] = useState(0);
  const [type, setType] = useState<"" | "Govt" | "Private">("");
  const [quota, setQuota] = useState("");
  const [sort, setSort] = useState<"close" | "byCity">("close");
  const [sheet, setSheet] = useState<"" | "pick" | "rank" | "rule" | "share">("");
  const [open, setOpen] = useState<Item | null>(null);
  const st = p.state && p.state !== "OTHER" ? p.state : "";
  const course = p.course || "MBBS";
  const category = `${p.category || "Open"}${p.pwd ? "-PwD" : ""}`;
  const air = savedRank(p);
  const own = useStateRank(st || null, air, st === "KL");
  useEffect(() => { void stateMeta().then(setM).catch(() => setM(null)); }, []);
  useEffect(() => {
    if (!st) return;
    let live = true;
    const k = `${st}|${course}|${category}`;
    setErr(false); setD(null); setSaved(null);
    fetch(`${BASE}?state=${st}&course=${course}&category=${encodeURIComponent(category)}`).then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then((j: Resp) => {
      if (!live) return;
      setD(j); void storage.setItem(LAST, JSON.stringify({ k, j, at: Date.now() }));
    }).catch(async () => {
      const raw = await storage.getItem<string | null>(LAST, null);
      const c = raw ? (JSON.parse(raw) as { k: string; j: Resp; at: number }) : null;
      if (!live) return;
      if (c && c.k === k) { setD(c.j); setSaved(c.at); } else setErr(true);
    });
    return () => { live = false; };
  }, [st, course, category, tries]);
  // REQ-13102: no AIR, or a state that uses its own rank type with none saved -> the rank sheet opens once
  const asked = useRef(false);
  useEffect(() => {
    if (asked.current || !d) return;
    if (!air || ((d.rank_type === "KEAM" || d.rank_type === "TN_MERIT") && !own.typed)) { asked.current = true; setSheet("rank"); } // iteration 122: a lookup is offered, not assumed
  }, [d, air, own.typed]);
  const ranks = useMemo(() => ({ AIR: air, KEAM: st === "KL" ? own.rank : null, TN_MERIT: st === "TN" ? own.typed : null }), [air, own.rank, own.typed, st]);
  const quotas = useMemo(() => [...new Set((d?.items ?? []).map((x) => x.quota))], [d]);
  const { lines, untyped } = useMemo(() => { // untyped = listed rows whose Govt / Private is not printed (shown only under "Sab")
    // iteration 122: "Government" / "Govt" both count as Govt; a row whose type is not printed shows only under "Sab" (said below the chips)
    const listed = (d?.items ?? []).filter((x) => !quota || x.quota === quota).map((it) => ({ it, b: bandOf(it, ranks) })).filter((x) => x.b);
    const rows = listed.filter((x) => !type || (type === "Govt" ? /^gov/i.test(x.it.type ?? "") : /^private/i.test(x.it.type ?? "")));
    const key = (x: Item) => x.close ?? x.high ?? 0;
    const out: Line[] = [];
    for (const band of BANDS) {
      const g = rows.filter((x) => x.b!.band === band).sort((a, b) => (sort === "byCity" ? byCity(a.it.city, b.it.city) || key(a.it) - key(b.it) : key(a.it) - key(b.it)));
      out.push({ kind: "head", band, n: g.length });
      g.forEach((x, i) => out.push({ kind: "row", it: x.it, band, andaza: x.b!.andaza, via: x.b!.via, i }));
    }
    return { lines: out, untyped: listed.filter((x) => !x.it.type).length };
  }, [d, ranks, type, quota, sort]);
  const offsets = useMemo(() => { const out: number[] = []; for (let i = 0, o = 0; i < lines.length; i++) { out.push(o); o += lines[i].kind === "head" ? HEAD_H : ROW_H; } return out; }, [lines]);
  const counts = Object.fromEntries(BANDS.map((b) => [b, (lines.find((l) => l.kind === "head" && l.band === b) as { n: number } | undefined)?.n ?? 0])) as Record<Band, number>;
  const s = m?.states.find((x) => x.code === st);
  const head = <View style={styles.gap}>
    <Press testID="chances-state-pick" accessibilityRole="button" accessibilityLabel="State badlo" onPress={() => setSheet("pick")} style={[styles.pickBtn, { borderColor: colors.border }]}>
      <T size={15} w="bold" style={styles.flex}>{s ? s.name : st ? st : "State chuno"}</T>
      {s ? <T size={11.5} color={colors.muted}>{TAG[s.source_kind ?? "none"]}</T> : null}
    </Press>
    <View style={styles.rowWrap}>
      {(["MBBS", "BDS"] as const).map((c) => <Press key={c} testID={`chances-course-${c}`} accessibilityRole="button" accessibilityState={{ selected: c === course }} accessibilityLabel={`Course ${c}`}
        onPress={() => setNeetProfile({ course: c })} style={[styles.chip, { borderColor: c === course ? colors.brand : colors.border }]}><T size={12.5}>{c}</T></Press>)}
      <Press testID="chances-rank-edit" accessibilityRole="button" accessibilityLabel="Apna rank badlo" onPress={() => setSheet("rank")} style={[styles.chip, { borderColor: colors.border }]}>
        <T size={12.5}>{air ? `AIR ${fmtRank(air)}` : "AIR daalo"}{st === "KL" && own.rank ? ` · KEAM ${fmtRank(own.rank)}` : ""}{st === "TN" && own.typed ? ` · TN ${fmtRank(own.typed)}` : ""}</T>
      </Press>
    </View>
    <Press testID="chances-rule" accessibilityRole="button" accessibilityLabel="Band ka rule dekho" onPress={() => setSheet("rule")}>
      <T size={12} color={colors.info} numberOfLines={2}>{d?.rule.official ?? "Safe / Possible / Reach ka rule"} ›</T>
    </Press>
    <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.chips} testID="chances-filters">
      {([["", "Sab"], ["Govt", "Govt"], ["Private", "Private"]] as const).map(([k, l]) => <Press key={l} testID={`chances-type-${l}`} accessibilityRole="button" accessibilityState={{ selected: type === k }}
        accessibilityLabel={`Filter ${l}`} onPress={() => setType(k)} style={[styles.chip, { borderColor: type === k ? colors.brand : colors.border }]}><T size={12.5}>{l}</T></Press>)}
      {quotas.map((q) => <Press key={q} testID={`chances-quota-${q.replace(/\W+/g, "-")}`} accessibilityRole="button" accessibilityState={{ selected: quota === q }} accessibilityLabel={`Quota ${q}`}
        onPress={() => setQuota(quota === q ? "" : q)} style={[styles.chip, { borderColor: quota === q ? colors.brand : colors.border }]}><T size={12.5} numberOfLines={1}>{q}</T></Press>)}
    </ScrollView>
    <View style={styles.rowWrap}>
      {([["close", "Closing rank"], ["byCity", "City"]] as const).map(([k, l]) => <Press key={k} testID={`chances-sort-${k}`} accessibilityRole="button" accessibilityState={{ selected: sort === k }}
        accessibilityLabel={`Sort ${l}`} onPress={() => setSort(k)} style={[styles.chip, { borderColor: sort === k ? colors.brand : colors.border }]}><T size={12.5}>Sort: {l}</T></Press>)}
      <Press testID="chances-share" accessibilityRole="button" accessibilityLabel="Meri chances share karo" onPress={() => setSheet("share")} style={[styles.chip, { borderColor: colors.border }]}><T size={12.5}>Share</T></Press>
    </View>
    {type && d ? <T testID="chances-type-note" size={11.5} color={colors.muted}>{`${untyped} rows me Govt/Private official file me nahi chhapa: woh sirf "Sab" me dikhte hain.`}</T> : null}
    {d && d.items.some((x) => x.rt === "STATE_MERIT") ? <T testID="chances-other-list-note" size={11.5} color={colors.muted}>{`${d.items.filter((x) => x.rt === "STATE_MERIT").length} rows (7.5 % / Management) apni alag rank list ke hain: unka band nahi banta.`}</T> : null}
    {saved ? <T testID="chances-offline" size={12} color={colors.warning}>{`Offline · last saved ${new Date(saved).toLocaleString("en-IN")}`}</T> : null}
    {d ? <T testID="chances-counts" size={13} w="medium">{`Safe ${counts.Safe} · Possible ${counts.Possible} · Reach ${counts.Reach}`}</T> : null}
  </View>;
  const foot = d ? <Cards d={d} /> : null;
  return <PaletteContext.Provider value={PAGE}><View style={[styles.root, { backgroundColor: colors.surface, paddingTop: insets.top + 8 }]} testID="chances-screen">
    <Header title="Meri chances" eyebrow="NEET · MCC AIQ + state" onBack={() => (router.canGoBack() ? router.back() : router.replace("/rank"))} testID="chances-header" backTestID="chances-back" />
    {!st ? <View style={styles.pad}><T size={14} color={colors.muted}>Pehle apna state chuno.</T>
      <Press testID="chances-state-pick-empty" accessibilityRole="button" accessibilityLabel="State chuno" onPress={() => setSheet("pick")} style={styles.retry}><T color={colors.info}>State chuno ›</T></Press></View> : null}
    {st && err ? <Press testID="chances-retry" accessibilityRole="button" accessibilityLabel="Retry" onPress={() => setTries((n) => n + 1)} style={[styles.pad, styles.retry]}>
      <T size={13} color={colors.muted}>Internet nahi mil raha. Retry dabao.</T></Press> : null}
    {st && !d && !err ? <ActivityIndicator testID="chances-loading" color={colors.brand} /> : null}
    {st && d ? <FlatList testID="chances-list" data={lines} keyExtractor={(l, i) => (l.kind === "head" ? `h-${l.band}` : `${l.it.tag}-${l.it.name}-${l.it.quota}-${l.it.cat}-${i}`)}
      ListHeaderComponent={<View style={styles.pad}>{head}</View>} ListFooterComponent={<View style={[styles.pad, { paddingBottom: insets.bottom + 24 }]}>{foot}</View>}
      getItemLayout={(_, i) => ({ length: lines[i]?.kind === "head" ? HEAD_H : ROW_H, offset: offsets[i] ?? 0, index: i })}
      initialNumToRender={24} windowSize={21} maxToRenderPerBatch={30} updateCellsBatchingPeriod={30} removeClippedSubviews={Platform.OS !== "web"}
      renderItem={({ item: l }) => l.kind === "head"
        ? <View style={[styles.head, styles.pad]} testID={`chances-band-${l.band}`}><T size={14} w="bold">{l.band}</T><T size={12} color={colors.muted}>{l.n ? `${l.n} colleges` : d.items.length ? "0 colleges" : d.empty_note}</T></View>
        : <ChanceRow it={l.it} band={l.band} andaza={l.andaza} via={l.via} id={`${l.band}-${l.i}`} onPress={() => setOpen(l.it)} />} /> : null}
    <PickSheet open={sheet === "pick"} onClose={() => setSheet("")} m={m} />
    <RankSheet open={sheet === "rank"} onClose={() => setSheet("")} st={st} ask={d?.rank_ask} air={air} own={own} />
    <DSheet visible={sheet === "rule"} onClose={() => setSheet("")} title="Band ka rule" testID="chances-rule-sheet">
      <T testID="chances-rule-official" size={13}>{d?.rule.official}</T><T testID="chances-rule-andaza" size={13}>{d?.rule.andaza}</T><T size={12} color={colors.muted}>{d?.rule.note}</T>
      <T size={12} color={colors.muted}>30 % se zyada peeche wale colleges list me nahi dikhte.</T>
    </DSheet>
    <RoundsSheet it={open} onClose={() => setOpen(null)} />
    {d ? <ShareSheet open={sheet === "share"} onClose={() => setSheet("")} d={d} lines={lines} counts={counts} air={air} /> : null}
  </View></PaletteContext.Provider>;
}

function ChanceRow({ it, band, andaza, via, id, onPress }: { it: Item; band: Band; andaza: boolean; via?: string; id: string; onPress: () => void }) {
  const value = it.kind === "official" ? fmtRank(it.close!) : it.single ? `≈ ${fmtRank(it.high!)}` : `${fmtRank(it.low!)} – ${fmtRank(it.high!)}`;
  return <Press testID={`chances-row-${id}`} accessibilityRole="button" accessibilityLabel={`${it.name}, ${it.tag}, ${band}${andaza ? " andaza" : ""}, rounds dekho`} onPress={onPress}
    style={[styles.row, { borderColor: colors.border }, it.kind === "andaza" ? styles.dashed : null]}>
    <View style={styles.flex}>
      <T size={13.5} w="medium" numberOfLines={1}>{it.name}</T>
      <T size={11.5} color={colors.muted} numberOfLines={1}>{`${it.tag} · ${it.quota} · ${it.cat} · ${it.final}`}</T>
      {it.kind === "andaza" ? <T testID={`chances-row-chip-${id}`} size={11} color={colors.warning} numberOfLines={1}>{`${it.chip} · tier ${it.tier} · ${(it.sites ?? []).join(", ")}`}</T>
        : <T size={11} color={colors.muted} numberOfLines={1}>{it.rt === "AIR" ? "NEET AIR" : it.rt === "KEAM" ? "KEAM rank" : it.rt === "TN_MERIT" ? "TN merit rank" : "state list rank"}</T>}
    </View>
    <View style={styles.right}>
      <T testID={`chances-row-value-${id}`} size={14} w="bold" numberOfLines={1}>{value}</T>
      <T testID={`chances-row-band-${id}`} size={11.5} w="medium" color={band === "Safe" ? colors.success : band === "Possible" ? colors.info : colors.warning} numberOfLines={1}>
        {andaza ? `andaza · ${band}${via ? ` (${via})` : ""}` : band}</T>
    </View>
  </Press>;
}

function RoundsSheet({ it, onClose }: { it: Item | null; onClose: () => void }) {
  return <DSheet visible={!!it} onClose={onClose} title={it?.name ?? ""} testID="chances-rounds">
    {it ? <View style={styles.gap}>
      <T size={12} color={colors.muted}>{`${it.tag} · ${it.course} · ${it.quota} · ${it.cat}`}</T>
      {it.kind === "official" ? (it.rounds ?? []).map(([k, l, v]) => <View key={k} style={[styles.mrow, { borderColor: colors.border }]} testID={`chances-round-${k}`}>
        <T size={13} style={styles.flex}>{l}</T><T size={13.5} w={v ? "bold" : "regular"} color={v ? colors.onSurface : colors.muted}>{v ? fmtRank(v) : "Not published"}</T></View>)
        : <View style={[styles.row, styles.dashed, { borderColor: colors.border, height: undefined }]} testID="chances-round-andaza">
          <View style={styles.flex}><T size={13}>{`Rounds: ${it.final}`}</T><T size={11.5} color={colors.warning}>{it.chip}</T><T size={12}>{it.tap}</T>
            {it.air_label ? <T size={12} color={colors.muted}>{`${it.air_label}: ${fmtRank(it.air_low!)} – ${fmtRank(it.air_high!)}`}</T> : null}</View>
          <T size={14} w="bold">{it.single ? `≈ ${fmtRank(it.high!)}` : `${fmtRank(it.low!)} – ${fmtRank(it.high!)}`}</T></View>}
      {it.kind === "andaza" ? <T size={12} color={colors.muted}>Har round ka official value: Not published.</T> : null}
      {it.page ? <Press testID="chances-open-college" accessibilityRole="link" accessibilityLabel="College page kholo" onPress={() => { onClose(); router.push((it.page!.startsWith("sq-") ? `/colleges/med/${it.page}` : `/colleges/${it.page}`) as never); }}
        style={styles.retry}><T color={colors.info}>College page ›</T></Press> : null}
      {it.source ? <Press testID="chances-round-source" accessibilityRole="link" accessibilityLabel="Source kholo" onPress={() => void Linking.openURL(it.source!)}><T size={11} color={colors.info}>Source: official PDF ({it.final})</T></Press> : null}
    </View> : null}
  </DSheet>;
}

function Cards({ d }: { d: Resp }) {
  return <View style={styles.gap}>
    <View style={[styles.card, { borderColor: colors.border }]} testID="chances-sources">
      <T size={14} w="bold">Sources · {d.name}</T>
      {d.sources.official.length ? d.sources.official.map((s, i) => <Press key={`${s.url}-${i}`} testID={`chances-source-${i}`} accessibilityRole="link" accessibilityLabel={`Source ${s.title}`} onPress={() => void Linking.openURL(s.url)}>
        <T size={12} color={colors.info}>{`${s.title}${s.dated ? ` · ${s.dated}` : ""} · ${s.body}`}</T></Press>) : <T size={12} color={colors.muted}>Official file: abhi nahi mili.</T>}
      {d.sources.andaza_sites.length ? <T testID="chances-andaza-sites" size={12} color={colors.warning}>{`Andaza (official nahi): ${d.sources.andaza_sites.join(", ")}`}</T> : null}
      <T size={12} color={colors.muted}>MCC AIQ: mcc.nic.in round results (2025).</T>
      {d.sources.link ? <Press testID="chances-official-link" accessibilityRole="link" accessibilityLabel="Official site" onPress={() => void Linking.openURL(d.sources.link!)}><T size={12} color={colors.info}>Official site: {d.body}</T></Press> : null}
    </View>
    <View style={[styles.card, { borderColor: colors.border }]} testID="chances-domicile">
      <T size={14} w="bold">Domicile · {d.name}</T>
      {d.domicile.text ? <T size={12.5}>{d.domicile.text}</T> : null}
      {d.domicile.note ? <T size={12} color={colors.muted}>{d.domicile.note}</T> : null}
      {d.domicile.source ? <Press testID="chances-domicile-link" accessibilityRole="link" accessibilityLabel="Domicile source" onPress={() => void Linking.openURL(d.domicile.source!)}><T size={12} color={colors.info}>{d.domicile.text ? "Source" : "Official rules yahan dekho"} ›</T></Press> : null}
    </View>
  </View>;
}

function PickSheet({ open, onClose, m }: { open: boolean; onClose: () => void; m: StateMeta | null }) {
  const [q, setQ] = useState("");
  const list = [...(m?.states ?? []).map((s) => ({ code: s.code, name: s.name, tag: TAG[s.source_kind ?? "none"] })), { code: "OTHER", name: "Other", tag: "" }]
    .filter((s) => !q || s.name.toLowerCase().includes(q.toLowerCase()) || s.code.toLowerCase().includes(q.toLowerCase()));
  return <DSheet visible={open} onClose={onClose} title="State chuno" testID="chances-pick" keyboard>
    <TextInput testID="chances-pick-search" accessibilityLabel="State search" value={q} onChangeText={setQ} placeholder="State dhoondo (e.g. ker)" placeholderTextColor={colors.muted}
      autoCorrect={false} style={[styles.input, { borderColor: colors.border, color: colors.onSurface }]} />
    {list.map((s) => <Press key={s.code} testID={`chances-pick-${s.code}`} accessibilityRole="button" accessibilityLabel={`${s.name} ${s.tag}`} onPress={() => { setNeetProfile({ state: s.code }); onClose(); }}
      style={[styles.mrow, { borderColor: colors.border }]}><T size={14} style={styles.flex}>{s.name}</T>{s.tag ? <T testID={`chances-pick-tag-${s.code}`} size={11.5} color={colors.muted}>{s.tag}</T> : null}</Press>)}
  </DSheet>;
}

function RankSheet({ open, onClose, st, ask, air, own }: { open: boolean; onClose: () => void; st: string; ask?: string; air: number | null; own: ReturnType<typeof useStateRank> }) {
  const [a, setA] = useState(air ? String(air) : "");
  const [s, setS] = useState(own.typed ? String(own.typed) : "");
  useEffect(() => { if (open) { setA(air ? String(air) : ""); setS(own.typed ? String(own.typed) : ""); } }, [open]); // eslint-disable-line react-hooks/exhaustive-deps
  const needs = st === "KL" || st === "TN";
  const save = () => { setNeetProfile({ rank: a }); if (needs) own.setTyped(s ? Number(s) : null); onClose(); };
  return <DSheet visible={open} onClose={onClose} title="Apna rank" testID="chances-rank-sheet" keyboard>
    <T size={13}>NEET AIR</T>
    <TextInput testID="chances-rank-air" accessibilityLabel="NEET AIR" value={a} onChangeText={(t) => setA(t.replace(/\D/g, "").slice(0, 7))} keyboardType="number-pad" placeholder="e.g. 25000"
      placeholderTextColor={colors.muted} style={[styles.input, { borderColor: colors.border, color: colors.onSurface }]} />
    {needs ? <>
      <T testID="chances-rank-ask" size={13}>{ask ?? "Apna state rank daalo"}</T>
      {own.line && !s ? <T testID="chances-rank-lookup" size={12} color={colors.muted}>{`${own.line} (official list)`}</T> : null}
      <TextInput testID="chances-rank-state" accessibilityLabel={ask ?? "State rank"} value={s} onChangeText={(t) => setS(t.replace(/\D/g, "").slice(0, 7))} keyboardType="number-pad"
        placeholder={st === "KL" ? "KEAM rank (jo pata ho)" : "Tamil Nadu merit rank"} placeholderTextColor={colors.muted} style={[styles.input, { borderColor: colors.border, color: colors.onSurface }]} />
    </> : null}
    <Press testID="chances-rank-save" accessibilityRole="button" accessibilityLabel="Save" onPress={save} style={[styles.save, { backgroundColor: colors.brand }]}><T w="bold" color={colors.onBrandPrimary}>Save</T></Press>
  </DSheet>;
}

function ShareSheet({ open, onClose, d, lines, counts, air }: { open: boolean; onClose: () => void; d: Resp; lines: Line[]; counts: Record<Band, number>; air: number | null }) {
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const [msg, setMsg] = useState("");
  const top = lines.filter((l): l is Extract<Line, { kind: "row" }> => l.kind === "row").slice(0, 3);
  const band = air ? rankBand(air) : "AIR —";
  const text = [`🎯 Meri chances · NEET 2025 · ${d.name} + MCC AIQ`, band, `Safe ${counts.Safe} · Possible ${counts.Possible} · Reach ${counts.Reach}`,
    ...top.map((l, i) => `${i + 1}. ${l.it.name} (${l.it.tag}, ${l.andaza ? "andaza · " : ""}${l.band})`), "", "Wit Cards app par apni list dekho"].join("\n");
  const msgOnly = () => void Linking.openURL(`https://api.whatsapp.com/send?text=${encodeURIComponent(text)}`).catch(() => setMsg("Share nahi khula. Dobara try karo."));
  const send = async () => {
    setMsg("");
    try {
      if (Platform.OS === "web" || !(await Sharing.isAvailableAsync())) { msgOnly(); return; }
      const uri = await captureRef(card, { format: "png", quality: 1, fileName: "Meri-chances" });
      await Sharing.shareAsync(uri, { mimeType: "image/png", dialogTitle: "Meri chances", UTI: "public.png" });
    } catch { setMsg("Share nahi khula. Dobara try karo."); }
  };
  return <DSheet visible={open} onClose={onClose} title="Meri chances share karo" testID="chances-share-sheet">
    <View ref={card} collapsable={false} testID="chances-share-card" style={[styles.card, { borderColor: colors.border, backgroundColor: colors.custom_cardRaised }]}>
      <T size={11} w="bold" color={colors.muted}>WIT CARDS · MERI CHANCES · NEET 2025</T>
      <T testID="chances-share-state" size={18} w="bold">{`${d.name} + MCC AIQ`}</T>
      <T testID="chances-share-band" size={14}>{band}</T>
      <T testID="chances-share-counts" size={13}>{`Safe ${counts.Safe} · Possible ${counts.Possible} · Reach ${counts.Reach}`}</T>
      {top.map((l, i) => <T key={i} testID={`chances-share-top-${i}`} size={12.5} numberOfLines={1}>{`${i + 1}. ${l.it.name} · ${l.it.tag}${l.andaza ? " · andaza" : ""} · ${l.band}`}</T>)}
      <T size={11} color={colors.muted}>Official 2025 data + andaza (label ke saath). Guarantee nahi.</T>
    </View>
    <Press testID="chances-share-send" accessibilityRole="button" accessibilityLabel="Share bhejo" onPress={() => void send()} style={[styles.save, { backgroundColor: colors.brand }]}><T w="bold" color={colors.onBrandPrimary}>Share</T></Press>
    {msg ? <T testID="chances-share-error" size={12.5} color={colors.error}>{msg}</T> : null}
  </DSheet>;
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  pad: { paddingHorizontal: 16 },
  gap: { gap: 10, paddingBottom: 8 },
  flex: { flex: 1 },
  right: { alignItems: "flex-end", maxWidth: "42%" },
  rowWrap: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  chips: { gap: 8, paddingRight: 16, alignItems: "center", height: 56 },
  chip: { height: 36, paddingHorizontal: 12, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center", flexShrink: 0, maxWidth: 260 },
  pickBtn: { minHeight: 48, borderWidth: 1, borderRadius: 14, paddingHorizontal: 14, flexDirection: "row", alignItems: "center", gap: 8 },
  head: { height: HEAD_H, flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  row: { height: ROW_H - 8, marginHorizontal: 16, marginBottom: 8, borderWidth: 1, borderRadius: 14, paddingHorizontal: 12, flexDirection: "row", alignItems: "center", gap: 10, overflow: "hidden" },
  dashed: { borderStyle: "dashed" },
  mrow: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 44, borderTopWidth: StyleSheet.hairlineWidth, paddingVertical: 8 },
  card: { borderWidth: 1, borderRadius: 16, padding: 16, gap: 8 },
  input: { minHeight: 48, borderWidth: 1, borderRadius: 12, paddingHorizontal: 12, fontSize: 16 },
  save: { minHeight: 48, borderRadius: 14, alignItems: "center", justifyContent: "center", marginTop: 8 },
  retry: { minHeight: 44, justifyContent: "center" },
});
