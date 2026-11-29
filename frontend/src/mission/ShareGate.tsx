// After a fresh test's marks (MarksFirst.tsx), on "View Analysis" or by itself a few seconds later: the Mission card as
// a pop-up from the bottom, on royal night blue, the marks dimmed behind it. A red "Share karke Analysis dekho" above
// and below the card, "Doosre app se share karo", and "Abhi nahi, Analysis dikhao". Whatever the student does (shares
// and comes back, closes the share sheet, says "Abhi nahi", presses back or taps outside), the Analysis opens; a phone
// cannot confirm the message was sent.
import React, { useEffect, useRef, useState } from "react";
import { Modal, Pressable, ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import { StatusBar } from "expo-status-bar";
import Animated, { FadeIn, FadeInDown, SlideInDown, ZoomIn, useReducedMotion } from "react-native-reanimated";
import { Press, T, buzz } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { useCardWidth } from "./parts";
import { MissionCard } from "./MissionCard";
import { ShareButton, useMissionShare } from "./ShareButton";
import { useMissionStats } from "./stats";

/** `onOpen` = the Analysis (it runs once, whatever the student did here). */
export function ShareGate({ title, onOpen }: { title?: string; onOpen: () => void }) {
  const insets = useSafeAreaInsets();
  const w = useCardWidth();
  const narrow = useWindowDimensions().width < 360;
  const reduced = useReducedMotion();
  const enter = (i: number) => reduced ? undefined : FadeInDown.delay(120 + 80 * i).duration(340);
  const card = useRef<React.ComponentRef<typeof View>>(null);
  const [thanks, setThanks] = useState(false);
  const [from, setFrom] = useState<"top" | "bottom">("top"); // the note shows under the button that was pressed
  const opening = useRef<ReturnType<typeof setTimeout> | null>(null);
  const shared = useRef(false), done = useRef(false);
  const open = useRef(onOpen);
  open.current = onOpen;
  const analysis = useRef(() => {
    if (done.current) return;
    done.current = true;
    if (opening.current) { clearTimeout(opening.current); opening.current = null; }
    open.current();
  }).current;
  // Leaving during the thank-you still counts the share: open now instead of after the timer.
  useEffect(() => () => { if (opening.current) analysis(); }, [analysis]);
  const mission = useMissionStats();
  const { busy, note, share } = useMissionShare(card, mission.caption, () => {
    shared.current = true; setThanks(true); buzz("success");
    opening.current = setTimeout(() => { opening.current = null; analysis(); }, 900); // back from WhatsApp: a short thank-you, then the Analysis
  });
  // A share, and whatever came of it (sent, the share sheet closed without sending, the share did not open): the Analysis.
  const go = async (where: "top" | "bottom", toWhatsApp: boolean) => {
    if (busy || shared.current || done.current) return;
    setFrom(where);
    await share(toWhatsApp);
    if (!shared.current) analysis();
  };
  // "Abhi nahi", the phone's back, a tap outside: the Analysis (a share already on its way is waited for).
  const later = () => { if (!busy && !shared.current) analysis(); };
  const noteView = (where: "top" | "bottom") => note && from === where
    ? <Animated.View entering={reduced ? undefined : FadeIn}><T testID="share-gate-note" w="semibold" size={12.5} color={colors.custom_mGold} style={styles.center}>{note}</T></Animated.View> : null;
  const action = (where: "top" | "bottom") => thanks
    ? <Animated.View entering={reduced ? undefined : ZoomIn.duration(260)} testID={`share-gate-thanks${where === "top" ? "" : "-bottom"}`} style={styles.thanks}>
      <Glyph name="heart" size={22} color={colors.onBrandPrimary} />
      <T w="heavy" size={narrow ? 15 : 17} color={colors.onBrandPrimary} style={{ flexShrink: 1 }}>Shukriya! Analysis khul raha hai…</T>
    </Animated.View>
    : <ShareButton testID={where === "top" ? "share-gate-share" : "share-gate-share-bottom"} title="Share karke Analysis dekho" busy={busy} onPress={() => void go(where, true)} />;

  return <Modal visible transparent animationType="none" statusBarTranslucent onRequestClose={later}>
    <StatusBar style="light" />
    <View style={styles.layer}>
      <Animated.View entering={reduced ? undefined : FadeIn.duration(180)} style={StyleSheet.absoluteFill}>
        <Pressable testID="share-gate-backdrop" accessibilityLabel="Abhi nahi, Analysis dikhao" onPress={later} style={[StyleSheet.absoluteFill, { backgroundColor: colors.custom_shade }]} />
      </Animated.View>
      <Animated.View testID="share-gate" entering={reduced ? undefined : SlideInDown.duration(300)} style={[styles.panel, { marginTop: insets.top + 56 }]}>
        <LinearGradient colors={[colors.custom_mBlueMid, colors.custom_mBlueTo, colors.custom_mBlueNight]} locations={[0, 0.45, 1]} style={StyleSheet.absoluteFill} />
        <View style={styles.handle} />
        <ScrollView contentContainerStyle={{ paddingTop: space.sm, paddingBottom: insets.bottom + space.xl, paddingHorizontal: space.lg, gap: space.lg }} showsVerticalScrollIndicator={false}>
          <Animated.View entering={enter(0)} style={styles.head}>
            <View style={styles.badge}><Glyph name="check" size={20} color={colors.custom_mNavy} stroke={2.4} /></View>
            <T w="heavy" size={10.5} color={colors.custom_mGold} style={{ letterSpacing: 2.4 }}>TEST SUBMIT HO GAYA</T>
            <T testID="share-gate-title" w="heavy" size={narrow ? 20 : 24} color={colors.custom_mWhite} style={styles.center}>Aapka result taiyaar hai 🎉</T>
            {title ? <T size={13} color={colors.custom_mInk} numberOfLines={1} style={styles.center}>{title}</T> : null}
          </Animated.View>

          <Animated.View entering={enter(1)} style={{ gap: space.sm }}>{action("top")}{noteView("top")}</Animated.View>

          <Animated.View entering={enter(2)} style={styles.cardWrap}>
            <View ref={card} collapsable={false}><MissionCard width={w} helped={mission.stats?.helped} name={mission.name} /></View>
          </Animated.View>

          <Animated.View entering={enter(3)} style={{ gap: space.sm }}>
            {action("bottom")}
            <Press testID="share-gate-more" onPress={() => void go("bottom", false)} disabled={busy || thanks} accessibilityLabel="Doosre app se share karke Analysis dekho" style={styles.more}>
              <Glyph name="share-variant" size={16} color={colors.custom_mInk} />
              <T w="semibold" size={13} color={colors.custom_mInk}>Doosre app se share karo</T>
            </Press>
            {noteView("bottom")}
            <Press testID="share-gate-later" onPress={later} disabled={busy || thanks} accessibilityLabel="Abhi nahi, Analysis dikhao" style={styles.later}>
              <T w="bold" size={14} color={colors.custom_mWhite}>Abhi nahi, Analysis dikhao</T>
              <Glyph name="arrow-right" size={16} color={colors.custom_mWhite} />
            </Press>
          </Animated.View>
        </ScrollView>
      </Animated.View>
    </View>
  </Modal>;
}

const styles = StyleSheet.create({
  layer: { flex: 1, justifyContent: "flex-end" },
  // Most of the screen (the card is big); a strip of the marks stays in sight, dimmed, above it.
  panel: { flex: 1, borderTopLeftRadius: 28, borderTopRightRadius: 28, overflow: "hidden", backgroundColor: colors.custom_mBlueNight },
  handle: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, marginTop: space.sm, backgroundColor: colors.custom_mLine },
  head: { alignItems: "center", gap: 6 },
  badge: { width: 40, height: 40, borderRadius: 20, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_mGold, marginBottom: 2 },
  center: { textAlign: "center" },
  later: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, minHeight: 48, borderRadius: 16, borderWidth: 1,
    borderColor: colors.custom_mLine, backgroundColor: colors.custom_mGlass },
  cardWrap: { alignSelf: "center", borderRadius: 22, shadowColor: colors.custom_mBlueNight, shadowOpacity: 0.6, shadowRadius: 22, shadowOffset: { width: 0, height: 12 }, elevation: 10 },
  thanks: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm, minHeight: 64, borderRadius: 18, backgroundColor: colors.success },
  more: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 6, minHeight: 44 },
});
