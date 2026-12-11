// Practice rival (REQ-264–266): the old app's simulate_bot — the rival answers on its own clock (one card every
// bot.pace seconds from the start), its hits fixed per match, the rubber band once the student has 5+ right, and its
// score never goes down. The "Your rival" card shows it in the match and on the result.
import { StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Bot } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

/** The rival's score now: n = floor((now − start) / pace) cards answered, from the same hits as the server's botScores. */
export function liveBot(bot: Bot, total: number, seconds: number, me: number, prev: number): number {
  let s = bot.seed >>> 0;
  const n = Math.max(0, Math.min(total, Math.floor(seconds / bot.pace)));
  let hits = 0;
  for (let i = 0; i < n; i++) { s = (s * 1664525 + 1013904223) >>> 0; if (s / 4294967296 < bot.acc) hits++; }
  const natural = Math.max(prev, hits);
  if (me >= 5 && natural >= me) return prev >= me ? prev : Math.max(prev, me - bot.gap); // held until the student overtakes
  return natural;
}

export function RivalCard({ me, rival, testID, note }: { me: number; rival: number; testID: string; note?: string }) {
  const { colors } = useTheme();
  return (
    <GlassCard testID={testID} style={styles.card}>
      <View style={[styles.avatar, { backgroundColor: colors.sapphireFill, borderColor: colors.sapphire }]}><Icon name="gang" size={18} color={colors.sapphire} strokeWidth={1.6} /></View>
      <View style={styles.flex}>
        <T variant="eyebrow" tone="tertiary" numberOfLines={1}>Your rival</T>
        <T testID={`${testID}-name`} variant="label" numberOfLines={1}>Practice rival</T>
        {note ? <T testID={`${testID}-note`} variant="caption" tone="secondary" numberOfLines={2}>{note}</T> : null}
      </View>
      <T testID={`${testID}-score`} variant="label" style={{ color: colors.sapphire }} numberOfLines={1}>You {me} · Rival {rival}</T>
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", gap: 10, paddingVertical: 10, paddingHorizontal: 12 },
  avatar: { width: 36, height: 36, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  flex: { flex: 1, minWidth: 0 },
});
