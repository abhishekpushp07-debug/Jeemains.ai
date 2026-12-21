// Phase 94c (UI v5): the owner's HUD. Top row: "LEVEL n" over 5 glossy hearts | small-caps SCORE, the huge score, BEST |
// round glossy TIME (purple ring, depleting continuously on the UI thread) and MOVES badges. Second row: the glossy
// hint button, "n tiles left" over a gradient bar with 3 stars, undo and help as white glass circles. Under the board:
// the status line (icon in a glass circle, small-caps title, one-line tip).
import { LinearGradient } from "expo-linear-gradient";
import { memo, useEffect, useRef } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedProps, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withSpring, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, LinearGradient as SvgGrad, Path, Stop } from "react-native-svg";

import { tipFor, STATUS, type Status } from "@/src/match/state/round";
import { fonts } from "@/src/theme";
import { useWorld } from "@/src/match/ui/World";

const ACircle = Animated.createAnimatedComponent(Circle);
const HEART = "M12 21s-7.5-4.6-9.6-9.3C.9 8.3 3 5 6.4 5c2.1 0 3.6 1.2 4.6 2.6.9-1.4 2.5-2.6 4.6-2.6 3.4 0 5.5 3.3 4 6.7C19.5 16.4 12 21 12 21z";

/** A glossy 3D heart; a lost one drains (its fill sinks) to a hollow outline. */
export const Heart = memo(function Heart({ on, size, reduce }: { on: boolean; size: number; reduce: boolean }) {
  const w = useWorld(), f = useSharedValue(on ? 1 : 0);
  useEffect(() => { f.set(withTiming(on ? 1 : 0, { duration: reduce ? 150 : 650, easing: Easing.inOut(Easing.quad) })); }, [on, f, reduce]);
  const fill = useAnimatedStyle(() => (reduce ? { opacity: f.get(), height: size } : { height: size * f.get() }));
  return <View style={[styles.heartBox, { width: size, height: size }]}>
    <Svg width={size} height={size} viewBox="0 0 24 24" style={StyleSheet.absoluteFill}><Path d={HEART} fill="rgba(255,255,255,0.35)" stroke={w.heartEmpty} strokeWidth={1.6} /></Svg>
    <Animated.View style={[styles.heartFill, { width: size }, fill]}>
      <Svg width={size} height={size} viewBox="0 0 24 24" style={styles.heartSvg}>
        <Defs><SvgGrad id="h" x1="0.2" y1="0" x2="0.7" y2="1"><Stop offset="0" stopColor="#FFB3D4" /><Stop offset="0.35" stopColor={w.heart[0]} /><Stop offset="1" stopColor={w.heart[1]} /></SvgGrad></Defs>
        <Path d={HEART} fill="url(#h)" stroke="rgba(140,0,50,0.45)" strokeWidth={0.8} />
        <Path d="M6.2 7.2c-1.8.3-2.8 2-2.3 3.7" stroke="#FFFFFF" strokeWidth={2.1} strokeLinecap="round" fill="none" opacity={0.92} />
        <Circle cx={16.4} cy={8.3} r={1.25} fill="#FFFFFF" opacity={0.9} />
        <Path d="M8 17.2c1.4 1.3 2.9 2.3 4 3" stroke="rgba(255,255,255,0.35)" strokeWidth={1.1} strokeLinecap="round" fill="none" />
      </Svg>
    </Animated.View>
  </View>;
});

/** A round glossy badge: a coloured gradient disc, a darker ring, a white inner rim, a small-caps label in the top of
 *  the ring and the value. TIME's ring depletes continuously (UI thread) and the badge pulses softly in the last 5 s. */
export function Badge({ testID, label, value, d, tone, frac, running, leftMs, limitMs, a11y }: { testID: string; label: string; value: string; d: number; tone: readonly [string, string, string]; a11y: string;
  frac?: boolean; running?: boolean; leftMs?: number; limitMs?: number }) {
  const p = useSharedValue(frac && limitMs ? (leftMs ?? 0) / limitMs : 1), pulse = useSharedValue(1);
  const left = useRef(leftMs ?? 0); left.current = leftMs ?? 0;
  const r = d / 2 - 4.5, C = 2 * Math.PI * r; // v5.1: a thicker coloured ring
  useEffect(() => {
    if (!frac || !limitMs) return;
    cancelAnimation(p);
    p.set(left.current / limitMs);
    if (running && left.current > 0) p.set(withTiming(0, { duration: left.current, easing: Easing.linear }));
  }, [frac, running, limitMs, p]);
  const last5 = !!frac && !!running && (leftMs ?? 0) <= 5000 && (leftMs ?? 0) > 0;
  useEffect(() => { cancelAnimation(pulse); pulse.set(last5 ? withRepeat(withSequence(withTiming(1.07, { duration: 420 }), withTiming(1, { duration: 420 })), -1) : withTiming(1, { duration: 150 })); }, [last5, pulse]);
  const ring = useAnimatedProps(() => ({ strokeDashoffset: C * (1 - p.get()) }));
  const st = useAnimatedStyle(() => ({ transform: [{ scale: pulse.get() }] }));
  return (
    <Animated.View testID={testID} accessible accessibilityLabel={a11y} style={[{ width: d, height: d }, styles.badgeShadow, { shadowColor: tone[2], shadowOpacity: 0.55, shadowRadius: 12, shadowOffset: { width: 0, height: 5 } }, st]}>
      <LinearGradient colors={[tone[0], tone[1]]} start={{ x: 0.2, y: 0 }} end={{ x: 0.8, y: 1 }} style={[StyleSheet.absoluteFill, { borderRadius: d / 2 }]} />
      <Svg width={d} height={d} style={StyleSheet.absoluteFill}>
        <Circle cx={d / 2} cy={d / 2} r={r} stroke={tone[2]} strokeWidth={6.5} fill="none" />
        <ACircle cx={d / 2} cy={d / 2} r={r} stroke={frac ? "#FFFFFF" : "rgba(255,255,255,0)"} strokeOpacity={0.95} strokeWidth={3.2} fill="none" strokeDasharray={`${C} ${C}`} strokeLinecap="round"
          animatedProps={ring} transform={`rotate(-90 ${d / 2} ${d / 2})`} />
        <Circle cx={d / 2} cy={d / 2} r={d / 2 - 0.8} stroke="#FFFFFF" strokeWidth={1.6} fill="none" />
        <Circle cx={d / 2} cy={d / 2} r={r - 4} stroke="rgba(255,255,255,0.55)" strokeWidth={1} fill="none" />
      </Svg>
      <View pointerEvents="none" style={[styles.badgeGloss, { width: d * 0.7, height: d * 0.44, left: d * 0.15, top: d * 0.07, borderTopLeftRadius: d, borderTopRightRadius: d, borderBottomLeftRadius: d * 0.5, borderBottomRightRadius: d * 0.5 }]}>
        <LinearGradient colors={GLOSS} style={StyleSheet.absoluteFill} />
      </View>
      <Text allowFontScaling={false} style={[styles.badgeLabel, { top: d * 0.16, fontSize: Math.max(8, d * 0.13) }]}>{label}</Text>
      <Text allowFontScaling={false} style={[styles.badgeValue, { fontSize: d * (value.length > 3 ? 0.27 : 0.33), marginTop: d * 0.1 }]}>{value}</Text>
    </Animated.View>
  );
}

/** The "+15s" bubble: rises from the board into the TIME badge and pops. */
export function PlusBubble({ k, reduce, at }: { k: number; reduce: boolean; at: { left: number; top: number } }) {
  const w = useWorld(), t = useSharedValue(1);
  useEffect(() => { if (k) { t.set(0); t.set(withTiming(1, { duration: reduce ? 600 : 1100, easing: Easing.out(Easing.cubic) })); } }, [k, t, reduce]);
  const st = useAnimatedStyle(() => ({ opacity: t.get() < 0.85 ? Math.min(1, t.get() * 6) : (1 - t.get()) / 0.15, transform: reduce ? [] : [{ translateY: 120 * (1 - t.get()) }, { scale: 0.7 + 0.4 * t.get() }] }));
  if (!k) return null;
  return <Animated.View testID="match-plus15" pointerEvents="none" style={[styles.plus, at, st]}>
    <LinearGradient colors={[w.time[0], w.time[1]]} style={[StyleSheet.absoluteFill, { borderRadius: 22 }]} />
    <Text allowFontScaling={false} style={styles.plusT}>+15s</Text>
  </Animated.View>;
}

/** White glass circle button (undo, help) or the glossy accent one (hint). */
export function RoundBtn({ testID, a11y, d, onPress, off, accent, children }: { testID: string; a11y: string; d: number; onPress: () => void; off?: boolean; accent?: boolean; children: React.ReactNode }) {
  const w = useWorld();
  return <Pressable testID={testID} accessibilityRole="button" accessibilityLabel={a11y} accessibilityState={{ disabled: !!off }} disabled={off} onPress={onPress} hitSlop={4}
    style={({ pressed }) => [styles.btn, accent ? null : styles.glassBtn, { width: d, height: d, borderRadius: d / 2, shadowColor: w.accent, shadowOffset: { width: 0, height: 4 }, shadowRadius: accent ? 12 : 10, shadowOpacity: accent ? 0.55 : 0.38, opacity: off ? 0.5 : 1, transform: [{ scale: pressed ? 0.94 : 1 }] }]}>
    {accent ? <LinearGradient colors={[w.accentHi, w.accent, w.accentLo]} locations={[0, 0.5, 1]} start={{ x: 0.2, y: 0 }} end={{ x: 0.8, y: 1 }} style={[StyleSheet.absoluteFill, { borderRadius: d / 2, borderWidth: 2.5, borderColor: "#FFFFFF" }]} /> : null}
    <View pointerEvents="none" style={[styles.btnGloss, { width: d * 0.66, height: d * 0.4, top: d * 0.08, borderTopLeftRadius: d, borderTopRightRadius: d, borderBottomLeftRadius: d * 0.45, borderBottomRightRadius: d * 0.45 }]}>
      <LinearGradient colors={accent ? GLOSS : GLOSS_W} style={StyleSheet.absoluteFill} />
    </View>
    <View>{children}</View>
  </Pressable>;
}

export const Icon = memo(function Icon({ name, size, color }: { name: "bulb" | "undo" | "move" | "check" | "trap" | "heart" | "clock" | "start"; size: number; color: string }) {
  const sw = 2;
  return <Svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round">
    {name === "bulb" ? <><Path d="M9 17h6M10 20.5h4M8.2 13.6A6 6 0 1 1 15.8 13.6c-.8.7-1.3 1.6-1.3 2.6V17h-5v-.8c0-1-.5-1.9-1.3-2.6z" /><Path d="M12 7.5v3l1.6 1.4" /></>
      : name === "undo" ? <><Path d="M4.5 9.5A8 8 0 1 1 5 15" /><Path d="M4 4.5v5h5" /></>
      : name === "move" ? <><Path d="M12 3l3 3h-6zM12 21l3-3h-6zM3 12l3-3v6zM21 12l-3-3v6z" fill={color} /><Circle cx={12} cy={12} r={2} /></>
      : name === "check" ? <Path d="M5 12.5l4.5 4.5L19 7.5" />
      : name === "trap" ? <><Path d="M12 3v18M4.2 7.5l15.6 9M4.2 16.5l15.6-9" /><Path d="M9.5 4.5L12 6l2.5-1.5M9.5 19.5L12 18l2.5 1.5" /></>
      : name === "heart" ? <Path d={HEART} />
      : name === "clock" ? <><Circle cx={12} cy={12} r={8.5} /><Path d="M12 7.5V12l3 2" /></>
      : <Path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.8-5.2 2.8 1-5.8-4.3-4.1 5.9-.9z" />}
  </Svg>;
});

const ICON: Record<Status["kind"], "move" | "check" | "trap" | "heart" | "clock" | "bulb" | "undo" | "start"> = { start: "start", moved: "move", matched: "check", trap: "trap", life: "heart", time: "clock", hint: "bulb", undo: "undo" };

/** Under the board: an icon in a white glass circle, the small-caps title and the level's one-line tip. */
export function StatusLine({ st, level, reduce }: { st: Status; level: number; reduce: boolean }) {
  const w = useWorld(), o = useSharedValue(1);
  useEffect(() => { if (st.key) { o.set(0.25); o.set(withSpring(1, { dampingRatio: 1, duration: reduce ? 200 : 320 })); } }, [st.key, o, reduce]);
  const a = useAnimatedStyle(() => ({ opacity: o.get(), transform: reduce ? [] : [{ translateY: (1 - o.get()) * 4 }] }));
  return <View testID="match-status" accessible accessibilityLiveRegion="polite" accessibilityLabel={`${STATUS[st.kind]}. ${tipFor(level)}`} style={styles.status}>
    <View style={[styles.statusIcon, styles.glassBtn]}><Icon name={ICON[st.kind]} size={20} color={w.accent} /></View>
    <Animated.View style={[styles.statusText, a]}>
      <Text testID="match-status-title" allowFontScaling={false} style={[styles.statusTitle, { color: w.accentText }]}>{STATUS[st.kind]}</Text>
      <Text testID="match-status-tip" numberOfLines={2} style={[styles.statusTip, { color: w.ink }]}>{tipFor(level)}</Text>
    </Animated.View>
  </View>;
}

const GLOSS = ["rgba(255,255,255,0.62)", "rgba(255,255,255,0.06)"] as const; // v5.1: the highlight cap on the upper half
const GLOSS_W = ["rgba(255,255,255,1)", "rgba(255,255,255,0)"] as const;

const styles = StyleSheet.create({
  heartBox: {},
  heartFill: { position: "absolute", left: 0, bottom: 0, overflow: "hidden" },
  heartSvg: { position: "absolute", left: 0, bottom: 0 },
  badgeShadow: { borderRadius: 999, alignItems: "center", justifyContent: "center" },
  badgeGloss: { position: "absolute", overflow: "hidden" },
  badgeLabel: { position: "absolute", fontFamily: fonts.bold, letterSpacing: 1, color: "rgba(255,235,248,0.95)" },
  badgeValue: { fontFamily: fonts.bold, color: "#FFFFFF", textShadowColor: "rgba(60,0,40,0.35)", textShadowRadius: 3, textShadowOffset: { width: 0, height: 1 }, fontVariant: ["tabular-nums"] },
  plus: { position: "absolute", width: 64, height: 44, borderRadius: 22, borderWidth: 2, borderColor: "rgba(255,255,255,0.95)", alignItems: "center", justifyContent: "center", zIndex: 5 },
  plusT: { fontFamily: fonts.bold, fontSize: 17, color: "#FFFFFF" },
  btn: { alignItems: "center", justifyContent: "center" },
  glassBtn: { backgroundColor: "rgba(255,255,255,0.94)", borderWidth: 2, borderColor: "#FFFFFF" },
  btnGloss: { position: "absolute", overflow: "hidden" },
  status: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 6, minHeight: 48 },
  statusIcon: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", shadowColor: "#000", shadowOpacity: 0.1, shadowRadius: 6, shadowOffset: { width: 0, height: 2 } },
  statusText: { flex: 1, gap: 2 },
  statusTitle: { fontFamily: fonts.bold, fontSize: 13, letterSpacing: 1.6 },
  statusTip: { fontFamily: fonts.medium, fontSize: 14.5, lineHeight: 19 },
});
