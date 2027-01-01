// Phase 144 (REQ-14409): Me → Blocked players, with Unblock.
import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, View } from "react-native";

import { AuthShell, Card, ErrorLine } from "@/src/account/ui";
import { useWho } from "@/src/duel/api";
import { loadBlocked, unblockPlayer, useBlocked } from "@/src/moderation/store";
import { useTheme } from "@/src/theme";

export default function BlockedPlayers() {
  const { colors } = useTheme();
  const who = useWho();
  const { rows } = useBlocked();
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState<string | null>(null);

  useEffect(() => {
    loadBlocked(who, true).catch((e) => setErr(e instanceof Error ? e.message : "Couldn't load.")).finally(() => setLoading(false));
  }, [who.token]); // eslint-disable-line react-hooks/exhaustive-deps

  const unblock = async (pid: string) => {
    setBusy(pid); setErr(null);
    try { await unblockPlayer(who, pid); } catch (e) { setErr(e instanceof Error ? e.message : "Couldn't unblock."); } finally { setBusy(null); }
  };

  return (
    <AuthShell testID="blocked-players-screen" title="Blocked players" subtitle="They can't challenge you, add you or invite you to a gang. You see them as “Blocked player”.">
      <Card testID="blocked-players-card">
        {loading ? <ActivityIndicator testID="blocked-players-loading" color={colors.brandPrimary} /> : rows.length === 0 ? (
          <Text testID="blocked-players-empty" style={[styles.empty, { color: colors.textSecondary }]}>You haven't blocked anyone.</Text>
        ) : rows.map((r, i) => (
          <View key={r.pid} testID={`blocked-row-${r.pid}`} style={[styles.row, i > 0 && { borderTopWidth: StyleSheet.hairlineWidth, borderTopColor: colors.divider }]}>
            <Text style={[styles.name, { color: colors.text }]} numberOfLines={1}>{r.name}</Text>
            <Pressable testID={`unblock-${r.pid}`} accessibilityRole="button" accessibilityLabel={`Unblock ${r.name}`} disabled={busy === r.pid} onPress={() => void unblock(r.pid)}
              style={({ pressed }) => [styles.btn, { borderColor: colors.borderStrong, backgroundColor: colors.surfaceSecondary, opacity: pressed || busy === r.pid ? 0.6 : 1 }]}>
              <Text style={[styles.btnText, { color: colors.text }]}>{busy === r.pid ? "…" : "Unblock"}</Text>
            </Pressable>
          </View>
        ))}
        {err ? <ErrorLine testID="blocked-players-error" text={err} /> : null}
      </Card>
    </AuthShell>
  );
}

const styles = StyleSheet.create({
  empty: { fontSize: 15, lineHeight: 21, paddingVertical: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 56 },
  name: { flex: 1, fontSize: 16, fontWeight: "600" },
  btn: { minHeight: 44, paddingHorizontal: 16, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  btnText: { fontSize: 15, fontWeight: "600" },
});
