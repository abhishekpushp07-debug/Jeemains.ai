// The Trophy Cabinet card (REQ-403; the old app's CupShowcase.tsx): crown, KNOCKOUT CUPS stats, latest titles and the
// Cheer Squad level, and the crown share card (Phase 21). It sits in Trophy Room → Rewards.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, View } from "react-native";

import { Cabinet } from "@/src/cup/api";
import { CrownShare } from "@/src/cup/CrownShare";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function TrophyCabinet() {
  const router = useRouter();
  const { colors } = useTheme();
  const who = useWho();
  const [c, setC] = useState<Cabinet | null>(null);
  const [share, setShare] = useState(false);
  useFocusEffect(useCallback(() => { if (who.token || who.guestId) void rf<Cabinet>("/cups/cabinet", who).then(setC).catch(() => {}); }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  if (!c) return <Skeleton rows={1} height={220} testID="cabinet-loading" />;
  const gold = !!c.crown && c.crown.real > 0;
  const tone = gold ? colors.gold : colors.silver;
  return (
    <GlassCard testID="trophy-cabinet" style={[styles.card, { borderColor: c.cups_won ? tone : colors.hairline }]}>
      <View style={styles.row}>
        <View style={[styles.halo, { borderColor: c.cups_won ? tone : colors.hairline }]}><Icon name="crown" size={30} color={c.cups_won ? tone : colors.textTertiary} strokeWidth={1.3} filled={!!c.cups_won} /></View>
        <View style={styles.flex}>
          <T variant="eyebrow" style={{ color: colors.gold }}>KNOCKOUT CUPS</T>
          <T testID="cabinet-title" variant="headline">Trophy Cabinet</T>
          {c.cups_won ? <T variant="caption" tone="secondary">{c.cups_real ? `${c.cups_real} won against real players` : "Won against practice rivals so far"}</T> : null}
        </View>
      </View>
      {!c.cups_won ? (
        <View testID="cabinet-empty" style={styles.empty}>
          <T variant="headline">No crown yet</T>
          <T variant="callout" tone="secondary">Win a Knockout Cup and the crown sits next to your name everywhere.</T>
        </View>
      ) : null}
      <View style={styles.grid}>
        {[["CUPS WON", c.cups_won], ["VS REAL PLAYERS", c.cups_real], ["CUPS PLAYED", c.cups_played], ["WIN %", `${c.win_rate}%`]].map(([k, v]) => (
          <View key={k} testID={`cabinet-stat-${String(k).toLowerCase().replace(/[^a-z]+/g, "-")}`} style={[styles.stat, { borderColor: colors.hairline }]}>
            <T variant="title">{String(v)}</T>
            <T variant="eyebrow" tone="tertiary" numberOfLines={2}>{k}</T>
          </View>
        ))}
      </View>
      {c.titles.length ? (
        <View style={styles.titles}>
          <T variant="eyebrow" tone="tertiary">LATEST TITLES</T>
          {c.titles.map((t) => (
            <View key={t.id} testID={`cabinet-title-${t.id}`} style={styles.row}>
              <Icon name="crown" size={14} color={t.real_players > 1 ? colors.gold : colors.silver} filled />
              <T variant="caption" numberOfLines={1} style={styles.flex}>{`${t.night ? "Cup Night" : `${t.size}-Player Cup`} · ${t.label}`}</T>
              <T variant="caption" tone="tertiary">{t.real_players > 1 ? `BEAT ${t.real_players - 1} REAL` : "PRACTICE"}</T>
            </View>
          ))}
        </View>
      ) : null}
      <PressScale testID="cabinet-squad" accessibilityRole="button" onPress={() => router.push("/rapid/squads")} style={[styles.squad, { borderColor: colors.hairline }]}>
        <Icon name="sparkle" size={18} color={colors.gold} />
        <View style={styles.flex}>
          <T testID="cabinet-squad-level" variant="label">{`CHEER SQUAD · LEVEL ${c.squad.level}`}</T>
          <T variant="caption" tone="tertiary" numberOfLines={2}>{c.cups_won ? `${c.squad.title} · Watch them dance for your crown` : "Win your first cup and they dance for you."}</T>
        </View>
        <Icon name="chevronRight" size={16} color={colors.textSecondary} />
      </PressScale>
      {c.cups_won && c.titles[0] ? (
        <PressScale testID="cabinet-share" accessibilityRole="button" onPress={() => setShare(true)} style={[styles.share, { borderColor: colors.emerald }]}>
          <Icon name="share" size={16} color={colors.emerald} /><T variant="label" style={{ color: colors.emerald }}>Share on WhatsApp</T>
        </PressScale>
      ) : null}
      <CrownShare open={share} onClose={() => setShare(false)}
        s={c.titles[0] ? { first: c.cups_won === 1, no: c.cups_won, crown: c.crown, night: c.titles[0].night, size: c.titles[0].size, label: c.titles[0].label, cabinet: true } : null} />
      <GlossyCTA testID="cabinet-play" label={c.cups_won ? "DEFEND YOUR CROWN" : "PLAY A KNOCKOUT CUP"} icon="trophy" onPress={() => router.push("/rapid/cup")} />
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 12, borderWidth: 1, alignSelf: "stretch" },
  row: { flexDirection: "row", alignItems: "center", gap: 10 },
  flex: { flex: 1, minWidth: 0 },
  halo: { width: 56, height: 56, borderRadius: 28, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  empty: { gap: 4 },
  share: { minHeight: 44, flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", borderWidth: 1, borderRadius: 999 },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  stat: { flexBasis: "47%", flexGrow: 1, borderWidth: 1, borderRadius: 16, paddingVertical: 10, paddingHorizontal: 12, gap: 2 },
  titles: { gap: 6 },
  squad: { flexDirection: "row", alignItems: "center", gap: 10, borderWidth: 1, borderRadius: 16, padding: 12, minHeight: 56 },
});
