// Celebrations (Phase 14, REQ-270–278), kept light: the cheer squad (the old app's 8-count routine on our own modest
// illustration), the diamond flight with sparks when a diamond is won (Phase 36a: the Quiz disc's diamond) (never blocks the next card), the combo meter
// and the next-diamond chip. Reduce Motion or Smooth Mode: still versions. Sound off: silent.
import { memo, useEffect } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withDelay, withSequence, withSpring, withTiming } from "react-native-reanimated";

import { useAccount } from "@/src/account/AccountProvider";
import { SquadInfo } from "@/src/cup/api";
import { CheerSquad as JlCheerSquad } from "@/src/jl/rapid/CheerSquad";
import { ScreenMotion } from "@/src/jl/motion";
import { PaletteContext, rapidColors } from "@/src/jl/theme";
import { useSquad } from "@/src/cup/squad";
import { useWho } from "@/src/duel/api";
import { useMotion } from "@/src/motion/MotionProvider";
import { DiamondKey } from "@/src/objects/DiamondKey";
import { GEMS } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";


export const useStill = () => { const m = useMotion(); return !m.animate || m.smoothLevel >= 1; };

/** The squad banner over the result. Plays the 8-count once with a soft cheer; a tap anywhere closes it. Everything
 *  moves on the UI thread (both poses stay mounted and swap by opacity), so a beat never re-renders anything. */
// Memoised: a card screen re-renders on every tap, and the hidden squad show must not redraw with it (Q-163).
export const CheerSquad = memo(function CheerSquad({ open, title, onClose, squad: forced, crowns }: { open: boolean; title: string; onClose: () => void; squad?: SquadInfo; crowns?: number }) {
  const mine = useSquad(useWho());
  const squad = forced ?? mine; // REQ-407: the equipped squad (else the best unlocked, else Rookie) dances in every celebration
  const { account } = useAccount();
  // Phase 24: the reference app's own cheer squad show (src/jl/rapid/CheerSquad.tsx) — its dancers, banner and lights.
  // A champion's squad dances for the champion; your own dances for you.
  // A champion's squad (crowns given) dances for the champion; a squad preview or your own dances for you.
  const champion = crowns !== undefined;
  const name = champion ? title : account?.name || "You";
  if (!open) return null; // the show's dancers run endless clocks: mounted only while it plays
  return <ScreenMotion><PaletteContext.Provider value={rapidColors}>
    <JlCheerSquad visible={open} name={name} level={squad.level} title={squad.title} crown={{ won: champion ? Math.max(1, crowns!) : 0, real: 0 }} headline={champion || title === squad.title ? undefined : title.replace(/!$/, "")} onClose={onClose} />
  </PaletteContext.Provider></ScreenMotion>;
});

/** The Phoenix flies across with sparks when a diamond is won. pointerEvents none: the next card is never blocked. */
export function PhoenixFlight({ gem, onDone }: { gem: string | null; onDone: () => void }) {
  const { colors } = useTheme();
  const { width } = useWindowDimensions();
  const still = useStill();
  const x = useSharedValue(-120), o = useSharedValue(0);
  useEffect(() => {
    if (!gem) return;
    if (still) { o.value = 1; const t = setTimeout(() => { o.value = 0; onDone(); }, 1100); return () => clearTimeout(t); }
    x.value = -120; o.value = 1;
    x.value = withTiming(width + 40, { duration: 1300, easing: Easing.inOut(Easing.quad) });
    o.value = withDelay(1100, withTiming(0, { duration: 200 }));
    const t = setTimeout(onDone, 1350);
    return () => clearTimeout(t);
  }, [gem]); // eslint-disable-line react-hooks/exhaustive-deps
  const fly = useAnimatedStyle(() => ({ opacity: o.value, transform: [{ translateX: still ? width / 2 - 40 : x.value }, { translateY: still ? 0 : Math.sin(x.value / 60) * 6 }] }));
  if (!gem) return null;
  return (
    <View pointerEvents="none" style={StyleSheet.absoluteFill}>
      <Animated.View testID="phoenix-flight" style={[styles.flight, fly]}>
        <DiamondKey size={64} active running />
        {[0, 1, 2, 3].map((i) => <View key={i} style={[styles.spark, { backgroundColor: colors.gold, left: -10 - i * 12, top: 30 + (i % 2) * 10, opacity: 0.8 - i * 0.18 }]} />)}
        <T variant="caption" style={{ color: colors.gold }}>{gem} diamond!</T>
      </Animated.View>
    </View>
  );
}

/** Combo meter: from 2 right in a row, glows "x{n} streak!" and pops on each step. */
export function ComboMeter({ n }: { n: number }) {
  const { colors } = useTheme();
  const still = useStill();
  const s = useSharedValue(1);
  useEffect(() => { if (n >= 2 && !still) s.value = withSequence(withTiming(1.18, { duration: 90 }), withSpring(1, { damping: 10, stiffness: 260 })); }, [n, still, s]);
  const st = useAnimatedStyle(() => ({ transform: [{ scale: s.value }] }));
  if (n < 2) return null;
  return (
    <Animated.View testID="combo-meter" style={[styles.combo, { borderColor: colors.gold, backgroundColor: colors.goldFill, boxShadow: `0 0 12px ${colors.goldFill}` }, st]}>
      <T variant="label" style={{ color: colors.gold }}>x{n} streak!</T>
    </Animated.View>
  );
}

/** The next diamond: "{streak}/{next}" while a round runs (REQ-247). */
export function GemChip({ streak }: { streak: number }) {
  const { colors } = useTheme();
  const next = GEMS.find(([at]) => streak < at);
  return (
    <View testID="gem-chip" style={[styles.gem, { borderColor: colors.hairline }]}>
      <View style={[styles.gemDot, { backgroundColor: colors.sapphire, transform: [{ rotate: "45deg" }] }]} />
      <T testID="gem-chip-text" variant="caption" tone="secondary">{next ? `${streak}/${next[0]} ${next[1]}` : `${streak} · all 5`}</T>
    </View>
  );
}

const styles = StyleSheet.create({
  scrim: { flex: 1, alignItems: "center", justifyContent: "center" },
  banner: { borderRadius: 28, borderWidth: 1, alignItems: "center", gap: 8, paddingVertical: 18, paddingHorizontal: 20 },
  pill: { borderWidth: 1, borderRadius: 999, paddingHorizontal: 12, paddingVertical: 3 },
  stage: { overflow: "hidden" },
  beam: { position: "absolute", top: -20, width: 34, marginLeft: -17, height: "130%", opacity: 0.16, borderRadius: 17 },
  confetti: { position: "absolute", width: 6, height: 9, borderRadius: 2, opacity: 0.85 },
  counts: { width: 160, height: 4, borderRadius: 2, overflow: "hidden" },
  countFill: { height: "100%", borderRadius: 2 },
  flight: { position: "absolute", top: "30%", left: 0, alignItems: "center" },
  spark: { position: "absolute", width: 6, height: 6, borderRadius: 3 },
  combo: { alignSelf: "flex-start", borderRadius: 16, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 5 },
  gem: { flexDirection: "row", alignItems: "center", gap: 6, borderWidth: 1, borderRadius: 14, paddingHorizontal: 10, paddingVertical: 4 },
  gemDot: { width: 8, height: 8, borderRadius: 1 },
});
