// The Trophy Room (REQ-480–481): the arena's Trophy tab with Ranks / Rewards / My matches. The segment row stays above the
// scroll as part of the sticky header.
import { useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useWho } from "@/src/duel/api";
import { PressScale } from "@/src/glass/Glass";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useTheme } from "@/src/theme";
import { RanksSection } from "@/src/trophy/Boards";
import { MyMatches } from "@/src/trophy/MyMatches";
import { RewardsSection } from "@/src/trophy/Rewards";
import { takeArenaPart } from "@/src/jl/rapid/social";
import { T } from "@/src/type/Text";

const SEGS = [["ranks", "Ranks"], ["rewards", "Rewards"], ["matches", "My matches"]] as const;

export function TrophyRoom() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const who = useWho();
  // The arena's "Quests" sticker opens Trophy on Rewards (daily quests and Diamond Rush), as the old app did.
  const [seg, setSeg] = useState<(typeof SEGS)[number][0]>(() => (takeArenaPart() === "rewards" ? "rewards" : "ranks"));
  return (
    <View testID="trophy-room" style={styles.flex}>
      <View style={[styles.head, { paddingTop: insets.top + 12 }]}>
        <T testID="trophy-room-title" variant="display">Trophy Room</T>
        <View style={[styles.seg, { borderColor: colors.hairline }]}>
          {SEGS.map(([k, t]) => (
            <View key={k} style={styles.flex}><PressScale testID={`trophy-seg-${k}`} accessibilityRole="button" accessibilityState={{ selected: seg === k }} onPress={() => setSeg(k)}
              style={[styles.segBtn, seg === k ? { backgroundColor: colors.goldFill, borderColor: colors.gold } : { borderColor: "transparent" }]}>
              <T variant="label" numberOfLines={1} style={{ color: seg === k ? colors.text : colors.textSecondary }}>{t}</T>
            </PressScale></View>
          ))}
        </View>
      </View>
      <ScrollView contentContainerStyle={[styles.body, { paddingBottom: pad }]} showsVerticalScrollIndicator={false}>
        {seg === "ranks" ? <RanksSection guest={!who.token} /> : seg === "rewards" ? <RewardsSection /> : <MyMatches />}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1, minWidth: 0 },
  head: { paddingHorizontal: 16, gap: 10, paddingBottom: 8, maxWidth: 640, width: "100%", alignSelf: "center" },
  seg: { flexDirection: "row", borderWidth: 1, borderRadius: 999, padding: 3, gap: 3 },
  segBtn: { width: "100%", height: 38, borderRadius: 999, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 6 },
  body: { paddingHorizontal: 16, paddingTop: 4, gap: 10, maxWidth: 640, width: "100%", alignSelf: "center" },
});
