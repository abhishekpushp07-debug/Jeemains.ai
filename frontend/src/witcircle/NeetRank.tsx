// Witcircle part 5: NEET's Rank tab. Only official numbers (NTA, MCC) that two people have checked and the owner has
// turned on (GET /api/rank/neet, backend/wc_rank.py), each with its source and pages. Until one is on, the tab says the
// official numbers are coming. Nothing here is an estimate.
import React from "react";
import { Linking, RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { BACKEND } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { Press, T } from "@/src/components/ui";
import { DCard } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { wcHeaders } from "./build";
import { NeetSoon } from "./NeetSoon";

type Table = { id: string; title: string; rows: [string, string][]; source: { name: string; url: string; pages: string }; row_pages?: (number | null)[] };

const read = (signal?: AbortSignal) =>
  fetch(`${BACKEND}/api/rank/neet`, { signal, headers: wcHeaders() }).then(r => (r.ok ? r.json() : Promise.reject(r.status))) as Promise<{ tables: Table[] }>;

export function NeetRank() {
  const insets = useSafeAreaInsets();
  const res = useCached<{ tables: Table[] }>("wc.neet.rank", read);
  const tables = res.data?.tables;
  if (tables && !tables.length) {
    return <NeetSoon testID="neet-rank-soon" title="NEET Rank" line="NTA aur MCC ke official numbers, unke source document se mila kar, yahan aayenge. Andaaze nahi, sirf official." />;
  }
  return (
    <ScrollView testID="neet-rank" style={st.root} refreshControl={<RefreshControl refreshing={false} onRefresh={res.reload} />}
      contentContainerStyle={{ paddingTop: insets.top + space.lg, paddingBottom: insets.bottom + space.xxl, paddingHorizontal: space.lg, gap: space.lg }}>
      <View style={{ gap: 2 }}>
        <T w="heavy" size={26}>NEET Rank</T>
        <T size={14} color={colors.muted}>Sirf official numbers, har ek ke saath uska source.</T>
      </View>
      {(tables ?? []).map(t => (
        <DCard key={t.id} testID={`neet-rank-${t.id}`} style={st.card}>
          <T w="heavy" size={17}>{t.title}</T>
          {t.rows.map(([a, b], i) => (
            <View key={a} style={st.row}>
              <T size={14} color={colors.muted} style={{ flex: 1 }}>{a}</T>
              <T w="bold" size={14} style={st.value}>{b}</T>
              {t.row_pages?.[i] ? <T testID={`neet-rank-${t.id}-page-${i}`} size={11} color={colors.muted} style={st.page}>{`p. ${t.row_pages[i]}`}</T> : null}
            </View>
          ))}
          <Press testID={`neet-rank-${t.id}-source`} onPress={() => { void Linking.openURL(t.source.url); }} accessibilityLabel={`Source: ${t.source.name}`} style={st.source}>
            <Glyph name="file-document-outline" size={16} color={colors.brandText} />
            <T size={12} color={colors.brandText} style={{ flex: 1 }}>{`Source: ${t.source.name}, pages ${t.source.pages}`}</T>
          </Press>
        </DCard>
      ))}
      {!tables && res.error ? <T testID="neet-rank-offline" size={13} color={colors.muted}>Abhi padh nahi paaye. Neeche kheench kar dobara try karo.</T> : null}
    </ScrollView>
  );
}

const st = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.surface },
  card: { gap: space.sm, padding: space.lg },
  row: { flexDirection: "row", gap: space.md, paddingVertical: 6, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: colors.border },
  value: { textAlign: "right", flexShrink: 1 },
  page: { minWidth: 28, textAlign: "right", paddingTop: 2 },
  source: { flexDirection: "row", gap: space.xs, alignItems: "flex-start", paddingTop: space.sm, minHeight: 44 },
});
