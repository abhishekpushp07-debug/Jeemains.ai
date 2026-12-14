// The Champions Wall on the arena home (REQ-500–501; the old app's ChampionsWall.tsx): tonight's champions from the start of
// Cup Night, last night's until the next doors open, hidden while the doors are open. "Cheer" plays that champion's squad here.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";

import { NameWithCrown } from "@/src/cup/Crown";
import { Crown, SquadInfo } from "@/src/cup/api";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { CheerSquad } from "@/src/rapid/Celebrate";
import { rf } from "@/src/rapid/api";
import { Avatar } from "@/src/store/Look";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Champ = { cup_id: string; no: number | null; size: number; real_players: number; title_no: number; you: boolean; squad: SquadInfo; pid: string; name: string; avatar: string; frame: string | null; level: number; crown: Crown };
type Wall = { day: string | null; tonight: boolean; items: Champ[]; count: number; time_label: string; next_label: string };

export function ChampionsWall() {
  const { colors } = useTheme();
  const router = useRouter();
  const who = useWho();
  const [w, setW] = useState<Wall | null>(null);
  const [cheer, setCheer] = useState<Champ | null>(null);
  useFocusEffect(useCallback(() => { if (who.token || who.guestId) void rf<Wall>("/cups/champions", who).then(setW).catch(() => {}); }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  if (!w || !w.items.length) return null;
  const top = [...w.items].sort((a, b) => (b.crown?.won ?? 0) - (a.crown?.won ?? 0))[0];
  return (
    <GlassCard testID="champions-wall" style={[styles.card, { borderColor: colors.gold }]}>
      <T variant="eyebrow" style={{ color: colors.gold }}>CHAMPIONS WALL · CUP NIGHT</T>
      <View style={styles.row}>
        <T testID="champions-when" variant="headline" style={styles.flex}>{w.tonight ? "Tonight’s champions" : "Last night’s champions"}</T>
        <T testID="champions-count" variant="label" style={{ color: colors.gold }}>{String(w.count)}</T>
      </View>
      <View testID="champions-spotlight" style={[styles.spot, { borderColor: colors.gold, backgroundColor: colors.goldFill }]}>
        <T variant="caption" style={{ color: colors.gold, letterSpacing: 1.5 }}>★ TOP CHAMPION ★</T>
        <PressScale testID={`champ-${top.pid}`} accessibilityRole="button" onPress={() => router.push(`/rapid/player/${top.pid}`)} style={styles.center}>
          <Avatar avatar={top.avatar} frame={top.frame} size={64} />
        </PressScale>
        <NameWithCrown name={top.name} crown={top.crown} variant="headline" />
        <T variant="caption" tone="secondary">{`${top.size}-player cup · ${top.crown?.won ?? 1} crown${(top.crown?.won ?? 1) === 1 ? "" : "s"}`}</T>
        <PressScale testID="champions-cheer-top" accessibilityRole="button" onPress={() => setCheer(top)} style={[styles.cheer, { borderColor: colors.gold }]}>
          <Icon name="sparkle" size={14} color={colors.gold} /><T variant="label" style={{ color: colors.gold }}>CHEER THE TOP CHAMPION</T>
        </PressScale>
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.cards}>
        {w.items.filter((c) => c !== top).map((c) => (
          <View key={c.cup_id} testID={`champ-card-${c.pid}`} style={[styles.champ, { borderColor: colors.hairline }]}>
            <PressScale testID={`champ-${c.pid}`} accessibilityRole="button" onPress={() => router.push(`/rapid/player/${c.pid}`)}><Avatar avatar={c.avatar} frame={c.frame} size={44} /></PressScale>
            <NameWithCrown name={c.name} crown={c.crown} variant="caption" />
            <T variant="caption" tone="tertiary" numberOfLines={1}>{`${c.size} players`}</T>
            <PressScale testID={`champ-${c.pid}-cheer`} accessibilityRole="button" onPress={() => setCheer(c)} style={[styles.small, { borderColor: colors.gold }]}><T variant="caption" style={{ color: colors.gold }}>Cheer</T></PressScale>
          </View>
        ))}
      </ScrollView>
      <T testID="champions-next" variant="caption" tone="tertiary">{`Next Cup Night · ${w.next_label}`}</T>
      <CheerSquad open={!!cheer} title={cheer ? cheer.name : ""} squad={cheer?.squad} crowns={(cheer as any)?.crown?.won || 1} onClose={() => setCheer(null)} />
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 10, borderWidth: 1 },
  row: { flexDirection: "row", alignItems: "center", gap: 8 },
  flex: { flex: 1, minWidth: 0 },
  center: { alignItems: "center" },
  spot: { borderWidth: 1, borderRadius: 20, padding: 14, alignItems: "center", gap: 6 },
  cheer: { minHeight: 44, flexDirection: "row", gap: 6, alignItems: "center", borderWidth: 1, borderRadius: 999, paddingHorizontal: 14 },
  cards: { gap: 8 },
  champ: { width: 112, borderWidth: 1, borderRadius: 16, padding: 10, alignItems: "center", gap: 4 },
  small: { minHeight: 44, minWidth: 72, borderWidth: 1, borderRadius: 999, alignItems: "center", justifyContent: "center", marginTop: 2 },
});
