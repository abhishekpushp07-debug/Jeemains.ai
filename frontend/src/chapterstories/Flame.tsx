// Phase 34h Story streak flame: the gentle flame pill at the start of every chapter story rail, its water-glass sheet,
// and the tiny chip the viewer raises when today's 5th new card is seen. Today done = a warm ember → gold flame
// (milestones 3 / 7 / 15 / 30 / 50 / 100: a slightly richer static glow); not yet = a calm outlined flame with
// "Aaj 5 cards = streak safe" and tiny progress dots. The lit flame flickers very gently (UI thread on native, CSS on
// the web), paused in the background, still under Reduce Motion / Smooth Mode. No guilt, no notifications.
import React, { useEffect, useId, useState } from "react";
import { Modal, Platform, Pressable, StyleSheet, View, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Svg, { Defs, LinearGradient, Path, Stop } from "react-native-svg";

import { PressScale } from "@/src/glass/Glass";
import { useMotion } from "@/src/motion/MotionProvider";
import { flame, useTheme, water } from "@/src/theme";
import { useSheetInk, WaterSheet } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { MILESTONES, type Streak } from "@/src/witcards/streak";

const D = "M12 2.2c1.4 3.3 4.9 5.4 4.9 9.9a4.9 4.9 0 0 1-9.8 0c0-2.2 1-3.6 2.2-4.8.3 1.6 1.2 2.6 2.3 3C11 7.9 11.5 5.1 12 2.2z";
const WEB = Platform.OS === "web";
const css = (s: object) => s as ViewStyle;
const flick = StyleSheet.create({
  web: css({ animationKeyframes: [{ "0%": { transform: "scale(1) rotate(0deg)" }, "35%": { transform: "scale(1.05) rotate(-2deg)" }, "70%": { transform: "scale(0.98) rotate(1.5deg)" }, "100%": { transform: "scale(1) rotate(0deg)" } }],
    animationDuration: "1600ms", animationIterationCount: "infinite", animationTimingFunction: "ease-in-out", transformOrigin: "50% 90%" }),
});

export function Flame({ size, lit, rich, still }: { size: number; lit: boolean; rich?: boolean; still?: boolean }) {
  const { colors } = useTheme();
  const { decor, appActive } = useMotion();
  const id = useId().replace(/[^a-zA-Z0-9]/g, "");
  const run = lit && !still && decor && appActive;
  const f = useSharedValue(0);
  useEffect(() => {
    if (run && !WEB) f.value = withRepeat(withSequence(withTiming(1, { duration: 560, easing: Easing.inOut(Easing.sin) }), withTiming(-0.6, { duration: 560, easing: Easing.inOut(Easing.sin) }), withTiming(0, { duration: 480 })), -1, false);
    else cancelAnimation(f);
    return () => cancelAnimation(f);
  }, [run, f]);
  const style = useAnimatedStyle(() => ({ transform: [{ scale: 1 + 0.05 * Math.max(0, f.value) }, { rotate: `${-2 * f.value}deg` }] }));
  const art = (
    <Svg width={size} height={size} viewBox="5 1.6 14 17.6">
      <Defs>
        <LinearGradient id={`${id}g`} x1="0.5" y1="1" x2="0.5" y2="0">
          <Stop offset="0" stopColor={flame.ember} />
          <Stop offset="1" stopColor={flame.gold} />
        </LinearGradient>
      </Defs>
      {lit ? <Path d={D} fill={`url(#${id}g)`} /> : <Path d={D} fill="none" stroke={colors.textSecondary} strokeWidth={1.6} strokeLinejoin="round" />}
    </Svg>
  );
  return (
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      {lit ? <View pointerEvents="none" style={[styles.halo, { width: size * (rich ? 1.5 : 1.2), height: size * (rich ? 1.5 : 1.2), borderRadius: size, backgroundColor: rich ? flame.richGlow : flame.glow, borderWidth: rich ? 1 : 0, borderColor: flame.rim }]} /> : null}
      {run && WEB ? <View style={[flick.web, { transformOrigin: "50% 90%" }]}>{art}</View> : <Animated.View style={[{ transformOrigin: "50% 90%" }, style]}>{art}</Animated.View>}
    </View>
  );
}

const Dots = ({ n, goal, color, off }: { n: number; goal: number; color: string; off: string }) => (
  <View style={styles.dots} accessibilityLabel={`${n} of ${goal}`}>
    {Array.from({ length: goal }, (_, i) => <View key={i} style={[styles.dot, { backgroundColor: i < n ? color : off }]} />)}
  </View>
);

/** The pill at the start of the rail (a rail cell: the pill where a ring sits, its line where a name sits). */
export function FlamePill({ streak }: { streak: Streak }) {
  const { colors, scheme } = useTheme();
  const [open, setOpen] = useState(false);
  const lit = streak.today_done;
  const rich = lit && MILESTONES.includes(streak.current);
  const state = lit ? (rich ? "milestone" : "done") : streak.current || streak.today_count ? "pending" : "none";
  const light = scheme === "light";
  return (
    <>
      <PressScale testID="streak-pill" accessibilityRole="button" accessibilityLabel={`Story streak ${streak.current} din${lit ? ", aaj safe" : ""}`} onPress={() => setOpen(true)} style={styles.cell}>
        <View testID={`streak-pill-${state}`} style={[styles.pill, { backgroundColor: lit ? flame.pillLit[light ? "light" : "dark"] : colors.glassTop, borderColor: rich ? flame.gold : lit ? flame.rim : colors.hairline }]}>
          <Flame size={24} lit={lit} rich={rich} />
          <T testID="streak-pill-days" variant="label" style={{ color: colors.text }}>{`${streak.current} din`}</T>
          {lit ? null : <Dots n={Math.min(streak.today_count, streak.goal)} goal={streak.goal} color={flame.ember} off={colors.hairline} />}
        </View>
        <T testID="streak-pill-hint" variant="caption" style={[styles.hint, { color: colors.textSecondary }]}>{lit ? "Story streak" : "Aaj 5 cards = streak safe"}</T>
      </PressScale>
      {open ? <StreakSheet open streak={streak} onClose={() => setOpen(false)} /> : null}
    </>
  );
}

const CHEER = (s: Streak) => (s.today_done ? (MILESTONES.includes(s.current) ? `${s.current} din! Shandaar, aise hi chalte raho.` : "Aaj ka streak safe hai. Badhiya!")
  : s.current ? `Aaj ${s.goal - s.today_count} aur cards, aur streak aage badhega.` : "Roz 5 naye Wit Cards, aur streak shuru.");

function StreakSheet({ open, streak, onClose }: { open: boolean; streak: Streak; onClose: () => void }) {
  const insets = useSafeAreaInsets();
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={onClose}>
      <Pressable testID="streak-sheet-backdrop" style={[StyleSheet.absoluteFill, { backgroundColor: flame.scrim }]} onPress={onClose} accessibilityLabel="Band karo" />
      <View pointerEvents="box-none" style={[styles.sheetWrap, { paddingBottom: insets.bottom + 12 }]}>
        <WaterSheet testID="streak-sheet" style={styles.sheet}>
          <SheetBody streak={streak} onClose={onClose} />
        </WaterSheet>
      </View>
    </Modal>
  );
}

function SheetBody({ streak, onClose }: { streak: Streak; onClose: () => void }) {
  const ink = useSheetInk() ?? water.ink.deep;
  return (
    <>
      <View style={styles.sheetTop}>
        <Flame size={34} lit={streak.today_done} rich={streak.today_done && MILESTONES.includes(streak.current)} />
        <View style={{ flex: 1 }}>
          <T variant="eyebrow" style={{ color: ink.soft, letterSpacing: 1.4 }}>STORY STREAK</T>
          <T testID="streak-sheet-current" variant="title" style={{ color: ink.on }}>{`${streak.current} din`}</T>
        </View>
        <PressScale testID="streak-sheet-close" onPress={onClose} accessibilityRole="button" accessibilityLabel="Band karo" style={[styles.close, { borderColor: ink.faint, backgroundColor: ink.track }]}>
          <T variant="label" style={{ color: ink.on }}>OK</T>
        </PressScale>
      </View>
      <T testID="streak-sheet-best" variant="callout" style={{ color: ink.soft }}>{`Best: ${streak.best} din · Aaj: ${Math.min(streak.today_count, streak.goal)} / ${streak.goal} naye cards`}</T>
      <View testID="streak-sheet-week" style={styles.week}>
        {streak.last7.map((d) => (
          <View key={d.day} style={styles.day}>
            <View testID={`streak-day-${d.day}`} style={[styles.dayDot, d.done ? { backgroundColor: flame.ember, borderColor: flame.gold } : { borderColor: ink.faint, backgroundColor: ink.track }]} />
            <T variant="caption" style={{ color: ink.soft, fontSize: 11 }}>{["S", "M", "T", "W", "T", "F", "S"][new Date(`${d.day}T00:00:00Z`).getUTCDay()]}</T>
          </View>
        ))}
      </View>
      <T testID="streak-sheet-cheer" variant="body" style={{ color: ink.on }}>{CHEER(streak)}</T>
    </>
  );
}

/** The viewer's 1.5 s chip when today's 5th new card is seen: rises over the black, never blocks reading. */
export function StreakChip({ days, still }: { days: number; still: boolean }) {
  const y = useSharedValue(still ? 0 : 14), o = useSharedValue(still ? 1 : 0);
  useEffect(() => {
    if (still) return;
    y.value = withTiming(0, { duration: 260, easing: Easing.out(Easing.quad) });
    o.value = withSequence(withTiming(1, { duration: 200 }), withTiming(1, { duration: 1050 }), withTiming(0, { duration: 250 }));
  }, [still, y, o]);
  const style = useAnimatedStyle(() => ({ opacity: o.value, transform: [{ translateY: y.value }] }));
  return (
    <Animated.View testID="streak-chip" pointerEvents="none" style={[styles.chip, { backgroundColor: flame.chip, borderColor: flame.rim }, style]}>
      <Flame size={18} lit still />
      <T variant="label" style={{ color: flame.chipText }}>{`Streak ${days} din`}</T>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  cell: { width: 96, alignItems: "center", gap: 6, flexShrink: 0 },
  pill: { height: 66, width: 96, borderRadius: 33, borderWidth: 1, alignItems: "center", justifyContent: "center", gap: 1 },
  halo: { position: "absolute" },
  dots: { flexDirection: "row", gap: 3, marginTop: 2 },
  dot: { width: 5, height: 5, borderRadius: 2.5 },
  hint: { textAlign: "center", fontSize: 11, lineHeight: 14 },
  sheetWrap: { flex: 1, justifyContent: "flex-end", paddingHorizontal: 12 },
  sheet: { gap: 14 },
  sheetTop: { flexDirection: "row", alignItems: "center", gap: 12 },
  close: { minWidth: 56, height: 40, borderRadius: 20, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  week: { flexDirection: "row", justifyContent: "space-between" },
  day: { alignItems: "center", gap: 4, width: 32 },
  dayDot: { width: 18, height: 18, borderRadius: 9, borderWidth: 1.5 },
  chip: { flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 14, minHeight: 36, borderRadius: 18, borderWidth: 1 },
});
