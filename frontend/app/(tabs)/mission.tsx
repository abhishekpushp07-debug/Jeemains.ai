// Our Mission: watch-only. The maker's share card on top with a red "Please share karo" WhatsApp button above and
// below it, then the full story in segments, then the fine print.
import React, { useRef } from "react";
import { RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Animated, { FadeInDown, useReducedMotion } from "react-native-reanimated";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { DCard, IconCircle, SectionLabel } from "@/src/components/design";
import { colors, space } from "@/src/theme";
import { MAKERS } from "@/src/witcircle/shown";
import { usesNativeTabs } from "@/src/navigation";
import { useCardWidth } from "@/src/mission/parts";
import { MissionCard } from "@/src/mission/MissionCard";
import { POINTS } from "@/src/mission/copy";
import { ShareButton, useMissionShare } from "@/src/mission/ShareButton";
import { ImpactPanel } from "@/src/mission/ImpactPanel";
import { useMissionStats } from "@/src/mission/stats";
import { FindFriendsCard } from "@/src/contacts/FindFriendsCard";

export default function Mission() {
  const insets = useSafeAreaInsets();
  const w = useCardWidth();
  const reduced = useReducedMotion();
  const enter = (i: number) => reduced ? undefined : FadeInDown.delay(60 * i).duration(320);
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const mission = useMissionStats();
  const { busy, note, share } = useMissionShare(card, mission.caption);
  const button = (where: string) => <ShareButton testID={`mission-share-${where}`} title="Please share karo" busy={busy} onPress={() => share(true)} />;

  return <ScrollView testID="mission-screen" style={{ flex: 1, backgroundColor: colors.surface }}
    refreshControl={<RefreshControl refreshing={mission.refreshing} onRefresh={mission.reload} tintColor={colors.custom_mBlueMid} />}
    contentContainerStyle={{ paddingTop: insets.top + space.lg, paddingBottom: (usesNativeTabs ? insets.bottom : 0) + space.xxl, paddingHorizontal: space.lg, gap: space.lg }}>
    <View style={{ gap: 4 }}>
      <T w="heavy" size={10} color={colors.brandText} style={{ letterSpacing: 2.4 }}>JEELIVE.AI · OUR MISSION</T>
      <T w="heavy" size={22}>Ek share, kisi ki free taiyari</T>
    </View>
    <ImpactPanel stats={mission.stats} loading={mission.loading} />
    {button("top")}
    <View style={styles.cardWrap}><View ref={card} collapsable={false}><MissionCard width={w} helped={mission.stats?.helped} name={mission.name} /></View></View>
    <View style={{ gap: space.sm }}>
      {button("bottom")}
      <Press testID="mission-share-more" onPress={() => share(false)} accessibilityLabel="Doosre app mein share karo" style={styles.more}>
        <Glyph name="share-variant" size={16} color={colors.muted} />
        <T w="semibold" size={13} color={colors.muted}>Doosre app mein share karo</T>
      </Press>
      {note ? <T testID="mission-share-note" w="semibold" size={12.5} color={colors.custom_softText} style={{ textAlign: "center" }}>{note}</T> : null}
    </View>

    {/* Friends already on JEELIVE from the phone's contacts (Android and iPhone; hidden for guests, on the web and when the owner's switch is off). */}
    <FindFriendsCard />

    <View style={{ gap: space.sm, marginTop: space.sm }}>
      <SectionLabel title="Poori baat" />
      <DCard testID="mission-points" style={{ padding: 0 }}>
        {POINTS.map((p, i) => <Animated.View key={p.title} entering={enter(i)} style={[styles.point, i > 0 && styles.pointLine]}>
          <IconCircle icon={p.icon} color={colors.custom_mBlueMid} bg={colors.custom_royalTint} line={colors.custom_royalTintLine} size={40} />
          <View style={{ flex: 1, gap: 3 }}>
            <T w="heavy" size={15}>{p.title}</T>
            <T size={13} color={colors.muted} style={{ lineHeight: 19 }}>{p.body}</T>
          </View>
        </Animated.View>)}
      </DCard>
    </View>

    <T size={11} color={colors.custom_eyebrow} testID="mission-disclaimer">
      200+ marks ek practice target hai, guarantee nahi. “PYQ DNA”, “institute se better” aur “100% made by {MAKERS}” creator ka design approach aur daava hai, koi independent audit nahi. Supplied solutions hi original source hain. NTA se affiliated nahi.
    </T>
  </ScrollView>;
}

const styles = StyleSheet.create({
  cardWrap: { alignSelf: "center", borderRadius: 22, shadowColor: colors.custom_mNavy, shadowOpacity: 0.3, shadowRadius: 18, shadowOffset: { width: 0, height: 10 }, elevation: 8 },
  more: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, minHeight: 44 },
  point: { flexDirection: "row", gap: space.md, padding: space.lg, alignItems: "flex-start" },
  pointLine: { borderTopWidth: 1, borderTopColor: colors.custom_barLine },
});
