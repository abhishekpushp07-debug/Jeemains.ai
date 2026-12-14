// Trophy Room → Rewards (REQ-483, in this order): streak card, Diamond Rush, daily quests, Diamond Vault, the Trophy Cabinet
// and the 10 badges (3 per row, earned in gold, locked dimmed).
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, View } from "react-native";

import { TrophyCabinet } from "@/src/cup/TrophyCabinet";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { rf } from "@/src/rapid/api";
import { DailyRewards } from "@/src/store/DailyRewards";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Prof = { streak: number; best_streak: number; freezes: number; played_today: boolean; diamonds: Record<string, number>; best_phoenix: number;
  badges: { id: string; title: string; body: string; earned: boolean }[] };

export function RewardsSection() {
  const { colors } = useTheme();
  const router = useRouter();
  const who = useWho();
  const [p, setP] = useState<Prof | null>(null);
  useFocusEffect(useCallback(() => { if (who.token || who.guestId) void rf<Prof>("/profile", who).then(setP).catch(() => {}); }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  const held = p ? Object.values(p.diamonds).reduce((a, b) => a + b, 0) : 0;
  return (
    <View testID="rewards-section" style={styles.gap}>
      {p ? (
        <GlassCard testID="rewards-streak" style={[styles.card, styles.row]}>
          <View style={[styles.halo, { borderColor: p.streak ? colors.ruby : colors.hairline }]}><Icon name="flame" size={26} color={p.streak ? colors.ruby : colors.textTertiary} filled={!!p.streak} /></View>
          <View style={styles.flex}>
            <T testID="rewards-streak-days" variant="headline">{`${p.streak} day streak`}</T>
            <T variant="caption" tone="secondary">{`Best ${p.best_streak} · ${p.freezes} streak freeze${p.freezes === 1 ? "" : "s"}`}</T>
            <T testID="rewards-streak-note" variant="caption" style={{ color: p.played_today ? colors.emerald : colors.gold }}>
              {p.played_today ? "Done for today. See you tomorrow!" : "Play one match today to keep it burning."}
            </T>
          </View>
        </GlassCard>
      ) : null}
      <DailyRewards />
      <PressScale testID="rewards-vault" accessibilityRole="button" onPress={() => router.push("/rapid/vault")}>
        <GlassCard style={[styles.card, styles.row]}>
          <View style={[styles.halo, { borderColor: colors.sapphire }]}><Icon name="gem" size={24} color={colors.sapphire} /></View>
          <View style={styles.flex}>
            <T variant="headline">Diamond Vault</T>
            <T variant="caption" tone="secondary">{`${held} diamond${held === 1 ? "" : "s"} held · longest Phoenix ${p?.best_phoenix ?? 0}`}</T>
          </View>
          <Icon name="chevronRight" size={18} color={colors.textSecondary} />
        </GlassCard>
      </PressScale>
      <TrophyCabinet />
      {p ? (
        <GlassCard testID="rewards-badges" style={styles.card}>
          <T variant="eyebrow" style={{ color: colors.gold }}>Trophies</T>
          <View style={styles.grid}>
            {p.badges.map((b) => (
              <View key={b.id} testID={`badge-${b.id}`} style={[styles.badge, { borderColor: b.earned ? colors.gold : colors.hairline, opacity: b.earned ? 1 : 0.5 }]}>
                <Icon name={b.earned ? "trophy" : "lock"} size={22} color={b.earned ? colors.gold : colors.textTertiary} filled={b.earned} />
                <T variant="label" numberOfLines={2} style={styles.center}>{b.title}</T>
                <T variant="caption" tone="tertiary" numberOfLines={3} style={styles.center}>{b.body}</T>
              </View>
            ))}
          </View>
        </GlassCard>
      ) : null}
    </View>
  );
}

const styles = StyleSheet.create({
  gap: { gap: 10 },
  flex: { flex: 1, minWidth: 0 },
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 12 },
  halo: { width: 52, height: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  badge: { width: "31%", minHeight: 124, borderWidth: 1, borderRadius: 16, padding: 8, alignItems: "center", gap: 4 },
  center: { textAlign: "center" },
});
