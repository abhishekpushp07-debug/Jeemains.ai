// Phase 106 (REQ-10603): the speed meter's dev page - real sessions with S1-S8 and the Speed Score. Behind the dev routes
// flag (EXPO_PUBLIC_DEV_ROUTES=1) and, on the server, preview only (/api/perf/v1/sessions is a 404 on production).
// No link from any screen.
import { Redirect } from "expo-router";
import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useTheme } from "@/src/theme";

type Row = { session: string; surface: string; channel: string; build?: string; device?: { model?: string; os?: string; memory_gb?: number }; last: string; batches: number;
  metrics: Record<string, number | null>; scores: Record<string, number | null>; speed_score: number | null; measured?: number };
const KEYS = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"];
const LABEL: Record<string, string> = { S1: "cold start", S2: "warm start", S3: "tap→frame p95", S4: "open p95", S5: "worst scroll fps", S6: "longest task", S7: "janky %", S8: "API p95" };

export default function PerfLab() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const [rows, setRows] = useState<Row[] | null>(null);
  const [err, setErr] = useState(false);
  const load = () => {
    setErr(false);
    fetch(`${process.env.EXPO_PUBLIC_BACKEND_URL}/api/perf/v1/sessions`).then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((d) => setRows(d.sessions)).catch(() => setErr(true));
  };
  useEffect(load, []);
  if (process.env.EXPO_PUBLIC_DEV_ROUTES !== "1" || !/preview\.emergentagent\.com|localhost|127\.0\.0\.1/.test(process.env.EXPO_PUBLIC_BACKEND_URL ?? "")) return <Redirect href="/" />; // Phase 107 (REQ-10703): never on a production backend
  return (
    <ScrollView testID="perf-lab" style={{ flex: 1, backgroundColor: colors.surface }} contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 24, paddingHorizontal: 16, gap: 12 }}>
      <Text style={[styles.h, { color: colors.text }]}>Speed meter</Text>
      <Pressable testID="perf-lab-reload" onPress={load} style={[styles.btn, { borderColor: colors.border }]}><Text style={{ color: colors.text }}>Reload</Text></Pressable>
      {err ? <Text testID="perf-lab-error" style={{ color: colors.textSecondary }}>Not available here (preview servers only), or the server did not answer.</Text> : null}
      {!rows && !err ? <ActivityIndicator testID="perf-lab-loading" /> : null}
      {rows?.length === 0 ? <Text testID="perf-lab-empty" style={{ color: colors.textSecondary }}>No sessions in the last 72 h.</Text> : null}
      {rows?.map((r) => (
        <View key={r.session} testID={`perf-lab-session-${r.session}`} style={[styles.card, { borderColor: colors.border }]}>
          <Text style={[styles.score, { color: colors.text }]}>{r.speed_score ?? "-"}<Text style={{ fontSize: 14, color: colors.textSecondary }}>  / 100 ({r.measured ?? 0}/8 measured) · {r.surface} · {r.channel} · {r.device?.model || r.device?.os || ""} {r.device?.memory_gb ? `${r.device.memory_gb} GB` : ""}</Text></Text>
          <Text style={{ color: colors.textSecondary, fontSize: 12 }}>{r.last.slice(0, 19).replace("T", " ")} · {r.batches} batch{r.batches === 1 ? "" : "es"} · build {r.build || "-"}</Text>
          {KEYS.map((k) => (
            <Text key={k} style={{ color: colors.text, fontSize: 13 }}>{k} {LABEL[k]}: {r.metrics[k] ?? "-"} → {r.scores[k] ?? "-"}</Text>
          ))}
        </View>
      ))}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  h: { fontSize: 24, fontWeight: "700" },
  btn: { alignSelf: "flex-start", borderWidth: 1, borderRadius: 12, paddingHorizontal: 16, paddingVertical: 10, minHeight: 44, justifyContent: "center" },
  card: { borderWidth: 1, borderRadius: 16, padding: 16, gap: 4 },
  score: { fontSize: 28, fontWeight: "700" },
});
