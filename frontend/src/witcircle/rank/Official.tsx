// NTA's official NEET tables under Rank World: only those matched with their source document and turned on by the owner
// (GET /api/rank/neet, backend/wc_rank.py), each with its source and pages. One opens at a time; none on, nothing shows.
import React, { useState } from "react";
import { Linking, StyleSheet, View } from "react-native";
import { BACKEND } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { rankColors as colors, space } from "@/src/theme";
import { Strip } from "@/src/rank/controls";
import { wcHeaders } from "../build";

type Table = { id: string; title: string; rows: [string, string][]; source: { name: string; url: string; pages: string }; row_pages?: (number | null)[] };

const read = (signal?: AbortSignal) =>
  fetch(`${BACKEND}/api/rank/neet`, { signal, headers: wcHeaders() }).then(r => (r.ok ? r.json() : Promise.reject(r.status))) as Promise<{ tables: Table[] }>;

export function Official() {
  const res = useCached<{ tables: Table[] }>("wc.neet.rank", read);
  const [open, setOpen] = useState<string | null>(null);
  const tables = res.data?.tables ?? [];
  if (!tables.length) return null;
  return <Strip title="NTA ke official numbers" testID="neet-rank-official">
    {tables.map(t => {
      const on = open === t.id;
      return <View key={t.id} testID={`neet-rank-${t.id}`} style={st.table}>
        <Press testID={`neet-rank-${t.id}-open`} onPress={() => setOpen(on ? null : t.id)} accessibilityState={{ expanded: on }} accessibilityLabel={t.title} scaleTo={0.99} style={st.head}>
          <T w="bold" size={13.5} style={{ flex: 1 }}>{t.title}</T>
          <Glyph name={on ? "chevron-down" : "chevron-right"} size={18} color={colors.muted} />
        </Press>
        {on ? <>
          {t.rows.map(([a, b], i) => <View key={a} style={st.row}>
            <T size={13} color={colors.muted} style={{ flex: 1 }}>{a}</T>
            <T w="bold" size={13} style={st.value}>{b}</T>
            {t.row_pages?.[i] ? <T testID={`neet-rank-${t.id}-page-${i}`} size={11} color={colors.custom_dim} style={st.page}>{`p. ${t.row_pages[i]}`}</T> : null}
          </View>)}
          <Press testID={`neet-rank-${t.id}-source`} onPress={() => { void Linking.openURL(t.source.url); }} accessibilityLabel={`Source: ${t.source.name}`} style={st.source}>
            <Glyph name="file-document-outline" size={16} color={colors.brandText} />
            <T size={12} color={colors.brandText} style={{ flex: 1 }}>{`Source: ${t.source.name}, pages ${t.source.pages}`}</T>
          </Press>
        </> : null}
      </View>;
    })}
  </Strip>;
}

const st = StyleSheet.create({
  table: { borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: colors.custom_cardLineStrong },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 48 },
  row: { flexDirection: "row", gap: space.md, paddingVertical: 6, borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: colors.custom_barLine },
  value: { textAlign: "right", flexShrink: 1 },
  page: { minWidth: 28, textAlign: "right", paddingTop: 2 },
  source: { flexDirection: "row", gap: space.xs, alignItems: "flex-start", paddingVertical: space.sm, minHeight: 44 },
});
