// Phase 71 (REQ-7106): Terms / Privacy / Delete-account text - one source (GET /api/legal/<doc>), the same text as the public
// pages (/api/legal/<doc>.html). Rendered with the existing account glass primitives; no new styling.
import { useEffect, useState } from "react";
import { ActivityIndicator, View } from "react-native";

import { call } from "@/src/account/api";
import { Card } from "@/src/account/ui";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Doc = { title: string; draft: string; updated: string; contact: string; sections: { h: string; p: string }[] };

export function LegalDoc({ doc, testID }: { doc: "terms" | "privacy" | "delete-account"; testID: string }) {
  const { colors } = useTheme();
  const [d, setD] = useState<Doc | null>(null);
  const [err, setErr] = useState(false);
  useEffect(() => {
    let alive = true;
    void call<Doc>("GET", `/legal/${doc}`).then((r) => { if (alive) { if (r.ok) setD(r.data); else setErr(true); } });
    return () => { alive = false; };
  }, [doc]);
  if (err) return <T testID={`${testID}-error`} variant="callout" tone="secondary">Couldn't load this page. Check your internet and open it again.</T>;
  if (!d) return <View testID={`${testID}-loading`} style={{ paddingVertical: 24 }}><ActivityIndicator color={colors.brand} /></View>;
  return (
    <View testID={testID} style={{ gap: 12 }}>
      <T testID={`${testID}-draft`} variant="caption" tone="tertiary">{d.draft ? `${d.draft} · ` : ""}Updated {d.updated}</T>
      {d.sections.map((s, i) => (
        <Card key={s.h} testID={`${testID}-section-${i}`}>
          <T variant="headline">{s.h}</T>
          <T variant="callout" tone="secondary">{s.p}</T>
        </Card>
      ))}
      <T variant="caption" tone="tertiary">Contact: {d.contact}</T>
    </View>
  );
}
