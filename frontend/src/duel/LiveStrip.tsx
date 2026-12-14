// "Live now (N)" (REQ-340/341, the old app's LiveStrip): your friends' and gang mates' live matches, asked every 8 s
// while the arena is open; hidden when nobody in your circle plays.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";

import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Live = { id: string; label: string; started: boolean; total: number; players_n: number; teams: string[] | null; team_scores: number[] | null;
  players: { name: string; score: number; answered: number }[] };

export function LiveStrip() {
  const who = useWho();
  const router = useRouter();
  const { colors } = useTheme();
  const [items, setItems] = useState<Live[]>([]);
  useFocusEffect(useCallback(() => {
    if (!who.token && !who.guestId) return;
    let stop = false;
    const look = () => void rf<{ items: Live[] }>("/duels/live", who).then((r) => !stop && setItems(r.items)).catch(() => {});
    look();
    const t = setInterval(look, 8000);
    return () => { stop = true; clearInterval(t); };
  }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  if (!items.length) return null;
  return (
    <View testID="live-strip" style={styles.wrap}>
      <View style={styles.head}>
        <View style={[styles.dot, { backgroundColor: colors.ruby }]} />
        <T testID="live-strip-title" variant="label">Live now ({items.length})</T>
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
        {items.map((m, k) => {
          const score = m.team_scores ? `${m.team_scores[0]}–${m.team_scores[1]}` : m.players_n > 2 ? `${m.players_n}P` : `${m.players[0]?.score ?? 0}–${m.players[1]?.score ?? 0}`;
          const vs = m.teams ? `${m.teams[0]} vs ${m.teams[1]}` : m.players_n > 2 ? m.players.map((p) => p.name.split(" ")[0]).join(", ") : `${m.players[0]?.name} vs ${m.players[1]?.name}`;
          return (
            <PressScale key={m.id} testID={`live-card-${k}`} accessibilityRole="button" accessibilityLabel={`Watch ${vs}`} onPress={() => router.push({ pathname: "/rapid/watch", params: { id: m.id } })}>
              <GlassCard style={styles.card}>
                <View style={styles.between}>
                  <T variant="eyebrow" style={{ color: m.started ? colors.ruby : colors.gold }}>{m.started ? "LIVE" : "STARTING"}</T>
                  <T testID={`live-card-${k}-score`} variant="label" style={{ color: colors.sapphire }}>{score}</T>
                </View>
                <T variant="label" numberOfLines={1}>{vs}</T>
                <T variant="caption" tone="tertiary" numberOfLines={1}>{m.label} · Watch</T>
              </GlassCard>
            </PressScale>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: 8 },
  head: { flexDirection: "row", alignItems: "center", gap: 8 },
  dot: { width: 8, height: 8, borderRadius: 4 },
  row: { gap: 10, paddingRight: 16 },
  card: { width: 220, padding: 12, gap: 4 },
  between: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: 8 },
});
