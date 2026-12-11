// A gang invite link (REQ-355–357): a Wit Cards preview with one Join button.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { SaveProgressPrompt } from "@/src/account/SaveProgressPrompt";
import { PrimaryButton } from "@/src/account/ui";
import { useWho } from "@/src/duel/api";
import { EmblemBadge, GangPreview, RecordLine } from "@/src/duel/gangs";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { Screen } from "@/src/layout/Screen";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export default function JoinGang() {
  const { g: gid, c: code } = useLocalSearchParams<{ g: string; c: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const { account, ready } = useAccount();
  const who = useWho();
  const [p, setP] = useState<GangPreview | null>(null);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const [ask, setAsk] = useState(false);
  useEffect(() => {
    if (!ready || !account) return;
    void rf<GangPreview | { member: true }>(`/gangs/${gid}?code=${encodeURIComponent(code || "")}`, who)
      .then((v) => (v.member ? router.replace({ pathname: "/rapid/gang/[gid]", params: { gid } }) : setP(v as GangPreview))).catch((e) => setErr(e.message));
  }, [ready, account?.name]); // eslint-disable-line react-hooks/exhaustive-deps
  const join = async () => {
    setBusy(true); setErr("");
    try { await rf(`/gangs/${gid}/join`, who, { method: "POST", body: { code: (code || "").toUpperCase() } }); router.replace({ pathname: "/rapid/gang/[gid]", params: { gid } }); }
    catch (e) { setErr(e instanceof Error ? e.message : "Something went wrong."); } finally { setBusy(false); }
  };
  return (
    <Screen testID="join-gang" opaque>
      <View style={[styles.top, { paddingTop: insets.top + 8 }]}>
        <RoundButton testID="join-gang-back" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={() => router.replace("/quiz")} />
        <T variant="headline">Wit Cards gang invite</T>
      </View>
      <View style={styles.body}>
        {ready && !account ? (
          <GlassCard style={styles.card}>
            <T variant="callout" tone="secondary">Save your progress first: gangs need a free Wit Cards account.</T>
            <PrimaryButton testID="join-gang-sign-in" label="Save your progress" onPress={() => setAsk(true)} />
          </GlassCard>
        ) : !p && !err ? <Skeleton rows={2} height={90} testID="join-gang-loading" /> : (
          <GlassCard style={styles.card}>
            {p ? (
              <>
                <View style={styles.head}><EmblemBadge emblem={p.emblem} size={64} /><View style={styles.flex}><T variant="title" numberOfLines={2}>{p.name}</T>
                  <T variant="caption" tone="secondary">{p.kind === "batch" ? "Batch · class" : "Gang · friends"} · {p.size}/{p.max} · led by {p.leader}</T><RecordLine r={p.record} /></View></View>
                <GlossyCTA testID="join-gang-join" label="Join gang" icon="gang" busy={busy} onPress={() => void join()} />
              </>
            ) : null}
            {err ? <T testID="join-gang-error" variant="callout" style={{ color: colors.ruby }}>{err}</T> : null}
          </GlassCard>
        )}
      </View>
      <SaveProgressPrompt open={ask} notNow={() => setAsk(false)} close={() => setAsk(false)} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  top: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingBottom: 8 },
  body: { paddingHorizontal: 16, paddingTop: 8, maxWidth: 600, width: "100%", alignSelf: "center" },
  card: { padding: 16, gap: 14 },
  head: { flexDirection: "row", alignItems: "center", gap: 14 },
  flex: { flex: 1, minWidth: 0 },
});
