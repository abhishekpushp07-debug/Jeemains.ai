// Phase 130 (REQ-13015..13017): a names-only medical college page for a state-quota college that has no college page of its own.
// Official name as printed, state, city where printed, govt / private as printed - no logo, no photo (P108 rule) - and that state's
// quota rows by round, quota and category with each round's own source line.
import { router } from "expo-router";
import React, { useEffect, useState } from "react";
import { ActivityIndicator, Linking, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Header, Press, T } from "@/src/jl/components/ui";
import { PaletteContext, rankColors as colors } from "@/src/jl/theme";
import { fmtRank } from "./neetApi";

type Row = [string, string, string, string, string, number, number | null, number];
type Page = { id: string; name: string; state: string; city: string | null; type: string | null; type_from: string | null; mcc_name: string | null; kind: string;
  states: { state: string; name: string; label: string; rank_label: string; official_name: string; rows: Row[]; rounds: { key: string; label: string; source?: string; title?: string; dated?: string }[];
    source: { title: string; url: string } }[] };
const BASE = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api/rank/neet/state`;
const PAGE = { ...colors, surfaceSecondary: colors.custom_cardRaised }; // iteration 121: the header's back circle on the dark page

export function NamesOnlyCollege({ id }: { id: string }) {
  const insets = useSafeAreaInsets();
  const [p, setP] = useState<Page | null>(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    let live = true;
    fetch(`${BASE}/catalog/${encodeURIComponent(id)}`).then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then((j) => { if (live) setP(j); }).catch(() => { if (live) setErr(true); });
    return () => { live = false; };
  }, [id]);
  // iteration 120: the route sits outside the Rank tab's palette provider -> provide the same (dark rank) palette here
  return <PaletteContext.Provider value={PAGE}><View style={[styles.root, { backgroundColor: colors.surface, paddingTop: insets.top + 8 }]} testID="med-names-page">
    <Header title={p?.name ?? "College"} eyebrow="State quota · names-only page" onBack={() => (router.canGoBack() ? router.back() : router.replace("/rank"))} testID="med-names-header" backTestID="med-names-back" />
    {!p && !err ? <ActivityIndicator testID="med-names-loading" color={colors.brand} /> : null}
    {err ? <T testID="med-names-error" size={14} color={colors.muted} style={styles.pad}>Yeh page nahi mila.</T> : null}
    {p ? <ScrollView contentContainerStyle={[styles.pad, { paddingBottom: insets.bottom + 24 }]}>
      <T testID="med-names-facts" size={13} color={colors.muted}>{[p.state, p.city, p.type ? `${p.type} (as printed)` : null].filter(Boolean).join(" · ")}</T>
      {p.mcc_name && p.mcc_name !== p.name ? <T size={12} color={colors.muted}>MCC name: {p.mcc_name}</T> : null}
      <T size={12} color={colors.muted}>Sirf official naam aur state quota rows. Logo / photo nahi.</T>
      {p.states.map((s) => <View key={s.state} testID={`med-names-state-${s.state}`} style={[styles.card, { borderColor: colors.border }]}>
        <T size={15} w="bold">{s.label}</T>
        <T size={12} color={colors.muted}>{s.official_name} · {s.rank_label}</T>
        {s.rounds.filter((r) => s.rows.some((x) => x[4] === r.key)).map((r) => <View key={r.key} style={styles.gap}>
          <T size={13} w="medium">{r.label}</T>
          {s.rows.filter((x) => x[4] === r.key).sort((a, b) => a[5] - b[5]).map((x) => <View key={`${x[1]}-${x[2]}-${x[3]}`} style={[styles.row, { borderColor: colors.border }]} testID={`med-names-row-${s.state}-${r.key}-${x[2].replace(/\W+/g, "-")}-${x[3].replace(/\W+/g, "-")}`}>
            <T size={12.5} style={styles.flex} color={colors.onSurface}>{x[1]} · {x[2]} · {x[3]}</T>
            <T size={13.5} w="bold">{fmtRank(x[5])}</T>
          </View>)}
          <Press testID={`med-names-source-${s.state}-${r.key}`} accessibilityRole="link" onPress={() => void Linking.openURL(r.source ?? s.source.url)}>
            <T size={11} color={colors.info}>Source: {r.title ?? s.source.title}{r.dated ? ` (${r.dated})` : ""}</T>
          </Press>
        </View>)}
      </View>)}
    </ScrollView> : null}
  </View></PaletteContext.Provider>;
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  pad: { paddingHorizontal: 16, gap: 12 },
  card: { borderWidth: 1, borderRadius: 16, padding: 16, gap: 10 },
  gap: { gap: 6 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, borderTopWidth: StyleSheet.hairlineWidth, paddingVertical: 8 },
  flex: { flex: 1 },
});
