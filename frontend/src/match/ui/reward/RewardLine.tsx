// Phase 97 (REQ-9709): what the server paid for this game, on every result screen: "+200 XP · +10 coins", a diamond chip
// when one is paid and a "Level up!" pop when level_up is set. Nothing paid: the server's zero reason in plain words.
// Never computes a reward: it only reads the server's `reward` object.
import { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { useAnimatedStyle, useSharedValue, withDelay, withSequence, withSpring, withTiming } from "react-native-reanimated";

import type { Diamond, Reward, ZeroReason } from "@/src/match/api/group";
import { useWorld } from "@/src/match/ui/World";
import { useMotion } from "@/src/motion/MotionProvider";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export const DAILY_CAP = "Daily Match limit reached — come back tomorrow";
const ZERO: Record<ZeroReason, string> = {
  "too short": "Too short: play at least 20 s and make 6 moves to earn",
  "not verified": "Not verified by the server, so nothing was paid",
  "daily cap": DAILY_CAP,
  "same rival limit": "Same rival limit: 5 paid duels a day with one player",
  "practice limit": "Practice limit: 10 paid practice-rival duels a day",
  "repeat clear limit": "Repeat clear limit: this level pays twice a day",
  "reward hold": "Rewards are paused for 24 h after a PIN reset",
  forfeit: "Forfeit: nothing is paid",
  "too few players": "Too few players: 2 people must play to the end",
  "rewards off": "Match rewards aren't on yet",
};
const GEM: Record<Diamond, { name: string; c: string }> = {
  red: { name: "red", c: "#E0445A" }, blue: { name: "blue", c: "#3D7BE0" }, emerald: { name: "emerald", c: "#1FA77A" }, gold: { name: "gold", c: "#D9A21B" }, kohinoor: { name: "Kohinoor", c: "#8A7BD8" },
};

export const rewardText = (r: Reward) => [r.xp > 0 || !r.coins ? `+${r.xp.toLocaleString("en-US")} XP` : null, r.coins > 0 ? `+${r.coins.toLocaleString("en-US")} coins` : null].filter(Boolean).join(" · ");

export function RewardLine({ reward, testID = "match-reward" }: { reward: Reward | null | undefined; testID?: string }) {
  const w = useWorld(), { colors } = useTheme();
  if (!reward) return null;
  const gems = Object.entries(reward.diamonds ?? {}).filter(([, n]) => (n ?? 0) > 0) as [Diamond, number][];
  const paid = reward.xp > 0 || reward.coins > 0 || gems.length > 0;
  const why = reward.zero_reason ? ZERO[reward.zero_reason] ?? reward.zero_reason : null;
  return (
    <View testID={testID} accessible accessibilityLabel={paid ? `Paid ${rewardText(reward)}` : `Nothing paid. ${why ?? ""}`} style={[styles.box, { borderColor: colors.hairline }]}>
      <T testID={`${testID}-amount`} variant="headline" style={{ color: w.deep, fontFamily: fonts.bold }}>{paid ? rewardText(reward) : "+0 XP"}</T>
      {gems.length ? <View style={styles.gems}>{gems.map(([g, n]) => (
        <View key={g} testID={`${testID}-diamond-${g}`} style={[styles.chip, { backgroundColor: `${GEM[g].c}22`, borderColor: GEM[g].c }]}>
          <View style={[styles.gem, { backgroundColor: GEM[g].c }]} /><T variant="caption" style={{ color: GEM[g].c, fontFamily: fonts.bold }}>{`${n > 1 ? `${n} × ` : ""}${GEM[g].name} diamond`}</T>
        </View>))}</View> : null}
      {why && (!paid || reward.capped) ? <T testID={`${testID}-zero`} variant="caption" tone="secondary">{reward.capped && paid ? `${DAILY_CAP} (paid up to the limit)` : why}</T> : null}
      {reward.level_up ? <LevelUp level={reward.level_after} testID={`${testID}-level-up`} /> : null}
    </View>
  );
}

function LevelUp({ level, testID }: { level?: number; testID: string }) {
  const w = useWorld(), { reduceMotion } = useMotion();
  const t = useSharedValue(reduceMotion ? 1 : 0);
  useEffect(() => { if (!reduceMotion) t.set(withDelay(250, withSequence(withSpring(1.12, { dampingRatio: 0.5, duration: 380 }), withTiming(1, { duration: 180 })))); }, [reduceMotion, t]);
  const st = useAnimatedStyle(() => ({ opacity: Math.min(1, t.get() * 1.4), transform: [{ scale: 0.6 + 0.4 * t.get() }] }));
  return <Animated.View testID={testID} style={[styles.up, { backgroundColor: w.deep }, st]}><T variant="label" style={styles.upT}>{`Level up!${level ? ` Level ${level}` : ""}`}</T></Animated.View>;
}

const styles = StyleSheet.create({
  box: { alignSelf: "stretch", borderTopWidth: StyleSheet.hairlineWidth, paddingTop: 10, gap: 6, alignItems: "center" },
  gems: { flexDirection: "row", flexWrap: "wrap", gap: 6, justifyContent: "center" },
  chip: { flexDirection: "row", alignItems: "center", gap: 6, borderWidth: 1, borderRadius: 999, paddingHorizontal: 10, paddingVertical: 4 },
  gem: { width: 10, height: 10, borderRadius: 2, transform: [{ rotate: "45deg" }] },
  up: { borderRadius: 999, paddingHorizontal: 14, paddingVertical: 6 },
  upT: { color: "#FFFFFF", fontFamily: fonts.bold },
});
