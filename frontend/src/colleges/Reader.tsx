// Phase 32: the full-screen, Stories-like section reader. Animated progress bars on top, the section's picture with its
// number and title, then its whole content (scrolls if long). Tap or swipe right / left for the next / previous section,
// swipe down (or X) to close. Auto-advance is off by default (the "Auto" chip). Unpublished sections are skipped.
// Motion (bar fill, drag follow, staggered entrances) only under useMoves; under Reduce Motion everything is still.
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { Linking, PanResponder, Pressable, ScrollView, StyleSheet, View } from "react-native";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withSpring, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale, RoundButton, tapFeedback } from "@/src/glass/Glass";
import { useMoves } from "@/src/kit/motion2";
import { Screen } from "@/src/layout/Screen";
import { fonts, radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { cachedCollege, SECTION_TITLE, SECTIONS, useCollege } from "./api";
import { SectionBody } from "./CollegePage";
import { Chip, Cover, CreditLine, Photo, Rise } from "./parts";

const AUTO_MS = 7000;

/** One progress bar: full when read, empty when ahead; the current one fills (quickly, or over AUTO_MS when auto). */
function Bar({ state, auto, testID }: { state: "done" | "now" | "next"; auto: boolean; testID: string }) {
  const { colors } = useTheme();
  const moves = useMoves();
  const v = useSharedValue(state === "done" ? 1 : 0);
  useEffect(() => {
    const to = state === "next" ? 0 : 1;
    if (!moves) { v.value = to; return; }
    if (state === "now") { v.value = 0; v.value = withTiming(1, { duration: auto ? AUTO_MS : 420, easing: auto ? Easing.linear : Easing.out(Easing.cubic) }); } else v.value = to;
  }, [state, auto, moves]); // eslint-disable-line react-hooks/exhaustive-deps
  const st = useAnimatedStyle(() => ({ transform: [{ scaleX: v.value }] }));
  return <View testID={testID} style={[styles.bar, { backgroundColor: colors.hairline }]}>
    <Animated.View style={[styles.barFill, { backgroundColor: colors.text, transformOrigin: "left" }, st]} />
  </View>;
}

export function Reader({ id, start }: { id: string; start?: string }) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const moves = useMoves();
  const { c } = useCollege(id);
  const col = c ?? cachedCollege(id);
  const list = SECTIONS.filter((s) => col?.sections[s]?.status === "published");
  const [i, setI] = useState(Math.max(0, list.indexOf(start as (typeof SECTIONS)[number])));
  const [auto, setAuto] = useState(false);
  const tx = useSharedValue(0);
  const ty = useSharedValue(0);
  const top = useRef(0); // the body's scroll offset: swipe down closes only from the top
  const go = (n: number) => { tapFeedback(); if (n < 0 || n >= list.length) router.back(); else setI(n); };
  const goRef = useRef(go);
  goRef.current = go;
  const swiped = useRef(0); // a swipe's own pointer-up must not also count as a tap
  const tap = (n: number) => { if (Date.now() - swiped.current > 350) go(n); };
  const iRef = useRef(i);
  iRef.current = i;
  const pan = useRef(PanResponder.create({
    onMoveShouldSetPanResponderCapture: (_, g) => (Math.abs(g.dx) > 18 && Math.abs(g.dx) > Math.abs(g.dy) * 1.6) || (g.dy > 18 && g.dy > Math.abs(g.dx) * 1.6 && top.current <= 0),
    onPanResponderMove: (_, g) => { if (Math.abs(g.dx) > Math.abs(g.dy)) tx.value = g.dx * 0.35; else ty.value = Math.max(0, g.dy); },
    onPanResponderTerminationRequest: () => false, // keep a started swipe (a remounted body would otherwise take it)
    onPanResponderGrant: () => { swiped.current = Date.now(); },
    onPanResponderRelease: (_, g) => {
      swiped.current = Date.now();
      const back = () => { tx.value = withSpring(0, { damping: 18, stiffness: 260 }); ty.value = withSpring(0, { damping: 18, stiffness: 260 }); };
      if (Math.abs(g.dx) > Math.abs(g.dy)) { if (g.dx < -60) goRef.current(iRef.current + 1); else if (g.dx > 60) goRef.current(iRef.current - 1); back(); }
      else if (g.dy > 100) { tapFeedback(); router.back(); } else back();
    },
    onPanResponderTerminate: () => { tx.value = 0; ty.value = 0; },
  })).current;
  const drag = useAnimatedStyle(() => (moves ? { transform: [{ translateX: tx.value }, { translateY: ty.value }], opacity: 1 - Math.min(0.4, ty.value / 600) } : {}));
  const last = list.length - 1;
  useEffect(() => {
    if (!auto) return;
    const t = setTimeout(() => { if (iRef.current >= last) setAuto(false); else setI(iRef.current + 1); }, AUTO_MS);
    return () => clearTimeout(t);
  }, [auto, i, last]);
  if (!col || !list.length) return <Screen opaque testID="reader" />;
  const name = list[Math.min(i, last)];
  const s = col.sections[name];
  const d = s.data ?? {};
  const no = String(SECTIONS.indexOf(name) + 1).padStart(2, "0");
  const extra: any[] = name === "cutoffs" ? (d.rows ?? []).slice(3, 40) : [];
  return <Screen opaque testID="reader">
    <View style={styles.clip}><Animated.View style={[{ flex: 1 }, drag]} {...pan.panHandlers} testID="reader-swipe">
      <View style={[styles.bars, { paddingTop: insets.top + space.sm }]}>
        {list.map((x, n) => <Bar key={x} testID={`reader-bar-${x}`} state={n < i ? "done" : n === i ? "now" : "next"} auto={auto} />)}
      </View>
      <View style={styles.top}>
        <T variant="label" tone="secondary" testID="reader-title" style={{ flex: 1 }}>{col.short}</T>
        <Chip testID="reader-auto" label="Auto" icon="repeat" on={auto} onPress={() => setAuto(!auto)} />
        <RoundButton icon="close" size={36} testID="reader-close" accessibilityLabel="Close" onPress={() => router.back()} />
      </View>
      <View style={styles.photo}>
        {s.picture ? <Photo pic={s.picture} size="full" style={StyleSheet.absoluteFill} testID="reader-photo" />
          : <Cover c={{ ...col, hero: null, hero_thumb: undefined }} mono={44} style={StyleSheet.absoluteFill} testID="reader-photo" />}
        <LinearGradient colors={["rgba(6,10,28,0)", "rgba(6,10,28,0.72)"]} style={styles.scrim} />
        <Rise key={`t-${name}`} style={styles.photoText}>
          <T style={styles.no}>{no}</T>
          <T style={styles.title} testID="reader-section-title">{SECTION_TITLE[name]}</T>
        </Rise>
        <Pressable testID="reader-prev" accessibilityLabel="Previous section" onPress={() => tap(i - 1)} style={[styles.tap, { left: 0, width: "35%" }]} />
        <Pressable testID="reader-next" accessibilityLabel="Next section" onPress={() => tap(i + 1)} style={[styles.tap, { right: 0, width: "65%" }]} />
      </View>
      <ScrollView key={name} contentContainerStyle={{ paddingBottom: insets.bottom + space.xl }} testID="reader-body" scrollEventThrottle={32}
        onScroll={(e) => { top.current = e.nativeEvent.contentOffset.y; }}>
        <View style={styles.credit}><CreditLine pic={s.picture} testID="reader-credit" /></View>
        <Rise i={1}><SectionBody name={name} d={d} /></Rise>
        <Rise i={2} style={styles.foot}>
          {extra.length ? <View style={{ gap: 6 }}>{extra.map((r, n) => <View key={n} style={[styles.cut, { borderBottomColor: colors.hairline }]}>
            <T variant="callout" tone="secondary" style={{ flex: 1 }}>{r.exam} · {r.branch}</T>
            <T variant="label">{String(r.closing_rank ?? r.closing_score)}</T><T variant="caption" tone="tertiary">{r.category}</T>
          </View>)}</View> : null}
          {(d.sources ?? []).map((u: string) => <PressScale key={u} onPress={() => Linking.openURL(u)}><T variant="caption" tone="tertiary">Source: {u}</T></PressScale>)}
          <T variant="caption" tone="tertiary" testID="reader-count">{i + 1} / {list.length} · Numbers are previous-year / estimates, guarantee nahi.</T>
        </Rise>
      </ScrollView>
    </Animated.View></View>
  </Screen>;
}

const styles = StyleSheet.create({
  clip: { flex: 1, overflow: "hidden", userSelect: "none" }, // no page scroll from the drag follow; no text-drag (web dragstart ends a swipe)
  bars: { flexDirection: "row", gap: 4, paddingHorizontal: space.lg },
  bar: { flex: 1, height: 3, borderRadius: radius.pill, overflow: "hidden" },
  barFill: { position: "absolute", top: 0, bottom: 0, left: 0, right: 0, borderRadius: radius.pill },
  top: { flexDirection: "row", alignItems: "center", gap: space.sm, paddingHorizontal: space.lg, paddingVertical: space.sm },
  photo: { height: 300, marginHorizontal: space.lg, borderRadius: radius.xl, overflow: "hidden", justifyContent: "flex-end" },
  scrim: { position: "absolute", left: 0, right: 0, bottom: 0, height: 140 },
  photoText: { padding: space.lg, gap: 2 },
  no: { fontFamily: fonts.regular, fontSize: 13, lineHeight: 16, letterSpacing: 2.4, color: "rgba(255,255,255,0.85)" }, // on the photo scrim
  title: { fontFamily: fonts.bold, fontSize: 30, lineHeight: 34, letterSpacing: -1, color: "#FFFFFF" },
  tap: { position: "absolute", top: 0, bottom: 0 }, // Stories-like: left third back, the rest forward; covers the whole photo
  credit: { paddingHorizontal: space.lg },
  foot: { padding: space.lg, gap: space.sm },
  cut: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 36, borderBottomWidth: StyleSheet.hairlineWidth },
});
