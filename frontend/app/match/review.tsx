// Phase 120b (REQ-12004): a finished Match round's results view from Battles - score, stars, time, level and the pairs of
// that round's deck (the round's own immutable pack, so it shows what was played), with Replay.
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { roundReview, type RoundReview } from "@/src/match/state/api";
import { Star } from "@/src/match/ui/game/HudV5";
import { MatchGate } from "@/src/match/ui/setup/gate";
import { useTheme } from "@/src/theme";
import { SheetButton, SheetText, useWaterHue, WaterSheet, WaterWash } from "@/src/tint/water";
import { T } from "@/src/type/Text";

export default function MatchReviewScreen() {
  return <MatchGate><Review /></MatchGate>;
}

const secs = (ms: number) => `${Math.floor(ms / 60000)}:${String(Math.round((ms % 60000) / 1000)).padStart(2, "0")}`;

function Review() {
  const { id } = useLocalSearchParams<{ id?: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const wHue = useWaterHue();
  const { token, guestId } = useAccount();
  const [r, setR] = useState<RoundReview | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => {
    if (!id || (!token && !guestId)) return;
    roundReview({ token, guestId }, id).then(setR).catch((e) => setErr(e?.status === 404 ? "Yeh round nahi mila." : "Internet nahi mil raha. Net check karke dobara try karo."));
  }, [id, token, guestId]);
  const back = () => (router.canGoBack() ? router.back() : router.replace("/battles" as never));
  const replay = () => r && router.replace({ pathname: "/match/play", params: { chapter_ids: r.chapter_ids.join(","), level: String(r.level), replay: r.session_id, names: r.chapter_titles.filter(Boolean).join(" + ") } } as never);
  return (
    <Screen testID="match-review-screen" opaque>
      <WaterWash inside />
      <ScrollView contentContainerStyle={[styles.body, { paddingTop: insets.top + 16, paddingBottom: insets.bottom + 28 }]}>
        <WaterSheet testID="match-review-sheet" style={styles.sheet}>
          <View style={{ alignSelf: "flex-start" }}><SheetButton testID="match-review-back" label="Back" icon="chevronLeft" onPress={back} /></View>
          <SheetText testID="match-review-title" variant="title" accessibilityRole="header" numberOfLines={2}>{r ? r.chapter_titles.filter(Boolean).join(" + ") || "Match round" : "Match round"}</SheetText>
        </WaterSheet>
        {err ? <T testID="match-review-error" variant="callout" tone="secondary" style={styles.center}>{err}</T>
          : !r ? <ActivityIndicator testID="match-review-loading" style={{ marginTop: 40 }} color={colors.onSurface} /> : <>
            <GlassCard testID="match-review-summary" style={styles.summary} tint={wHue}>
              <View style={styles.stat}><T testID="match-review-score" variant="display">{r.score}</T><T variant="caption" tone="tertiary">Score</T></View>
              <View style={styles.stat}>
                <View testID="match-review-stars" accessible accessibilityLabel={`${r.stars} of 3 stars`} style={styles.stars}>{[1, 2, 3].map((n) => <Star key={n} on={r.stars >= n} size={20} />)}</View>
                <T variant="caption" tone="tertiary">{r.cleared ? "Cleared" : "Not cleared"}</T>
              </View>
              <View style={styles.stat}><T testID="match-review-time" variant="headline">{secs(r.elapsed_ms)}</T><T variant="caption" tone="tertiary">Time · L {r.level}</T></View>
            </GlassCard>
            <T variant="eyebrow" tone="tertiary" style={styles.eyebrow}>{`IS ROUND KE PAIRS · ${r.sets.length}`}</T>
            {r.sets.map((s, i) => (
              <GlassCard key={s.set_id} testID={`match-review-set-${i}`} style={styles.set} tint={wHue}>
                <View style={styles.setHead}>
                  <T variant="label" style={{ flex: 1, color: colors.onSurface }}>{s.anchor ?? s.set_id}</T>
                  {s.done ? <Icon name="check" size={16} color={colors.gold} /> : null}
                </View>
                {s.facts.map((f, k) => <T key={k} variant="callout" tone="secondary">{`• ${f}`}</T>)}
              </GlassCard>
            ))}
            <Pressable testID="match-review-replay" accessibilityRole="button" accessibilityLabel="Replay this round" onPress={replay}
              style={({ pressed }) => [styles.replay, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim, opacity: pressed ? 0.8 : 1 }]}>
              <Icon name="repeat" size={18} color={colors.ctaLabel} /><T variant="label" style={{ color: colors.ctaLabel }}>Replay</T>
            </Pressable>
          </>}
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  body: { paddingHorizontal: 20, gap: 12, width: "100%", maxWidth: 640, alignSelf: "center" },
  sheet: { marginHorizontal: -8, gap: 10, paddingVertical: 16 },
  center: { textAlign: "center", marginTop: 32 },
  summary: { flexDirection: "row", justifyContent: "space-around", alignItems: "center", paddingVertical: 18 },
  stat: { alignItems: "center", gap: 4 },
  stars: { flexDirection: "row", gap: 2 },
  eyebrow: { marginTop: 8 },
  set: { padding: 14, gap: 6 },
  setHead: { flexDirection: "row", alignItems: "center", gap: 8 },
  replay: { marginTop: 8, minHeight: 48, borderRadius: 24, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8 },
});
