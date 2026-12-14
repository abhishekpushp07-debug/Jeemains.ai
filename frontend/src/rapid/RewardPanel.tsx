// The reward panel (REQ-251–256) in the space Phase 13 kept above the score: +XP, +coins, the streak, the level bar,
// diamonds won, new badges (a toast each), and the level-up modal (old level → new level).
import { useEffect, useRef } from "react";
import { Modal, Pressable, StyleSheet, View } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { GlassCard } from "@/src/glass/Glass";
import { BadgePop } from "@/src/kit/feedback";
import { useNote } from "@/src/note/Note";
import { GEMS, Reward } from "@/src/rapid/api";
import { useStill } from "@/src/rapid/Celebrate";
import { playSfx } from "@/src/rapid/sfx";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const NOT_CONFIRMED = "Rewards are not confirmed yet. Reopen this result to check.";
const LEVEL_UP_MS = 2600;

export function RewardPanel({ r, fresh }: { r: Reward; fresh?: boolean }) {
  const { colors } = useTheme();
  const note = useNote();
  const still = useStill();
  const span = Math.max(1, r.next_level_xp - r.level_floor);
  const fill = useSharedValue(still ? (r.xp_total - r.level_floor) / span : Math.max(0, (r.xp_total - r.xp - r.level_floor) / span));
  useEffect(() => { fill.value = still ? (r.xp_total - r.level_floor) / span : withTiming(Math.min(1, (r.xp_total - r.level_floor) / span), { duration: 900 }); }, [r, still, span, fill]);
  useEffect(() => { if (fresh) r.new_badges.forEach((b, i) => setTimeout(() => note(`New badge · ${b.title}`), 600 + i * 1400)); }, []); // eslint-disable-line react-hooks/exhaustive-deps -- once, when first earned (not on a reopened result)
  const bar = useAnimatedStyle(() => ({ width: `${Math.max(0, Math.min(1, fill.value)) * 100}%` }));
  if (!r.played) return <T testID="reward-none" variant="callout" tone="secondary">{r.note}</T>;
  const gems = GEMS.filter(([, c]) => (r.diamonds || {})[c]);
  const gemColor: Record<string, string> = { red: colors.ruby, blue: colors.sapphire, emerald: colors.emerald, gold: colors.gold, kohinoor: colors.textLarge };
  return (
    <GlassCard testID="reward-panel" style={styles.panel}>
      <View style={styles.tiles}>
        <Tile testID="reward-xp" value={`+${r.xp}`} label="XP" color={colors.sapphire} />
        <Tile testID="reward-coins" value={`+${r.coins}`} label="COINS CREDITED" color={colors.gold} />
        <Tile testID="reward-streak" value={`${r.streak}`} label="DAY STREAK" color={colors.emerald} sub={r.freeze_used ? "freeze used" : undefined} />
      </View>
      <View style={styles.gap4}>
        <View style={styles.between}>
          <T testID="reward-level" variant="label">Level {r.level_after}</T>
          <T testID="reward-xp-to-next" variant="caption" tone="secondary">{Math.max(0, r.next_level_xp - r.xp_total)} XP to Level {r.level_after + 1}</T>
        </View>
        <View style={[styles.track, { backgroundColor: colors.track }]}><Animated.View style={[styles.fill, { backgroundColor: colors.sapphire }, bar]} /></View>
        <T testID="reward-balance" variant="caption" tone="secondary">Current balance {r.coins_total} Coins</T>
      </View>
      <View testID="reward-diamonds" style={[styles.gems, { borderColor: colors.hairline }]}>
        <View style={styles.between}>
          <T variant="eyebrow" style={{ color: colors.gold }}>DIAMONDS WON</T>
          {gems.length ? <BadgePop count={gems.reduce((a, [, c]) => a + (r.diamonds[c] || 0), 0)} testID="reward-diamond-badge" /> : null}
        </View>
        {gems.length ? (
          <View style={styles.row}>
            {gems.map(([, c]) => (
              <View key={c} testID={`reward-gem-${c}`} style={styles.gem}>
                <View style={[styles.gemDot, { backgroundColor: gemColor[c] }]} />
                <T variant="label" style={{ color: gemColor[c] }}>{c[0].toUpperCase() + c.slice(1)} ×{r.diamonds[c]}</T>
              </View>
            ))}
          </View>
        ) : <T testID="reward-no-diamonds" variant="caption" tone="secondary">No diamonds this time. 3 correct in a row lights the Red diamond.</T>}
        <T testID="reward-phoenix-streak" variant="caption" tone="tertiary">Longest Phoenix streak: {r.phoenix_streak}</T>
      </View>
      {r.new_badges.length ? <T testID="reward-badges" variant="caption" style={{ color: colors.gold }}>New badge · {r.new_badges.map((b) => b.title).join(" · ")}</T> : null}
    </GlassCard>
  );
}

/** REQ-253: "LEVEL UP!" / "You reached Level N" / "Tap to continue"; closes by itself after 2.6 s. */
export function LevelUpModal({ open, level, onClose }: { open: boolean; level: number; onClose: () => void }) {
  const { colors, scheme } = useTheme();
  // Dark theme: jewel gold (≈11:1 on the surface) instead of royal red, which reads like an error here.
  const lineColor = scheme === "dark" ? { color: colors.gold, textShadowColor: colors.gold, textShadowRadius: 8 } : null;
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => {
    if (!open) return;
    playSfx("levelup");
    const t = setTimeout(() => close.current(), LEVEL_UP_MS);
    return () => clearTimeout(t);
  }, [open]);
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <Pressable testID="level-up-modal" accessibilityRole="button" accessibilityLabel="Tap to continue" style={[styles.scrim, { backgroundColor: colors.dropShadow }]} onPress={onClose}>
        <GlassCard style={[styles.modal, { backgroundColor: colors.surface, borderColor: colors.gold }]}>
          <T testID="level-up-title" variant="eyebrow" style={{ color: colors.gold }}>LEVEL UP!</T>
          <T testID="level-up-text" variant="display" style={[styles.centerText, lineColor]}>You reached Level {level}</T>
          <T testID="level-up-tap" variant="caption" tone="tertiary">Tap to continue</T>
        </GlassCard>
      </Pressable>
    </Modal>
  );
}

function Tile({ testID, value, label, color, sub }: { testID: string; value: string; label: string; color: string; sub?: string }) {
  const { colors } = useTheme();
  return (
    <View testID={testID} style={[styles.tile, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
      <T variant="title" style={{ color }}>{value}</T>
      <T variant="caption" tone="secondary" numberOfLines={2} style={styles.center}>{label}</T>
      {sub ? <T variant="caption" tone="tertiary" numberOfLines={1}>{sub}</T> : null}
    </View>
  );
}

const styles = StyleSheet.create({
  panel: { padding: 14, gap: 12 },
  tiles: { flexDirection: "row", gap: 8 },
  tile: { flex: 1, minWidth: 0, alignItems: "center", gap: 2, paddingVertical: 10, paddingHorizontal: 6, borderRadius: 16, borderWidth: 1 },
  center: { textAlign: "center", letterSpacing: 0.4 },
  centerText: { textAlign: "center" },
  gap4: { gap: 6 },
  between: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" },
  row: { flexDirection: "row", flexWrap: "wrap", alignItems: "center", gap: 12 },
  track: { height: 6, borderRadius: 3, overflow: "hidden" },
  fill: { height: "100%", borderRadius: 3 },
  gems: { gap: 6, borderTopWidth: 1, paddingTop: 10 },
  gem: { flexDirection: "row", alignItems: "center", gap: 6 },
  gemDot: { width: 9, height: 9, borderRadius: 1.5, transform: [{ rotate: "45deg" }] },
  scrim: { flex: 1, alignItems: "center", justifyContent: "center", padding: 24 },
  modal: { padding: 24, gap: 10, alignItems: "center", width: "100%", maxWidth: 380, borderWidth: 1 },
});
