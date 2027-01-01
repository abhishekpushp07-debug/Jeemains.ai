// Phase 107 (REQ-10704/10705/10711): the owner's production speed page and error digest. No link from any screen;
// the owner opens /owner-speed and enters the admin token (OWNER_ADMIN_TOKEN). The token is kept in memory only.
// Without a valid token the server answers 404 and this page shows nothing but the token box.
import { useState } from "react";
import { ActivityIndicator, Platform, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { Redirect } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useTheme } from "@/src/theme";

type Row = { surface: string; channel: string; build?: string; last: string; speed_score: number | null; scores: Record<string, number | null>; metrics: Record<string, number | null> };
type ScreenRow = { screen: string; opens: number; open_ms: number | null; net_ms: number | null; render_ms: number | null; kb: number | null };
type Data = { sessions: Row[]; count: number; by_surface: Record<string, { sessions: number; listed: number; median_speed_score: number | null }>; screens?: ScreenRow[] };
type Err = { day: string; name: string; screen: string; surface: string; build: string; count: number };

const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;

/** Phase 144 (REQ-14402): never in a release native build (web keeps it, behind the owner token), whatever the env says. */
export default function OwnerSpeed() {
  if (Platform.OS !== "web" && !__DEV__) return <Redirect href="/" />;
  return <OwnerSpeedScreen />;
}

function OwnerSpeedScreen() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const [token, setToken] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const [data, setData] = useState<Data | null>(null);
  const [errs, setErrs] = useState<{ errors: Err[]; total: number } | null>(null);
  const [crashes, setCrashes] = useState<{ crashes: { message: string; count: number; fatal: number; screen: string; device: string; app_version: string; last: string }[]; total: number } | null>(null);

  const load = async () => {
    setBusy(true); setMsg(null);
    try {
      const h = { "X-Owner-Token": token.trim() };
      const [a, b, c] = await Promise.all([fetch(`${BASE}/api/perf/v1/owner/sessions`, { headers: h }), fetch(`${BASE}/api/perf/v1/owner/errors`, { headers: h }),
        fetch(`${BASE}/api/perf/v1/owner/client-errors`, { headers: h })]);
      if (a.status !== 200) { setData(null); setErrs(null); setMsg("Token sahi nahi hai."); return; }
      setData(await a.json()); setErrs(b.status === 200 ? await b.json() : null); setCrashes(c.status === 200 ? await c.json() : null);
    } catch { setMsg("Network nahi mila - phir try karo."); } finally { setBusy(false); }
  };

  const t = { color: colors.text };
  const s2 = { color: colors.textSecondary };
  return (
    <View style={[styles.root, { backgroundColor: colors.surfaceSecondary }]} testID="owner-speed-screen">
      <ScrollView contentContainerStyle={{ paddingTop: insets.top + 16, paddingBottom: insets.bottom + 24, paddingHorizontal: 16, gap: 12 }} keyboardShouldPersistTaps="handled">
        <Text style={[styles.h1, t]}>Owner · Speed</Text>
        <View style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]}>
          <TextInput allowFontScaling={false} testID="owner-speed-token-input" value={token} onChangeText={setToken} placeholder="Admin token" placeholderTextColor={colors.textTertiary}
            secureTextEntry autoCapitalize="none" autoCorrect={false} onSubmitEditing={load} style={[styles.input, t, { borderColor: colors.border }]} />
          <Pressable testID="owner-speed-load-button" onPress={load} disabled={busy || token.trim().length < 8} style={[styles.btn, { backgroundColor: colors.brandPrimary, opacity: token.trim().length < 8 ? 0.5 : 1 }]}>
            {busy ? <ActivityIndicator color={colors.surface} /> : <Text style={[styles.btnText, { color: colors.surface }]}>Dekho</Text>}
          </Pressable>
          {msg ? <Text testID="owner-speed-message" style={s2}>{msg}</Text> : null}
        </View>
        {data ? (
          <View style={styles.gap} testID="owner-speed-summary">
            {Object.entries(data.by_surface).map(([k, v]) => (
              <View key={k} style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]} testID={`owner-speed-surface-${k}`}>
                <Text style={[styles.h2, t]}>{k === "web" ? "Web" : "Phone (APK/iOS)"}</Text>
                <Text style={s2}>{v.sessions} sessions (latest {v.listed} scored) · Speed Score {v.median_speed_score ?? "—"}</Text>
              </View>
            ))}
            {data.screens?.length ? (
              <View style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]} testID="owner-speed-screens">
                <Text style={[styles.h2, t]}>Screen-wise (median): open · network · render · KB</Text>
                {data.screens.map((r) => <Text key={r.screen} style={s2}>{r.screen} ×{r.opens}: {r.open_ms ?? "—"} ms · {r.net_ms ?? "—"} · {r.render_ms ?? "—"} · {r.kb ?? "—"} KB</Text>)}
              </View>
            ) : null}
            {data.sessions.slice(0, 40).map((r, i) => (
              <View key={i} style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]} testID={`owner-speed-session-${i}`}>
                <Text style={[styles.h2, t]}>{r.speed_score ?? "—"} · {r.surface} · {r.channel} · {r.build ?? ""}</Text>
                <Text style={s2}>{["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"].map((k) => `${k} ${r.metrics[k] ?? "—"}`).join("  ")}</Text>
                <Text style={[styles.small, s2]}>{r.last.slice(0, 16).replace("T", " ")}</Text>
              </View>
            ))}
          </View>
        ) : null}
        {errs ? (
          <View style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]} testID="owner-speed-errors">
            <Text style={[styles.h2, t]}>Errors (7 din): {errs.total}</Text>
            {errs.errors.slice(0, 30).map((e, i) => <Text key={i} style={s2}>{e.day} · {e.name} · {e.screen} · {e.surface} {e.build} × {e.count}</Text>)}
          </View>
        ) : null}
        {crashes ? (
          <View style={[styles.card, { backgroundColor: colors.surface, borderColor: colors.border }]} testID="owner-app-crashes">
            <Text style={[styles.h2, t]}>App crashes (14 din): {crashes.total}</Text>
            {crashes.crashes.slice(0, 40).map((e, i) => (
              <Text key={i} style={s2} testID={`owner-app-crash-${i}`}>{String(e.last).slice(0, 16)} · {e.fatal ? `fatal ${e.fatal} · ` : ""}{e.message.slice(0, 120)} · {e.screen} · {e.device} {e.app_version} × {e.count}</Text>
            ))}
          </View>
        ) : null}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  gap: { gap: 12 },
  h1: { fontSize: 24, fontWeight: "700" },
  h2: { fontSize: 15, fontWeight: "600" },
  small: { fontSize: 12 },
  card: { borderWidth: 1, borderRadius: 16, padding: 16, gap: 8 },
  input: { borderWidth: 1, borderRadius: 12, height: 48, paddingHorizontal: 12, fontSize: 16 },
  btn: { height: 48, borderRadius: 12, alignItems: "center", justifyContent: "center" },
  btnText: { fontSize: 16, fontWeight: "600" },
});
