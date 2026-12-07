import React, { memo } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { Icon, Press, T } from "@/src/components/ui";
import { JEWELS } from "@/src/rank/JewelFace";
import { colors, radius, space } from "@/src/theme";
import { LOOK, useStories, type Story } from "./config";
import { useEdition } from "./edition";
import { isSeen, useSeen } from "./seen";
import { MovingRing, useRingClock, type RingClock } from "./Ring";

const RING = 64, ITEM = 78;

// Home's Stories row (plan/plan_contacts_stories.md, B1; Stories 2.0 plan/plan.md §1): the nine stories in the owner's
// order, each a round ring that opens its story full screen. Moving 5-colour ring = not opened in this 12-hour edition
// (all nine, "Jaldi aa raha" ones too, with their badge), grey = opened. At 12 o'clock the rings light up again in
// place. Its height never changes, so Home never jumps; the built-in row is drawn until our server's order arrives.
export function StoriesRail() {
  const stories = useStories();
  const marks = useSeen();
  const edition = useEdition();
  const router = useRouter();
  const clock = useRingClock();
  return (
    <ScrollView testID="home-stories" horizontal showsHorizontalScrollIndicator={false} style={styles.rail} contentContainerStyle={styles.row}>
      {stories.map((s, i) => <Ring key={s.id} story={s} index={i} clock={clock} seen={isSeen(marks, s, edition)} onPress={() => router.push(`/stories/${s.id}` as any)} />)}
    </ScrollView>
  );
}

const Ring = memo(function Ring({ story, index, clock, seen, onPress }: { story: Story; index: number; clock: RingClock; seen: boolean; onPress: () => void }) {
  const look = LOOK[story.id], soon = story.state === "soon";
  const face = (
    <LinearGradient colors={look.world} style={styles.face} start={{ x: 0.2, y: 0 }} end={{ x: 0.8, y: 1 }}>
      <Icon name={look.icon} size={26} color={look.accent} />
    </LinearGradient>
  );
  return (
    <Press testID={`story-ring-${story.id}`} onPress={onPress} scaleTo={0.95} style={styles.item}
      accessibilityLabel={`${story.name} story${soon ? ", jaldi aa raha" : ""}${seen ? "" : ", nayi"}`}>
      <View style={styles.ringBox}>
        {seen ? <View style={[styles.ring, styles.seen]}>{face}</View>
          : <MovingRing testID={`story-ring-${story.id}-new`} clock={clock} index={index} size={RING + 4}>{face}</MovingRing>}
        {soon ? <View style={styles.badge}><T w="heavy" size={9} color={JEWELS.champ.ink} numberOfLines={1}>JALDI</T></View> : null}
      </View>
      <T size={11.5} w={seen ? "regular" : "semibold"} color={seen ? colors.muted : colors.onSurface} numberOfLines={2} style={styles.label}>{story.name}</T>
    </Press>
  );
});

const styles = StyleSheet.create({
  rail: { marginHorizontal: -space.lg, flexGrow: 0 },
  row: { paddingHorizontal: space.lg, gap: space.md, paddingVertical: space.xs },
  item: { width: ITEM, alignItems: "center", gap: space.sm },
  ringBox: { width: RING + 4, height: RING + 4, alignItems: "center", justifyContent: "center" },
  ring: { width: RING + 4, height: RING + 4, borderRadius: (RING + 4) / 2, padding: 3, alignItems: "center", justifyContent: "center" },
  seen: { borderWidth: 2, borderColor: colors.borderStrong, padding: 1 },
  face: { width: RING - 2, height: RING - 2, borderRadius: (RING - 2) / 2, alignItems: "center", justifyContent: "center", borderWidth: 2, borderColor: colors.surface },
  badge: { position: "absolute", bottom: -2, paddingHorizontal: space.sm, paddingVertical: 1, borderRadius: radius.pill, backgroundColor: JEWELS.champ.from, borderWidth: 1, borderColor: colors.surface },
  // Names up to two lines ("JEE Advanced Mock", the owner's own names): the label box is always two lines tall,
  // so the row's height never changes with the names.
  label: { width: ITEM, height: 30, lineHeight: 15, textAlign: "center" },
});
