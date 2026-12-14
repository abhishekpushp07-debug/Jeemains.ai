// The champion's crown (REQ-400–402): a small gold crown (any cup won against real players) or silver crown next to a
// name, and the crown celebration "FIRST CROWN" / "CROWN #n", shown once per cup, then the cheer squad.
import { Modal, Pressable, StyleSheet, View } from "react-native";
import Animated, { FadeIn, ZoomIn } from "react-native-reanimated";

import { useState } from "react";

import { Crown } from "@/src/cup/api";
import { CrownShare } from "@/src/cup/CrownShare";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA } from "@/src/kit/feedback";
import { useStill } from "@/src/rapid/Celebrate";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function CrownMark({ crown, size = 14, testID }: { crown?: Crown; size?: number; testID?: string }) {
  const { colors } = useTheme();
  if (!crown || !crown.won) return null;
  const c = crown.real > 0 ? colors.gold : colors.silver;
  return (
    <View testID={testID} accessibilityLabel={`${crown.real > 0 ? "Gold" : "Silver"} crown, ${crown.won} cup${crown.won === 1 ? "" : "s"} won`} style={styles.mark}>
      <Icon name="crown" size={size} color={c} strokeWidth={1.6} filled />
    </View>
  );
}

/** "Name 👑" in one line: the crown sits right after the name and never pushes it out of its row. */
export function NameWithCrown({ name, crown, variant = "label", testID }: { name: string; crown?: Crown; variant?: "label" | "caption" | "headline"; testID?: string }) {
  return (
    <View style={styles.nameRow}>
      <T testID={testID} variant={variant} numberOfLines={1} style={styles.shrink}>{name}</T>
      <CrownMark crown={crown} size={variant === "headline" ? 16 : 13} />
    </View>
  );
}

export function crownLine(first: boolean, no: number, realCup: boolean, crown: Crown): string {
  if (first) return realCup ? "You beat real players. Your gold crown now shines next to your name everywhere."
    : "Your silver crown now sits next to your name. Win a cup against real players to turn it gold.";
  if (realCup) return `Cup number ${no} is yours, won against real players. Your crown count just went up.`;
  return crown && crown.real > 0 ? `Cup number ${no} is yours. Your gold crown shows every title you win.` : `Cup number ${no} is yours. Win one against real players to turn your crown gold.`;
}

export function CrownCelebration({ open, first, no, realCup, crown, onClose, cup }: { open: boolean; first: boolean; no: number; realCup: boolean; crown: Crown; onClose: () => void;
  cup?: { night: boolean; size: number; label: string } }) {
  const { colors } = useTheme();
  const [share, setShare] = useState(false);
  const still = useStill();
  const gold = realCup || (!!crown && crown.real > 0);
  const tone = gold ? colors.gold : colors.silver;
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <View testID="crown-celebration" style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <Pressable testID="crown-backdrop" accessibilityRole="button" accessibilityLabel="Close crown" onPress={onClose} style={StyleSheet.absoluteFill} />
        <Animated.View entering={still ? undefined : FadeIn.duration(240)} style={[styles.card, { backgroundColor: colors.surface, borderColor: tone }]}>
          <Animated.View entering={still ? undefined : ZoomIn.springify().damping(12)} style={[styles.halo, { borderColor: tone, boxShadow: `0 0 36px ${gold ? colors.goldFill : colors.hairline}` }]}>
            <Icon name="crown" size={78} color={tone} strokeWidth={1.2} filled />
          </Animated.View>
          <T testID="crown-kicker" variant="eyebrow" style={{ color: tone }}>{first ? "FIRST CROWN" : `CROWN #${no}`}</T>
          <T testID="crown-title" variant="title" style={styles.center}>{first ? "You are a Cup Champion!" : "Champion again!"}</T>
          <T testID="crown-line" variant="callout" tone="secondary" style={styles.center}>{crownLine(first, no, realCup, crown)}</T>
          <View style={[styles.pill, { borderColor: tone }]}><T testID="crown-pill" variant="caption" style={{ color: tone }}>{gold ? "GOLD CROWN" : "SILVER CROWN"}</T></View>
          <GlossyCTA testID="crown-continue" label="SEE MY CROWN" icon="crown" onPress={onClose} style={{ alignSelf: "stretch" }} />
          {cup ? (
            <Pressable testID="crown-share-open" accessibilityRole="button" onPress={() => setShare(true)} style={styles.share}>
              <Icon name="share" size={16} color={colors.emerald} /><T variant="label" style={{ color: colors.emerald }}>Share on WhatsApp</T>
            </Pressable>
          ) : null}
        </Animated.View>
      </View>
      <CrownShare open={share} onClose={() => setShare(false)} s={cup ? { first, no, crown: crown ?? { won: no, real: realCup ? 1 : 0 }, night: cup.night, size: cup.size, label: cup.label } : null} />
    </Modal>
  );
}

const styles = StyleSheet.create({
  mark: { marginLeft: 4, flexShrink: 0 },
  nameRow: { flexDirection: "row", alignItems: "center", minWidth: 0, flexShrink: 1 },
  shrink: { flexShrink: 1 },
  scrim: { flex: 1, alignItems: "center", justifyContent: "center", padding: 20 },
  card: { width: "100%", maxWidth: 420, borderRadius: 28, borderWidth: 1, alignItems: "center", gap: 10, padding: 22 },
  halo: { width: 128, height: 128, borderRadius: 64, borderWidth: 1, alignItems: "center", justifyContent: "center", marginBottom: 4 },
  center: { textAlign: "center" },
  share: { minHeight: 44, flexDirection: "row", gap: 8, alignItems: "center", justifyContent: "center", alignSelf: "stretch" },
  pill: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 4, marginBottom: 6 },
});
