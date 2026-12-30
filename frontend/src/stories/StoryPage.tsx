// Phase 34b: one story (reference: frontend/src/stories/StoryPage.tsx): its bars, its name and the slide in front.
// Its bar fills while it is the story in front, its slides are on the phone and no finger is down; a full bar moves on
// by itself. From the partner book (Part 9, JEELIVE's rules for a fixed-content story): a formula or fact is read in
// 7 seconds and a concept in 9; one bar per slide of the chapter in front, 20 at a time, with "Chapter · 37/200" under
// the name; it opens at the ring's first unread slide; a slide counts as read once it has been in front for 2 seconds
// (holding it is reading it).
import { GlassError } from "@/src/kit/WaterKit";
import { LinearGradient } from "@/src/kit/Gradient";
import React, { forwardRef, useCallback, useEffect, useImperativeHandle, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, ReduceMotion, runOnJS, useAnimatedStyle, useSharedValue, withTiming, type SharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import type { StoryItem } from "@/src/home/homeConfig";
import { Icon } from "@/src/icons/Icon";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { chapterOf, firstUnread, SUBJECT_ICON, loadDoc, markRead, prefetchFormulas, ringDoc, useStoriesTick, type Slide } from "./api";
import { Glow } from "./Glow";
import { SlideCard } from "./SlideCard";

export const SLIDE_MS: Record<Slide["kind"], number> = { formula: 7000, fact: 7000, concept: 9000 };
export const READ_MS = 2000;
const BARS = 20;
export type PageControls = { step: (dir: 1 | -1) => void; jump: (to: number) => void };
export type Shown = { slide: Slide; next: number | null } | null; // next: the first slide of the next chapter
// Phase 138: `goto` = open this slide (a chapter picked in the chooser or the strip; n changes per pick); `extraTop` = the
// viewer's tab row + chapter strip under the name
type Props = { story: StoryItem; active: boolean; held: boolean; chrome: SharedValue<number>; onLeave: (dir: 1 | -1) => void; onSlide: (s: Shown) => void;
  goto?: { id: string; n: number }; extraTop?: number };

export const StoryPage = forwardRef<PageControls, Props>(function StoryPage({ story, active, held, chrome, onLeave, onSlide, goto, extraTop = 0 }, ref) {
  const insets = useSafeAreaInsets();
  const { colors, scheme } = useTheme();
  const look = scheme === "dark" ? "navy" : "light";
  useStoriesTick();
  const doc = ringDoc(story.id);
  const [failed, setFailed] = useState(false), [tick, setTick] = useState(0); // Phase 109 (REQ-10902): no slides came - error + Retry
  useEffect(() => { setFailed(false); void loadDoc(story.id).then((d) => { if (!d) setFailed(true); prefetchFormulas(d, look); }).catch(() => setFailed(true)); }, [story.id, look, tick]);
  const slides = doc?.slides ?? [];
  const ready = slides.length > 0;
  // Where it opens: its first unread slide, decided once, when its slides are first on the phone.
  const [at, setAt] = useState<number | null>(() => (doc ? firstUnread(doc) : null));
  if (at === null && doc) setAt(firstUnread(doc));
  const i = Math.min(at ?? 0, Math.max(0, slides.length - 1));
  const slide = slides[i] ?? null;
  const ch = chapterOf(slides, i);
  const prog = useSharedValue(0);
  const step = useCallback((dir: 1 | -1) => {
    if (!slides.length) return; // Phase 109 (iteration_94): nothing loaded yet / error card - a tap (e.g. on Retry) must not close the story
    if (dir === 1 ? i >= slides.length - 1 : i === 0) { onLeave(dir); return; }
    prog.value = 0;
    setAt(i + dir);
  }, [i, slides.length, onLeave, prog]);
  const jump = useCallback((to: number) => { prog.value = 0; setAt(Math.max(0, Math.min(slides.length - 1, to))); }, [slides.length, prog]);
  useImperativeHandle(ref, () => ({ step, jump }), [step, jump]);
  const gotoN = goto?.n, gotoId = goto?.id;
  useEffect(() => { // Phase 138: once the slides are on the phone, the picked chapter's slide (an unknown id changes nothing)
    if (!gotoId || !slides.length) return;
    const j = slides.findIndex((x) => x.id === gotoId);
    if (j >= 0) { prog.value = 0; setAt(j); }
  }, [gotoN, gotoId, slides, prog]);
  // Back in front: its slide starts again from the beginning.
  useEffect(() => { if (active) prog.value = 0; }, [active, prog]);
  const slideId = slide?.id ?? "";
  const ms = slide ? SLIDE_MS[slide.kind] : SLIDE_MS.formula;
  useEffect(() => {
    if (!active || !slideId) return;
    const t = setTimeout(() => markRead(story.id, slideId), READ_MS);
    return () => clearTimeout(t);
  }, [active, slideId, story.id]);
  useEffect(() => {
    if (!active || held || !ready || !slideId) { cancelAnimation(prog); return; }
    const left = Math.max(0, 1 - prog.value);
    // The bar is the slide's reading time, not a flourish: under Reduce Motion it still takes its full time.
    prog.value = withTiming(1, { duration: left * ms, easing: Easing.linear, reduceMotion: ReduceMotion.Never }, (done) => { if (done) runOnJS(step)(1); });
    return () => cancelAnimation(prog);
  }, [active, held, ready, slideId, ms, step, prog]);
  useEffect(() => { if (active) onSlide(ready && slide ? { slide, next: ch.next } : null); }, [active, ready, slide, ch.next, onSlide]);
  const chromeStyle = useAnimatedStyle(() => ({ opacity: chrome.value }));
  const world = [colors.bgTop, colors.bgMid, colors.bgBottom] as const;
  const w0 = ch.start + Math.floor((i - ch.start) / BARS) * BARS, w1 = Math.min(ch.end, w0 + BARS);
  const bars = ready ? slides.slice(w0, w1).map((s, k) => ({ id: s.id, part: w0 + k < i ? 1 : w0 + k > i ? 0 : -1 })) : [{ id: "wait", part: -1 }];

  return (
    <View testID={`story-page-${story.id}`} style={[styles.fill, { backgroundColor: colors.surface }]}>
      <LinearGradient colors={world} style={StyleSheet.absoluteFill} start={{ x: 0.2, y: 0 }} end={{ x: 0.8, y: 1 }} />
      <Glow colors={[colors.orbA, colors.orbB]} id={story.id} rest={!active} />
      <Animated.View style={[styles.chrome, { paddingTop: insets.top + space.sm }, chromeStyle]} pointerEvents="none">
        <View testID="story-bars" style={styles.bars}>
          {bars.map((b, k) => <Bar key={b.id} testID={`story-bar-${k}`} part={b.part} prog={prog} track={colors.hairline} fill={colors.onSurface} />)}
        </View>
        <View style={styles.head}>
          <View style={[styles.mini, { borderColor: colors.rimBright, backgroundColor: colors.glassTop }]}>
            <Icon name={SUBJECT_ICON[story.subject]} size={16} color={colors.iconMuted} />
          </View>
          <View style={styles.names}>
            <T testID="story-name" variant="label" numberOfLines={1} style={{ color: colors.onSurface }}>{`${story.subject} · Class ${story.cls}`}</T>
            {ready && slide ? <T testID="story-place" variant="caption" numberOfLines={1} style={{ color: colors.muted }}>{`${slide.chapter} · ${i - ch.start + 1}/${ch.end - ch.start}`}</T> : null}
          </View>
        </View>
      </Animated.View>
      {ready && slide ? <SlideCard testID="story-slide" slide={slide} look={look} subject={story.subject} front={active} extraTop={extraTop} /> : failed ? (
        <View style={styles.failWrap}><GlassError testID="story-error" textTestID="story-offline" text="Internet nahi mil raha. Net check karke Retry dabao." retry={{ label: "Retry", testID: "story-retry", onPress: () => setTick((t) => t + 1) }} /></View>
      ) : <Waiting />}
    </View>
  );
});

/** part: 1 = seen, 0 = still to come, -1 = the one in front (fills with prog). */
export const Bar = React.memo(function Bar({ part, prog, testID, track, fill }: { part: number; prog: SharedValue<number>; testID: string; track: string; fill: string }) {
  const style = useAnimatedStyle(() => ({ transform: [{ scaleX: part === -1 ? prog.value : part }] }));
  return <View testID={testID} style={[styles.track, { backgroundColor: track }]}><Animated.View style={[styles.fillBar, { backgroundColor: fill }, style]} /></View>;
});

function Waiting() {
  const { colors } = useTheme();
  return (
    <View testID="story-waiting" style={styles.waiting}>
      <View style={[styles.waitDisc, { backgroundColor: colors.glassTop }]} />
      <View style={[styles.waitLine, { width: 180, backgroundColor: colors.glassTop }]} />
      <View style={[styles.waitLine, { width: 120, backgroundColor: colors.glassTop }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  failWrap: { flex: 1, justifyContent: "center", paddingHorizontal: 24 },
  fill: { flex: 1, overflow: "hidden" },
  chrome: { paddingHorizontal: space.md, gap: space.md },
  bars: { flexDirection: "row", gap: space.xs },
  track: { flex: 1, height: 3, borderRadius: 2, overflow: "hidden" },
  fillBar: { position: "absolute", left: 0, top: 0, right: 0, bottom: 0, transformOrigin: "0% 50%" },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44, paddingRight: 56 },
  mini: { width: 32, height: 32, borderRadius: 16, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  names: { flexShrink: 1 },
  waiting: { flex: 1, alignItems: "center", justifyContent: "center", gap: space.md },
  waitDisc: { width: 120, height: 120, borderRadius: 60, marginBottom: space.lg },
  waitLine: { height: 14, borderRadius: radius.sm },
});
