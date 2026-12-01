// BITSAT on the Score 200 page (the owner, 2 Dec 2026): a big folder card like WingFire's and Bloodline's, in navy
// and electric cyan ("Neeli Bijli"), with its own living mark: a rocket arrow streaks in on a flame trail, strikes
// the heart of the "Bijli Core" (a glowing energy orb in two orbits, sparks round it), the core jolts, its glow
// flares and cyan rings ripple out. "— Beyond JEE" on its tab. It opens BITSAT's own page
// (/exam/bitsat), as the tab did, and is gone with BITSAT when the owner hides it on the website. With reduced motion
// (or a covered screen) the arrow simply stands in the core.
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import Animated, { css } from "react-native-reanimated";
import Svg, { Circle, Defs, Ellipse, G, LinearGradient as SvgGradient, Path, RadialGradient, Stop } from "react-native-svg";
import { Glyph } from "@/src/components/Glyph";
import { Press, T } from "@/src/components/ui";
import { useStill } from "@/src/motion";
import { colors } from "@/src/theme";
import { useExam } from "@/src/api/examCatalog";
import { Folder } from "./art";
import { Look } from "./tracks";

const SLUG = "bitsat";
const H = 216, TAB = 32;
const ROYAL: Look = {
  night: colors.custom_btNight, deep: colors.custom_btDeep, mid: colors.custom_btMid, bright: colors.custom_btBright, gold: colors.custom_btAccent,
  light: colors.custom_btLight, glow: colors.custom_btBright, line: colors.custom_btLine, action: colors.custom_btAccent, onAction: colors.custom_btInk,
};

// One strike every 3.2 s: flight (0–40 %), hit, the arrow stands, then fades and comes again.
const LOOP = 3200;
const AIM = "-25deg";
const FLY = css.keyframes({
  "0%": { opacity: 0, transform: [{ translateX: -150 }, { translateY: 70 }, { rotate: AIM }] },
  "6%": { opacity: 1, transform: [{ translateX: -140 }, { translateY: 65 }, { rotate: AIM }] },
  "40%": { opacity: 1, transform: [{ translateX: 0 }, { translateY: 0 }, { rotate: AIM }] },
  "86%": { opacity: 1, transform: [{ translateX: 0 }, { translateY: 0 }, { rotate: AIM }] },
  "100%": { opacity: 0, transform: [{ translateX: 0 }, { translateY: 0 }, { rotate: AIM }] },
});
const WOBBLE = css.keyframes({ "0%": { transform: [{ rotate: "0deg" }] }, "40%": { transform: [{ rotate: "0deg" }] }, "45%": { transform: [{ rotate: "-6deg" }] },
  "50%": { transform: [{ rotate: "4deg" }] }, "55%": { transform: [{ rotate: "-2deg" }] }, "60%": { transform: [{ rotate: "0deg" }] }, "100%": { transform: [{ rotate: "0deg" }] } });
const TRAIL = css.keyframes({ "0%": { opacity: 0 }, "6%": { opacity: 1 }, "38%": { opacity: 1 }, "43%": { opacity: 0 }, "100%": { opacity: 0 } });
const JOLT = css.keyframes({ "0%": { transform: [{ scale: 1 }] }, "39%": { transform: [{ scale: 1 }] }, "43%": { transform: [{ scale: 1.07 }] },
  "49%": { transform: [{ scale: 0.97 }] }, "55%": { transform: [{ scale: 1 }] }, "100%": { transform: [{ scale: 1 }] } });
const RIPPLE = css.keyframes({ "0%": { opacity: 0, transform: [{ scale: 1 }] }, "39%": { opacity: 0, transform: [{ scale: 1 }] },
  "41%": { opacity: 0.75, transform: [{ scale: 1 }] }, "78%": { opacity: 0, transform: [{ scale: 1.9 }] }, "100%": { opacity: 0, transform: [{ scale: 1.9 }] } });
// The core's glow and sparks flare as the arrow strikes, then settle.
const FLARE = css.keyframes({ "0%": { opacity: 0.6 }, "39%": { opacity: 0.6 }, "42%": { opacity: 1 }, "70%": { opacity: 0.6 }, "100%": { opacity: 0.6 } });
const loop = (name: any, delay = 0) => ({ animationName: name, animationDuration: LOOP, animationDelay: delay, animationIterationCount: "infinite" as const, animationTimingFunction: "ease-in-out" as const });

const R = 44, ARROW_W = 160, ARROW_H = 24, TX = 0.78;

/** The rocket's flame trail behind the arrow, on the same 160 × 24 box; it burns only in flight. */
function Trail() {
  return <Svg width={ARROW_W} height={ARROW_H} viewBox={`0 0 ${ARROW_W} ${ARROW_H}`}>
    <Defs><SvgGradient id="btTrail" x1="0" y1="0" x2="1" y2="0">
      <Stop offset="0" stopColor={colors.custom_btFlame} stopOpacity={0} /><Stop offset="0.6" stopColor={colors.custom_btFlame} stopOpacity={0.85} />
      <Stop offset="1" stopColor={colors.custom_s2Shine} stopOpacity={0.95} />
    </SvgGradient></Defs>
    <Path d="M0 12 Q40 6 74 9 L74 15 Q40 18 0 12 Z" fill="url(#btTrail)" />
  </Svg>;
}

/** The arrow on a 160 × 24 box, its tip at the right middle: fletching, shaft, head. It stays in the core after the hit. */
function Arrow() {
  return <Svg width={ARROW_W} height={ARROW_H} viewBox={`0 0 ${ARROW_W} ${ARROW_H}`}>
    <Path d="M72 12 L84 4 L90 4 L82 12 L90 20 L84 20 Z" fill={colors.custom_btBright} />
    <Path d="M80 10.6 L146 10.6 L146 13.4 L80 13.4 Z" fill={colors.custom_btLight} />
    <Path d="M144 5 L160 12 L144 19 Z" fill={colors.custom_btAccent} />
  </Svg>;
}

const tilt = (deg: number) => `translate(${R} ${R}) rotate(${deg}) translate(${-R} ${-R})`;

/** The Bijli Core's glow and sparks, on the 88 × 88 box: a soft cyan halo, three white crackles, three motes. */
function CoreGlow() {
  return <Svg width={R * 2} height={R * 2}>
    <Defs><RadialGradient id="btHalo" cx="50%" cy="50%" r="50%">
      <Stop offset="0" stopColor={colors.custom_btBright} stopOpacity={0.75} /><Stop offset="0.55" stopColor={colors.custom_btBright} stopOpacity={0.18} />
      <Stop offset="1" stopColor={colors.custom_btBright} stopOpacity={0} />
    </RadialGradient></Defs>
    <Circle cx={R} cy={R} r={R} fill="url(#btHalo)" />
    <G fill="none" stroke={colors.custom_s2Shine} strokeWidth={1.6} strokeLinecap="round" strokeLinejoin="round">
      <Path d="M12 12 L18 19 L15 21 L21 28" /><Path d="M78 64 L72 58 L75 56 L68 50" /><Path d="M77 13 L72 20 L75 21 L70 28" />
    </G>
    <Circle cx={10} cy={62} r={1.8} fill={colors.custom_btAccent} /><Circle cx={82} cy={38} r={1.5} fill={colors.custom_btLight} />
    <Circle cx={60} cy={82} r={1.4} fill={colors.custom_btAccent} />
  </Svg>;
}

/** The Bijli Core itself: a glowing orb, lit from the top left, between a back orbit and a front one. */
function Core() {
  return <Svg width={R * 2} height={R * 2}>
    <Defs><RadialGradient id="btCore" cx="42%" cy="38%" r="62%">
      <Stop offset="0" stopColor={colors.custom_s2Shine} /><Stop offset="0.3" stopColor={colors.custom_btLight} />
      <Stop offset="0.7" stopColor={colors.custom_btBright} /><Stop offset="1" stopColor={colors.custom_btMid} />
    </RadialGradient></Defs>
    <G transform={tilt(-24)}><Ellipse cx={R} cy={R} rx={40} ry={12} fill="none" stroke={colors.custom_btAccent} strokeWidth={1.6} strokeOpacity={0.85} /></G>
    <Circle cx={R} cy={R} r={21} fill="url(#btCore)" />
    <G transform={tilt(38)}><Ellipse cx={R} cy={R} rx={36} ry={10} fill="none" stroke={colors.custom_btLight} strokeWidth={1.2} strokeOpacity={0.75} /></G>
  </Svg>;
}

function Strike({ w }: { w: number }) {
  const cx = Math.round(w * TX), cy = 70;
  return <View pointerEvents="none" style={styles.art}>
    {/* A blue-to-cyan silk fold across the lower right, like the silk on the other two cards. */}
    <Svg width={w} height={H - TAB} style={StyleSheet.absoluteFill}>
      <Defs><SvgGradient id="btFold" x1="0" y1="1" x2="1" y2="0">
        <Stop offset="0" stopColor={colors.custom_btMid} stopOpacity={0} /><Stop offset="0.55" stopColor={colors.custom_btBright} stopOpacity={0.7} />
        <Stop offset="1" stopColor={colors.custom_btAccent} stopOpacity={0.85} />
      </SvgGradient></Defs>
      <Path d={`M ${w * 0.3} ${H - TAB} C ${w * 0.52} ${(H - TAB) * 0.55} ${w * 0.72} ${(H - TAB) * 1.05} ${w} ${(H - TAB) * 0.4} L ${w} ${H - TAB} Z`} fill="url(#btFold)" opacity={0.5} />
      <Path d={`M ${w * 0.55} ${H - TAB} C ${w * 0.7} ${(H - TAB) * 0.78} ${w * 0.84} ${(H - TAB) * 0.92} ${w} ${(H - TAB) * 0.7} L ${w} ${H - TAB} Z`} fill={colors.custom_btDeep} opacity={0.55} />
    </Svg>
    <StrikeMark cx={cx} cy={cy} id="s200-bitsat" />
  </View>;
}

/** The living mark alone, its core's heart on (cx, cy) of the parent: ripples, the core's glow, the core, the arrow
 *  (the card, and BITSAT's own page, src/score200/BitsatHub.tsx). `id` names the core and the arrow for tests. */
export function StrikeMark({ cx, cy, id }: { cx: number; cy: number; id: string }) {
  const still = useStill();
  return <>
    {still ? null : [0, 260].map(d => <Animated.View key={d} style={[styles.ripple, { left: cx - R, top: cy - R }, loop(RIPPLE, d)]} />)}
    <Animated.View style={[styles.target, { left: cx - R, top: cy - R }, still ? null : loop(FLARE)]}><CoreGlow /></Animated.View>
    <Animated.View testID={`${id}-target`} style={[styles.target, { left: cx - R, top: cy - R }, still ? null : loop(JOLT)]}>
      <Core />
    </Animated.View>
    {/* The arrow's box puts its tip on the core's heart; it turns about that tip. */}
    <Animated.View testID={`${id}-arrow`} style={[styles.arrow, { left: cx - ARROW_W, top: cy - ARROW_H / 2 }, still ? styles.aimed : loop(FLY)]}>
      <Animated.View style={[styles.tipTurn, still ? null : loop(WOBBLE)]}>
        {still ? null : <Animated.View style={[StyleSheet.absoluteFill, loop(TRAIL)]}><Trail /></Animated.View>}
        <Arrow />
      </Animated.View>
    </Animated.View>
  </>;
}

function Chip({ label, testID }: { label: string; testID?: string }) {
  return <View style={styles.chip}><T testID={testID} w="bold" size={11.5} color={colors.custom_s2Ink} numberOfLines={1}>{label}</T></View>;
}

export function BitsatCard() {
  const router = useRouter();
  const { exam, sections } = useExam(SLUG);
  const [w, setW] = useState(0);
  if (!exam || exam.shown === false) return null;
  const name = exam.name || "BITSAT";
  const tests = sections.reduce((n, s) => n + (s.live_count || 0), 0);
  const subjects = exam.subjects?.length || 0;
  const tabW = Math.min(176, Math.round(w * 0.47));
  return <Press testID="s200-bitsat" onPress={() => router.push(`/exam/${SLUG}` as any)} scaleTo={0.985}
    accessibilityLabel={`${name}. Beyond JEE. Full syllabus test series, PYQs and chapter-wise${tests ? `, ${tests} tests` : ""}.`}>
    <View style={styles.card} onLayout={e => setW(Math.round(e.nativeEvent.layout.width))}>
      {w ? <><Folder w={w} h={H} look={ROYAL} tab={TAB} tabW={tabW} id="card-bitsat" /><Strike w={w} /></> : null}
      <View pointerEvents="none" style={[styles.tab, { width: tabW || 150 }]}>
        <T testID="s200-bitsat-tag" w="bold" size={12.5} color={colors.custom_btAccent} style={styles.tabWord} numberOfLines={1}>— Beyond JEE</T>
      </View>
      <View pointerEvents="none" style={styles.body}>
        <T w="bold" size={10} color={colors.custom_s2Muted} style={styles.caps}>{name.toUpperCase()} · ALL-IN-ONE</T>
        <T testID="s200-bitsat-title" w="regular" size={40} color={colors.custom_s2Ink} style={styles.title} numberOfLines={1} adjustsFontSizeToFit>{name}.</T>
        {/* Two lines, wrapped before the target and the standing arrow, never under them. */}
        <T testID="s200-bitsat-line" w="semibold" size={13} color={colors.custom_btAccent} numberOfLines={2}
          style={w ? { maxWidth: Math.round(w * TX) - R - 30 } : null}>Full syllabus test series /{"\n"}PYQs / Chapter-wise</T>
      </View>
      <View pointerEvents="none" style={styles.foot}>
        <View style={styles.chips}>
          {tests ? <Chip testID="s200-bitsat-tests" label={`${tests} tests`} /> : null}
          {subjects ? <Chip label={`${subjects} subjects`} /> : null}
        </View>
        <View style={styles.go}><Glyph name="arrow-right" size={20} color={colors.custom_btInk} stroke={2} /></View>
      </View>
    </View>
  </Press>;
}

const styles = StyleSheet.create({
  card: { height: H },
  art: { position: "absolute", top: TAB, left: 0, right: 0, bottom: 0, overflow: "hidden", borderBottomRightRadius: 22 },
  target: { position: "absolute", width: R * 2, height: R * 2 },
  ripple: { position: "absolute", width: R * 2, height: R * 2, borderRadius: R, borderWidth: 2, borderColor: colors.custom_btAccent, opacity: 0 },
  arrow: { position: "absolute", width: ARROW_W, height: ARROW_H, transformOrigin: "100% 50%" },
  aimed: { transform: [{ rotate: AIM }] },
  tipTurn: { width: ARROW_W, height: ARROW_H, transformOrigin: "100% 50%" },
  tab: { position: "absolute", top: 0, right: 0, height: TAB, alignItems: "center", justifyContent: "center", paddingLeft: 14 },
  tabWord: { letterSpacing: 0.3 },
  body: { position: "absolute", top: TAB + 16, left: 22, right: 22, gap: 2 },
  caps: { letterSpacing: 2 },
  title: { letterSpacing: -1.2, lineHeight: 48 },
  foot: { position: "absolute", left: 22, right: 16, bottom: 16, flexDirection: "row", alignItems: "flex-end", justifyContent: "space-between", gap: 10 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 6, flex: 1, paddingLeft: 10 },
  chip: { paddingHorizontal: 10, paddingVertical: 5, borderRadius: 999, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine },
  go: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_btAccent },
});
