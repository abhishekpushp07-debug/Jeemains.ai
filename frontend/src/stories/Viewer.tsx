// Phase 34b: JEELIVE's Stories viewer, ported (reference: frontend/src/stories/Viewer.tsx). Full screen over Home:
// the stories of Home's row (rings with content) side by side on a cube; tap the right 70% for the next slide and the
// left 30% for the one before, hold to pause (the bars, name and buttons fade), swipe sideways to turn to the next /
// previous story, swipe down to close, swipe up = the top button; laptop keys on the web. Reduce Motion: the stories
// slide flat instead of turning on the cube. Same springs and timings as the reference. The two buttons are the
// partner book's for a fixed-content story (9.3): "Is chapter ka Rapid Fire" (a Solo Sprint on the slide's chapter)
// and "Agla chapter" (the first slide of the next chapter; not in the last one). Not ported (JEELIVE's live stories
// only): the 12-hour editions and the tap counter.
import React, { useCallback, useEffect, useRef, useState } from "react";
import { Platform, StyleSheet, useWindowDimensions, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { Easing, Extrapolation, interpolate, runOnJS, useAnimatedStyle, useSharedValue, withSpring, withTiming, type SharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import type { StoryItem } from "@/src/home/homeConfig";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import type { Slide } from "./api";
import { StoryPage, type PageControls, type Shown } from "./StoryPage";
import { slideExtras } from "./SlideCard";
import { useInviteBusy } from "@/src/account/invite/Invite";
import { useRouter } from "expo-router";
import { ChooserSheet } from "@/src/kit/ChapterChooser";
import type { MatchSubjectId, Syllabus } from "@/src/match/ui/setup/subjects";
import { ChapterStrip, TOP_ROWS, ViewerTabs } from "./ChapterStrip";
import { examOfRing, type Place, StoryChooser, subjectOfRing } from "./chooser";

export const SPRING = { damping: 20, stiffness: 180, mass: 0.8 };
const noop = () => {};
export const BACKDROP = "#000000"; // behind the sheet while it is pulled down: black in every theme, as in the reference

export function Viewer({ stories, start, onClose, onRapid, initial, syl, onOutside }: { stories: StoryItem[]; start: number; onClose: () => void; onRapid: (s: Slide) => void;
  initial?: Place | null; syl?: Syllabus | null; onOutside?: (p: Place) => void }) {
  useInviteBusy(true); // Phase 37b: never mid-story; an invitation raised now waits for the close
  const { width: W, height: H } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const still = useMotion().reduceMotion;
  const n = stories.length;
  const [index, setIndex] = useState(() => Math.min(Math.max(0, start), Math.max(0, n - 1)));
  const [touch, setTouch] = useState(false), [holding, setHolding] = useState(false);
  // Phase 138 (REQ-13807..13810): the "Chapter" tab's sheet, the strip's subject, and the slide each ring opens at next
  const [chooser, setChooser] = useState(false);
  const [goto, setGoto] = useState<Record<string, { id: string; n: number }>>(() => (initial ? { [initial.ring]: { id: initial.at, n: 1 } } : {}));
  // Phase 141 (REQ-14103): the card's secondary extras (a second tag, the note) open behind "…"; open = the slide holds
  const [more, setMore] = useState(false);
  const held = touch || holding || chooser || more;
  const [shown, setShown] = useState<Shown>(null);
  const slide = shown?.slide ?? null;
  const slideKey = slide?.id ?? "";
  useEffect(() => { setMore(false); }, [slideKey]);
  const x = useSharedValue(index), at = useSharedValue(index), dy = useSharedValue(0), axis = useSharedValue(0);
  const chrome = useSharedValue(1), enter = useSharedValue(0);
  const page = useRef<PageControls | null>(null);
  const story = stories[index];
  const exam = examOfRing(story?.id ?? stories[0]?.id ?? "jee");
  const [stripSubj, setStripSubj] = useState<MatchSubjectId>(() => subjectOfRing(story?.id ?? ""));
  useEffect(() => { if (story) setStripSubj(subjectOfRing(story.id)); }, [story]);

  useEffect(() => { enter.value = withTiming(1, { duration: 250, easing: Easing.out(Easing.poly(4)) }); }, [enter]);
  useEffect(() => { at.value = index; }, [index, at]);

  const go = useCallback((to: number) => {
    if (to >= n) { onClose(); return; }
    const target = Math.max(0, to);
    if (target !== index) { setShown(null); setIndex(target); tapFeedback(); }
    x.value = withSpring(target, SPRING);
  }, [n, index, onClose, x]);
  const leave = useCallback((dir: 1 | -1) => go(index + dir), [go, index]);
  const router = useRouter();
  const act = useCallback(() => { if (slide) onRapid(slide); }, [slide, onRapid]);
  const nextChapter = useCallback(() => { if (shown?.next != null) page.current?.jump(shown.next); }, [shown]);
  // Phase 66 (REQ-6605): the Wit Card behind the slide, in its chapter's Stories at that card (a retired id opens its keeper)
  const openCard = useCallback(() => {
    if (!slide?.card_id) return;
    router.push({ pathname: "/chapter-stories/[id]", params: { id: slide.card_chapter || slide.chapter_id || "", card: slide.card_id } });
  }, [slide, router]);
  // a chapter picked in the sheet or the strip: its ring in front at once (no turn across the rings between), at its slide
  const place = useCallback((p: Place) => {
    const k = stories.findIndex((s) => s.id === p.ring);
    setChooser(false);
    if (k < 0) { onOutside?.(p); return; } // a ring this viewer wasn't opened with: the screen reopens the viewer on it
    setGoto((g) => ({ ...g, [p.ring]: { id: p.at, n: (g[p.ring]?.n ?? 0) + 1 } }));
    if (k !== index) { setShown(null); setIndex(k); tapFeedback(); }
    x.value = k;
  }, [stories, index, x, onOutside]);
  const current = slide ? slide.chapter_id ?? slide.chapter : undefined;
  const stepAt = useCallback((px: number) => { page.current?.step(px < W * 0.3 ? -1 : 1); }, [W]);

  const pan = Gesture.Pan()
    .onBegin(() => { runOnJS(setTouch)(true); })
    .onUpdate((e) => {
      if (axis.value === 0) {
        if (Math.abs(e.translationX) < 10 && Math.abs(e.translationY) < 10) return;
        axis.value = Math.abs(e.translationX) > Math.abs(e.translationY) ? 1 : e.translationY > 0 ? 2 : 3;
      }
      if (axis.value === 1) {
        const last = n - 1;
        let t = at.value - e.translationX / W;
        if (t < 0) t *= 0.3;
        else if (t > last) t = last + (t - last) * 0.3;
        x.value = t;
      } else if (axis.value === 2) dy.value = e.translationY;
    })
    .onEnd((e) => {
      const a = axis.value;
      if (a === 1) {
        const from = at.value, moved = x.value - from;
        const to = e.velocityX < -500 || moved > 0.3 ? from + 1 : e.velocityX > 500 || moved < -0.3 ? from - 1 : from;
        if (to === from || to < 0) x.value = withSpring(from, SPRING);
        else runOnJS(go)(to);
      } else if (a === 2) {
        if (e.translationY > 120 || e.velocityY > 900) runOnJS(onClose)();
        else dy.value = withSpring(0, SPRING);
      } else if (a === 3 && e.translationY < -80) runOnJS(act)();
    })
    .onFinalize(() => { axis.value = 0; runOnJS(setTouch)(false); });
  const hold = Gesture.LongPress().minDuration(220)
    .onStart(() => { chrome.value = withTiming(0, { duration: 150 }); runOnJS(setHolding)(true); })
    .onFinalize(() => { chrome.value = withTiming(1, { duration: 150 }); runOnJS(setHolding)(false); });
  const press = Gesture.Tap().maxDuration(300).onEnd((e, ok) => { if (ok) runOnJS(stepAt)(e.x); });
  const gesture = Gesture.Race(pan, hold, press);

  useEffect(() => {
    if (Platform.OS !== "web" || typeof window === "undefined") return;
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      else if (e.key === "ArrowRight") page.current?.step(1);
      else if (e.key === "ArrowLeft") page.current?.step(-1);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [onClose]);

  const { sheet, backdrop } = useSheetMotion(dy, enter, H);
  const top = useAnimatedStyle(() => ({ opacity: chrome.value }));
  const foot = useAnimatedStyle(() => ({ opacity: chrome.value * interpolate(Math.abs(x.value - at.value), [0, 0.2], [1, 0], Extrapolation.CLAMP) }));
  const visible = [index - 1, index, index + 1].filter((k) => k >= 0 && k < n);
  const name = story ? `${story.subject} · Class ${story.cls}` : "";

  return (
    <View testID="story-viewer" style={styles.root}>
      <Animated.View style={[StyleSheet.absoluteFill, { backgroundColor: BACKDROP }, backdrop]} />
      <Animated.View style={[styles.sheet, sheet]}>
        <GestureDetector gesture={gesture}>
          <View style={styles.fill} accessible accessibilityLabel={story ? `${name}: ${slide?.title ?? ""}` : undefined}
            accessibilityActions={[{ name: "increment", label: "Agli slide" }, { name: "decrement", label: "Pichhli slide" }]}
            onAccessibilityAction={(e) => page.current?.step(e.nativeEvent.actionName === "decrement" ? -1 : 1)}>
            {visible.map((k) => (
              <Face key={stories[k].id} k={k} x={x} W={W} still={still}>
                <StoryPage ref={k === index ? page : undefined} story={stories[k]} active={k === index} held={held} chrome={chrome}
                  onLeave={leave} onSlide={k === index ? setShown : noop} goto={goto[stories[k].id]} extraTop={TOP_ROWS} more={k === index && more} />
              </Face>
            ))}
          </View>
        </GestureDetector>
        <Animated.View style={[styles.close, { top: insets.top + space.sm + 3 + space.md }, top]}>
          <PressScale testID="story-close" onPress={onClose} accessibilityRole="button" accessibilityLabel="Story band karo" hitSlop={12} style={styles.closeBtn}>
            <Icon name="close" size={26} color={colors.onSurface} />
          </PressScale>
        </Animated.View>
        <Animated.View style={[styles.rows, { top: insets.top + space.sm + 3 + space.md + 44 + space.xs }, top]} pointerEvents="box-none">
          <ViewerTabs sheet={chooser} onChapter={() => setChooser(true)} onCards={() => setChooser(false)} />
          <ChapterStrip exam={exam} subject={stripSubj} syl={syl} current={current} onPlace={place} />
        </Animated.View>
        {/* Two buttons on every slide. A finger on them holds the slide; a tap on them never counts as "next". */}
        <Animated.View style={[styles.foot, { paddingBottom: insets.bottom + space.lg }, foot]} pointerEvents="box-none">
          <View style={styles.buttons} onTouchStart={() => setTouch(true)} onTouchEnd={() => setTouch(false)} onTouchCancel={() => setTouch(false)}>
            {slide ? (
              <View style={styles.row2}>
                <View style={styles.grow}><PressScale testID="story-action" onPress={act} accessibilityRole="button" accessibilityLabel="Is chapter ka Rapid Fire"
                  style={[styles.cta, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}>
                  <T variant="headline" numberOfLines={1} style={{ color: colors.ctaLabel }}>Is chapter ka Rapid Fire</T>
                  <Icon name="arrowRight" size={20} color={colors.ctaLabel} />
                </PressScale></View>
                {slideExtras(slide) ? (
                  <PressScale testID="story-more" onPress={() => setMore((v) => !v)} accessibilityRole="button" accessibilityState={{ expanded: more }} aria-expanded={more}
                    accessibilityLabel={more ? "Extra details band karo" : "Extra details dekho"}
                    style={[styles.more, { backgroundColor: more ? colors.surfaceInverse : colors.glassTop, borderColor: colors.rimBright }]}>
                    <View style={styles.dots}>{[0, 1, 2].map((d) => <View key={d} style={[styles.dotSmall, { backgroundColor: more ? colors.onSurfaceInverse : colors.onSurface }]} />)}</View>
                  </PressScale>
                ) : null}
              </View>
            ) : <View style={styles.ctaSpace} />}
            {slide && (slide.card_id || shown?.next != null) ? (
              <View style={styles.row2}>
                {slide.card_id ? (
                  <View style={styles.grow}><PressScale testID="story-open-card" onPress={openCard} accessibilityRole="button" accessibilityLabel="Card kholo"
                    style={[styles.cta2, styles.half, { backgroundColor: colors.glassTop, borderColor: colors.rimBright }]}>
                    <T variant="label" numberOfLines={1} style={{ color: colors.onSurface }}>Open card</T>
                    <Icon name="arrowRight" size={18} color={colors.onSurface} />
                  </PressScale></View>
                ) : null}
                {shown?.next != null ? (
                  <View style={styles.grow}><PressScale testID="story-action-2" onPress={nextChapter} accessibilityRole="button" accessibilityLabel="Agla chapter"
                    style={[styles.cta2, styles.half, { backgroundColor: colors.glassTop, borderColor: colors.rimBright }]}>
                    <T variant="label" numberOfLines={1} style={{ color: colors.onSurface }}>Agla chapter</T>
                    <Icon name="arrowRight" size={18} color={colors.onSurface} />
                  </PressScale></View>
                ) : null}
              </View>
            ) : null}
          </View>
        </Animated.View>
      </Animated.View>
      <ChooserSheet open={chooser} onClose={() => setChooser(false)} title="Chapter chuno" testID="story-chapter-sheet">
        <StoryChooser testID="story-chooser" exam={exam} tab={stripSubj} onTab={setStripSubj} syl={syl} current={current} onPlace={place} />
      </ChooserSheet>
    </View>
  );
}

/** The sheet's entrance and its pull-down (shared with Phase 34f's chapter stories). */
export function useSheetMotion(dy: SharedValue<number>, enter: SharedValue<number>, H: number) {
  const sheet = useAnimatedStyle(() => {
    const d = Math.max(0, dy.value);
    return {
      opacity: enter.value,
      borderRadius: interpolate(d, [0, 200], [0, radius.lg], Extrapolation.CLAMP),
      transform: [{ translateY: d }, { scale: interpolate(d, [0, H], [1, 0.85], Extrapolation.CLAMP) * interpolate(enter.value, [0, 1], [0.92, 1]) }],
    };
  });
  const backdrop = useAnimatedStyle(() => ({ opacity: interpolate(Math.max(0, dy.value), [0, 400], [1, 0.2], Extrapolation.CLAMP) * enter.value }));
  return { sheet, backdrop };
}

/** One side of the cube: the story on the right turns about its left edge, the one on the left about its right edge. */
/** `fade` (Phase 34f): under Reduce Motion the faces cross-fade in place instead of sliding. */
export function Face({ k, x, W, still, children, testID, fade }: { k: number; x: SharedValue<number>; W: number; still: boolean; children: React.ReactNode; testID?: string; fade?: boolean }) {
  const style = useAnimatedStyle(() => {
    const p = k - x.value;
    const far = Math.abs(p);
    if (still && fade) return { zIndex: far < 0.5 ? 2 : 1, opacity: Math.max(0, 1 - far) };
    if (still) return { zIndex: far < 0.5 ? 2 : 1, transform: [{ translateX: p * W }] };
    const half = p > 0 ? -W / 2 : W / 2;
    return {
      zIndex: far < 0.5 ? 2 : 1,
      opacity: far >= 1 ? 0 : 1,
      transform: [{ perspective: W * 3 }, { translateX: p * W }, { translateX: half }, { rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg` }, { translateX: -half }],
    };
  });
  return <Animated.View testID={testID ?? `story-face-${k}`} style={[StyleSheet.absoluteFill, styles.face, style]}>{children}</Animated.View>;
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  sheet: { flex: 1, overflow: "hidden" },
  fill: { flex: 1 },
  face: { backfaceVisibility: "hidden" },
  close: { position: "absolute", right: space.sm, zIndex: 5 },
  rows: { position: "absolute", left: 0, right: 0, gap: space.sm, zIndex: 4 },
  closeBtn: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  foot: { position: "absolute", left: 0, right: 0, bottom: 0, paddingHorizontal: space.lg, zIndex: 5 },
  buttons: { gap: space.sm, width: "100%", maxWidth: 620, alignSelf: "center" },
  row2: { flexDirection: "row", gap: space.sm },
  half: { paddingHorizontal: space.md },
  cta: { minHeight: 56, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm, paddingHorizontal: space.xl },
  cta2: { minHeight: 48, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm, paddingHorizontal: space.xl },
  ctaSpace: { minHeight: 56 },
  grow: { flex: 1 },
  more: { width: 56, height: 56, borderRadius: 28, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  dots: { flexDirection: "row", gap: 4 },
  dotSmall: { width: 5, height: 5, borderRadius: 3 },
});
