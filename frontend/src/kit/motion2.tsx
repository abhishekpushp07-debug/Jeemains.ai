// The glass interaction kit, part 2 (Phase 27b, REQ-710–714; design_refs/videos/MOTION_GUIDE_2.md). Wit Cards-theme
// screens only. Transform and opacity only, on the UI thread, 150–300 ms gentle springs; every piece shows its still end
// state under Reduce Motion or Smooth Mode (useMoves). Glows sit on their own non-text layers; light text never glows.
import { useEffect, useState } from "react";
import { StyleProp, StyleSheet, View, ViewStyle } from "react-native";
import Animated, { Easing, SharedValue, useAnimatedStyle, useSharedValue, withDelay, withRepeat, withSequence, withSpring, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, LinearGradient as SvgLinearGradient, Stop } from "react-native-svg";

import { Icon } from "@/src/icons/Icon";
import { SPRING } from "@/src/kit/feedback";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";

/** True when decorative motion may run: not Reduce Motion and not Smooth Mode. */
export function useMoves() {
  const { animate, smoothLevel } = useMotion();
  return animate && smoothLevel === 0;
}

const GENTLE = { damping: 18, stiffness: 260, mass: 0.7 };

/** False on the first render, true one frame later: a decoration joins after the frame that mounts its screen or list,
 * so it never adds to that frame (REQ-714). */
function useNextFrame() {
  const [on, setOn] = useState(false);
  useEffect(() => { const f = requestAnimationFrame(() => setOn(true)); return () => cancelAnimationFrame(f); }, []);
  return on;
}

/** The Continue pill's arrow chip: a round chip at the end of the button whose arrow slides out on press (n2). */
export function ArrowChip({ press, color, fill }: { press: SharedValue<number>; color: string; fill: string }) {
  const chip = useAnimatedStyle(() => ({ transform: [{ translateX: press.value * 6 }] }));
  return (
    <Animated.View pointerEvents="none" style={[styles.chip, { backgroundColor: fill }, chip]}>
      <Icon name="arrowRight" size={16} color={color} strokeWidth={2} />
    </Animated.View>
  );
}

/** A soft glow under the one main CTA of a screen, breathing up while it is pressed (mounted on the first press, so the
 * screen's first paint pays nothing). A non-text layer. */
export function PressGlow({ press, color, radius }: { press: SharedValue<number>; color: string; radius: number }) {
  const st = useAnimatedStyle(() => ({ opacity: press.value * 0.9, transform: [{ scale: 1 + press.value * 0.04 }] }));
  return <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, { borderRadius: radius, boxShadow: `0 0 22px 2px ${color}` }, st]} />;
}

/** Small vector confetti (≤ 1 s): 14 slim pieces burst out of the button centre and fade. Nothing under still motion. */
const PIECES = Array.from({ length: 14 }, (_, i) => {
  const a = (i / 14) * Math.PI * 2 + (i % 2 ? 0.2 : -0.1);
  const d = 46 + (i % 3) * 16;
  return { x: Math.cos(a) * d * 1.5, y: Math.sin(a) * d - 18, r: (i * 47) % 180, w: i % 3 === 0 ? 8 : 6, h: i % 3 === 0 ? 3 : 6 };
});
export function Confetti({ fire, testID = "confetti" }: { fire: boolean; testID?: string }) {
  const moves = useMoves();
  const { colors } = useTheme();
  const t = useSharedValue(0);
  useEffect(() => { if (fire && moves) { t.value = 0; t.value = withTiming(1, { duration: 900, easing: Easing.out(Easing.cubic) }); } }, [fire, moves, t]);
  if (!fire || !moves) return null;
  const tones = [colors.gold, colors.emerald, colors.sapphire, colors.ruby];
  return <View testID={testID} pointerEvents="none" style={styles.burst}>{PIECES.map((p, i) => <Piece key={i} t={t} p={p} color={tones[i % tones.length]} />)}</View>;
}
function Piece({ t, p, color }: { t: SharedValue<number>; p: (typeof PIECES)[number]; color: string }) {
  const st = useAnimatedStyle(() => ({
    opacity: t.value < 0.7 ? 1 : (1 - t.value) / 0.3,
    transform: [{ translateX: p.x * t.value }, { translateY: p.y * t.value + 30 * t.value * t.value }, { rotate: `${p.r + 220 * t.value}deg` }, { scale: 0.6 + 0.4 * Math.min(1, t.value * 3) }],
  }));
  return <Animated.View style={[styles.piece, { width: p.w, height: p.h, borderRadius: p.h / 2, backgroundColor: color }, st]} />;
}

/** The selection outline that snaps around a filter chip on select (n3): its own layer, opacity + scale. */
export function OutlineDraw({ on, color, radius }: { on: boolean; color: string; radius: number }) {
  return useNextFrame() ? <Outline on={on} color={color} radius={radius} /> : null;
}
function Outline({ on, color, radius }: { on: boolean; color: string; radius: number }) {
  const moves = useMoves();
  const v = useSharedValue(moves ? 0 : on ? 1 : 0); // drawn in when it mounts on the newly chosen chip
  useEffect(() => { v.value = moves ? withSpring(on ? 1 : 0, GENTLE) : on ? 1 : 0; }, [on, moves, v]);
  const st = useAnimatedStyle(() => ({ opacity: v.value, transform: [{ scaleX: 1.12 - 0.12 * v.value }, { scaleY: 1.3 - 0.3 * v.value }] }));
  return <Animated.View pointerEvents="none" style={[styles.outline, { borderRadius: radius, borderColor: color }, st]} />;
}

/** A thin circular progress ring (n1): the arc is drawn at its value; it eases in with opacity + rotation once. */
export function ProgressRing({ value, size = 30, stroke = 3, testID, color }: { value: number; size?: number; stroke?: number; testID?: string; color?: string }) {
  const { colors } = useTheme();
  const v = Math.max(0, Math.min(1, value));
  const r = (size - stroke) / 2, len = 2 * Math.PI * r;
  const ready = useNextFrame();
  return (
    <View testID={testID} accessibilityRole="progressbar" accessibilityValue={{ min: 0, max: 100, now: Math.round(v * 100) }} style={{ width: size, height: size }}>
      <Svg width={size} height={size} style={StyleSheet.absoluteFill}><Circle cx={size / 2} cy={size / 2} r={r} stroke={colors.track} strokeWidth={stroke} fill="none" /></Svg>
      {v > 0 && ready ? <RingArc size={size} r={r} stroke={stroke} dash={`${len * v} ${len}`} color={color ?? colors.sapphire} sweep={color ? null : colors.ring} /> : null}
    </View>
  );
}
/** The ring's arc: drawn at its value, easing in once with opacity + rotation (UI thread). */
function RingArc({ size, r, stroke, dash, color, sweep }: { size: number; r: number; stroke: number; dash: string; color: string; sweep: string[] | null }) {
  const moves = useMoves();
  const t = useSharedValue(moves ? 0 : 1);
  useEffect(() => { if (moves) t.value = withTiming(1, { duration: 320, easing: Easing.out(Easing.cubic) }); }, [moves, t, dash]);
  const st = useAnimatedStyle(() => ({ opacity: t.value, transform: [{ rotate: `${-90 - 40 * (1 - t.value)}deg` }] }));
  return (
    <Animated.View style={[StyleSheet.absoluteFill, st]}>
      <Svg width={size} height={size}>
        {/* Royal Navy (Phase 29b): the reference's teal → gold-olive sweep; other themes keep their single colour */}
        {sweep ? <Defs><SvgLinearGradient id="ring-sweep" x1="0" y1="0" x2="1" y2="1"><Stop offset="0" stopColor={sweep[0]} /><Stop offset="1" stopColor={sweep[1]} /></SvgLinearGradient></Defs> : null}
        <Circle cx={size / 2} cy={size / 2} r={r} stroke={sweep ? "url(#ring-sweep)" : color} strokeWidth={stroke} fill="none" strokeLinecap="round" strokeDasharray={dash} />
      </Svg>
    </Animated.View>
  );
}

/** The "checking" underline (n3): a light bar sweeping under the PIN boxes while the PIN is being checked. */
export function SweepLine({ on, color, testID }: { on: boolean; color: string; testID?: string }) {
  const moves = useMoves();
  const [w, setW] = useState(0);
  const x = useSharedValue(0);
  useEffect(() => { x.value = on && moves ? withRepeat(withSequence(withTiming(0, { duration: 0 }), withTiming(1, { duration: 900, easing: Easing.inOut(Easing.quad) })), -1, false) : 0; }, [on, moves, x]);
  const st = useAnimatedStyle(() => ({ transform: [{ translateX: -w * 0.3 + x.value * w * 1.3 }] }));
  return (
    <View testID={testID} pointerEvents="none" onLayout={(e) => setW(e.nativeEvent.layout.width)} style={[styles.sweepBox, { opacity: on ? 1 : 0 }]}>
      {moves ? <Animated.View style={[styles.sweepBar, { width: Math.max(40, w * 0.3), backgroundColor: color }, st]} /> : <View style={[StyleSheet.absoluteFill, { backgroundColor: color, opacity: 0.5 }]} />}
    </View>
  );
}

/** A check that ticks in (scale pop) when a sheet row becomes the chosen one (n1). */
export function TickIcon({ on, color }: { on: boolean; color: string }) {
  const moves = useMoves();
  const s = useSharedValue(on ? 1 : 0);
  useEffect(() => { s.value = moves ? (on ? withSequence(withTiming(0.4, { duration: 0 }), withSpring(1, SPRING)) : withTiming(0, { duration: 150 })) : on ? 1 : 0; }, [on, moves, s]);
  const st = useAnimatedStyle(() => ({ opacity: s.value > 0.05 ? 1 : 0, transform: [{ scale: s.value }] }));
  return <Animated.View style={st}><Icon name="check" size={18} color={color} strokeWidth={2.4} /></Animated.View>;
}

/** Deck open (n1): two ghost cards fan up from the bottom behind the first card and settle under it, once. */
export function DeckFan({ radius = 26 }: { radius?: number }) {
  const moves = useMoves();
  const [on, setOn] = useState(false); // invisible at its start, so it mounts one frame after the deck's first paint
  useEffect(() => { if (!moves) return; const f = requestAnimationFrame(() => setOn(true)); return () => cancelAnimationFrame(f); }, [moves]);
  return on ? <Fan radius={radius} /> : null;
}
function Fan({ radius }: { radius: number }) {
  const { colors } = useTheme();
  const [gone, setGone] = useState(false);
  const t = useSharedValue(0);
  const out = useSharedValue(0); // after settling the ghosts fade away: the deck at rest looks exactly as before
  useEffect(() => {
    t.value = withSpring(1, { damping: 14, stiffness: 140, mass: 0.8 });
    out.value = withDelay(420, withTiming(1, { duration: 220 }));
    const h = setTimeout(() => setGone(true), 700);
    return () => clearTimeout(h);
  }, [t, out]);
  const back = useAnimatedStyle(() => ({ opacity: 0.5 * t.value * (1 - out.value), transform: [{ translateY: 120 * (1 - t.value) + 10 }, { rotate: `${-4 * t.value}deg` }, { scale: 0.94 }] }));
  const mid = useAnimatedStyle(() => ({ opacity: 0.7 * t.value * (1 - out.value), transform: [{ translateY: 80 * (1 - t.value) + 5 }, { rotate: `${3 * t.value}deg` }, { scale: 0.97 }] }));
  if (gone) return null;
  const ghost = { borderRadius: radius, backgroundColor: colors.glassTop, borderColor: colors.hairline };
  return (
    <View pointerEvents="none" style={StyleSheet.absoluteFill}>
      <Animated.View style={[StyleSheet.absoluteFill, styles.ghost, ghost, back]} />
      <Animated.View style={[StyleSheet.absoluteFill, styles.ghost, ghost, mid]} />
    </View>
  );
}

/** Deck open: the deck itself rises from the bottom with an elastic settle (pairs with DeckFan); runs when it mounts. */
export function DeckRise({ children, style }: { children: React.ReactNode; style?: StyleProp<ViewStyle> }) {
  const moves = useMoves();
  const t = useSharedValue(moves ? 0 : 1);
  useEffect(() => { if (moves) t.value = withSpring(1, { damping: 13, stiffness: 150, mass: 0.8 }); }, [moves, t]);
  const st = useAnimatedStyle(() => ({ opacity: Math.min(1, t.value * 1.6), transform: [{ translateY: 140 * (1 - t.value) }] }));
  return <Animated.View style={[style, st]}>{children}</Animated.View>;
}

const styles = StyleSheet.create({
  chip: { width: 32, height: 32, borderRadius: 16, alignItems: "center", justifyContent: "center" },
  burst: { position: "absolute", left: "50%", top: "50%", width: 0, height: 0, overflow: "visible" },
  piece: { position: "absolute", left: -3, top: -3 },
  sweepBox: { height: 2, borderRadius: 1, overflow: "hidden", marginTop: 8 },
  sweepBar: { height: 2, borderRadius: 1 },
  ghost: { borderWidth: 1 },
  outline: { position: "absolute", left: -1, top: -1, right: -1, bottom: -1, borderWidth: 1 }, // lies exactly on the chip's own 1 pt border
});
