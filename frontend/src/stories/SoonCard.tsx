import React from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import Animated from "react-native-reanimated";
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { useLowMotion } from "@/src/motion";
import { JEWELS } from "@/src/rank/JewelFace";
import { colors, space } from "@/src/theme";
import type { Look } from "./config";
import { CountUp, RISE } from "./JewelCard";
import type { Slide } from "./slides";

// A coming-soon story's slide (Stories 2.0, plan/plan.md pocket 5): on top (about 45% of the page) the exam's picture,
// with rounded corners, melting into the page's colour below; until the picture has arrived (it is kept on the phone
// after the first time) a drawn scene in the story's colours stands in its place, never an empty box. Below it
// "IT'S COMING SOON" in a shining gold pill with soft sparkles ("IT'S TODAY" on the day, none once it is over), the
// exam's name in big letters, and its date: the days
// to go as the biggest number, "today", "over", or "not announced yet". The words are all the app's own; the picture
// has none.
const GOLD = JEWELS.champ;

export const SoonCard = React.memo(function SoonCard({ slide, look, front = true }: { slide: Slide; look: Look; front?: boolean }) {
  const low = useLowMotion();
  const { width, height } = useWindowDimensions();
  const info = slide.soonInfo;
  if (!info) return null;
  const s = info.state;
  // The picture is 4:3 and gives up height (down to 96) when the words and the buttons need the room: a short phone.
  const artH = Math.round(Math.min(height * 0.45 - 72, (width - space.xl * 2) * 0.75, 320));
  return (
    <Animated.View key={front ? "front" : "side"} testID="story-soon" entering={low || !front ? undefined : RISE} style={styles.wrap}>
      <View testID="story-soon-scene" style={[styles.art, { height: artH }]}>
        <LinearGradient colors={look.tile.from === look.tile.to ? [look.deep[0], look.deep[1]] : [look.tile.from, look.tile.to]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
        <View style={[styles.sun, { backgroundColor: look.tile.line }]} />
        <View style={[styles.hill, { backgroundColor: look.tile.chip }]} />
        {info.art ? <Image testID="story-soon-art" source={{ uri: info.art }} cachePolicy="memory-disk" contentFit="cover" transition={low ? 0 : 250}
          style={StyleSheet.absoluteFill} accessible={false} /> : null}
        <LinearGradient pointerEvents="none" colors={[`${look.deep[0]}00`, look.deep[0]]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.fade} />
      </View>
      {s.kind === "over" ? null : <View style={styles.pillBox}>
        <Shine radius={18} ring={1.5} edge={GOLD.edge} gloss={GOLD.gloss} glint={GOLD.glint} band={24} part={40} sparkles={3} face={styles.pill}
          backdrop={<LinearGradient pointerEvents="none" colors={[GOLD.from, GOLD.to]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}>
          <T testID="story-soon-pill" w="heavy" size={12} color={GOLD.ink} style={styles.pillText}>{s.kind === "today" ? "IT'S TODAY" : "IT'S COMING SOON"}</T>
        </Shine>
      </View>}
      <T testID="story-soon-exam" w="heavy" size={34} color={colors.custom_s2Ink} numberOfLines={1} adjustsFontSizeToFit style={styles.exam}>{info.exam.toUpperCase()}</T>
      <View testID={`story-soon-state-${s.kind}`} style={styles.state}>
        {s.kind === "days" ? <>
          <View style={styles.daysRow}>
            <CountUp testID="story-soon-days" value={s.days} color={look.tile.line} still={low} size={64} />
            <T w="heavy" size={20} color={colors.custom_s2Ink} style={styles.daysWord}>din baaki</T>
          </View>
          <T size={15} color={colors.custom_s2Muted}>Exam: {s.date}</T>
        </> : s.kind === "today" ? <>
          <T w="heavy" size={44} color={look.tile.line}>Aaj exam hai</T>
          <T size={15} color={colors.custom_s2Muted}>{s.date} · All the best!</T>
        </> : s.kind === "over" ? <>
          <T w="heavy" size={30} color={colors.custom_s2Ink}>Exam ho gaya</T>
          <T size={15} color={colors.custom_s2Muted}>{s.date} ko hua. Ab cut off aur colleges dekho.</T>
        </> : <>
          <T w="heavy" size={22} color={colors.custom_s2Ink} style={styles.center}>Tareekh abhi announce nahi hui</T>
          <T size={15} color={colors.custom_s2Muted} style={styles.center}>Official tareekh aate hi yahan ulti ginti dikhegi.</T>
        </>}
      </View>
    </Animated.View>
  );
});

const styles = StyleSheet.create({
  wrap: { alignSelf: "stretch", alignItems: "center", gap: space.md, flexShrink: 1, minHeight: 0 },
  art: { alignSelf: "stretch", borderRadius: 24, overflow: "hidden", flexShrink: 1, minHeight: 96 },
  sun: { position: "absolute", width: 120, height: 120, borderRadius: 60, top: "18%", right: "16%", opacity: 0.5 },
  hill: { position: "absolute", left: "-10%", right: "-10%", bottom: "-30%", height: "70%", borderRadius: 400, opacity: 0.7 },
  fade: { position: "absolute", left: 0, right: 0, bottom: 0, height: "38%" },
  pillBox: { marginTop: -space.xl },
  pill: { paddingHorizontal: space.lg, paddingVertical: space.sm, alignItems: "center", justifyContent: "center", minHeight: 36 },
  pillText: { letterSpacing: 2 },
  exam: { letterSpacing: 1, textAlign: "center", alignSelf: "stretch" },
  state: { alignItems: "center", gap: space.xs },
  daysRow: { flexDirection: "row", alignItems: "baseline", gap: space.sm },
  daysWord: { marginBottom: 6 },
  center: { textAlign: "center" },
});
