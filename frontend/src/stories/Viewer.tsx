import React, { useCallback, useEffect, useRef, useState } from "react";
import { Platform, StyleSheet, useWindowDimensions, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { Easing, Extrapolation, interpolate, runOnJS, useAnimatedStyle, useSharedValue, withSpring, withTiming, type SharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Icon, Press, T, tap } from "@/src/components/ui";
import { arena, colors, radius, space } from "@/src/theme";
import { useLowMotion } from "@/src/motion";
import { Diamond } from "@/src/rank/Diamond";
import { JEWELS } from "@/src/rank/JewelFace";
import { TOOL_JEWEL } from "@/src/rank/ToolGrid";
import { LOOK, type Look, type Story } from "./config";
import { markSeen } from "./seen";
import type { Slide, SlideAction } from "./slides";
import { StoryPage, type PageControls } from "./StoryPage";
import { countTap } from "./taps";

const SPRING = { damping: 20, stiffness: 180, mass: 0.8 };
const noop = () => {};

// The full-screen stories, Instagram's way: tap right = next, tap left = back, hold = pause, swipe sideways = the next
// story with a cube turn, swipe down = close, swipe up = the slide's button. Every move runs on the UI thread; only the
// story in front and its two neighbours are drawn.
export function Viewer({ stories, start, edition, onClose, onAction }: { stories: Story[]; start: number; edition: number; onClose: () => void; onAction: (a: SlideAction) => void }) {
  const { width: W, height: H } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const still = useLowMotion();
  const n = stories.length;
  const [index, setIndex] = useState(() => Math.min(Math.max(0, start), Math.max(0, n - 1)));
  const [touch, setTouch] = useState(false), [holding, setHolding] = useState(false);
  // A finger down pauses the bar; a long press keeps it paused after it takes over from the swipe (Race cancels the pan).
  const held = touch || holding;
  const [slide, setSlide] = useState<Slide | null>(null);
  const x = useSharedValue(index), at = useSharedValue(index), dy = useSharedValue(0), axis = useSharedValue(0);
  const chrome = useSharedValue(1), shown = useSharedValue(0);
  const page = useRef<PageControls | null>(null);
  const story = stories[index];
  const look = story ? LOOK[story.id] : null;

  useEffect(() => { shown.set(withTiming(1, { duration: 250, easing: Easing.out(Easing.poly(4)) })); }, [shown]);
  // Each story counted once each time it comes on (its own story, swiped to, or the next one), not on every redraw.
  const opened = useRef(-1);
  useEffect(() => {
    at.set(index);
    const s = stories[index];
    if (!s) return;
    markSeen(s, edition);
    if (opened.current !== index) { opened.current = index; countTap(s.id, "open"); }
  }, [index, stories, edition, at]);

  const go = useCallback((to: number) => {
    if (to >= n) { onClose(); return; }
    const target = Math.max(0, to);
    if (target !== index) { setSlide(null); setIndex(target); tap(); }
    x.set(withSpring(target, SPRING));
  }, [n, index, onClose, x]);
  const leave = useCallback((dir: 1 | -1) => go(index + dir), [go, index]);
  const act = useCallback(() => {
    if (!slide?.action) return;
    const s = stories[index], card = slide.key.startsWith("card-") ? slide.key.slice(5) : undefined;
    if (s) countTap(s.id, card ? "card" : "main", card);
    onAction(slide.action);
  }, [slide, onAction, stories, index]);
  const second = useCallback(() => {
    if (!slide?.second) return;
    if (stories[index]) countTap(stories[index].id, "second");
    onAction(slide.second);
  }, [slide, onAction, stories, index]);
  const stepAt = useCallback((px: number) => { page.current?.step(px < W * 0.3 ? -1 : 1); }, [W]);

  const pan = Gesture.Pan()
    .onBegin(() => { runOnJS(setTouch)(true); })
    .onUpdate(e => {
      if (axis.get() === 0) {
        if (Math.abs(e.translationX) < 10 && Math.abs(e.translationY) < 10) return;
        axis.set(Math.abs(e.translationX) > Math.abs(e.translationY) ? 1 : e.translationY > 0 ? 2 : 3);
      }
      if (axis.get() === 1) {
        const last = n - 1;
        let t = at.get() - e.translationX / W;
        if (t < 0) t *= 0.3;
        else if (t > last) t = last + (t - last) * 0.3;
        x.set(t);
      } else if (axis.get() === 2) dy.set(e.translationY);
    })
    .onEnd(e => {
      const a = axis.get();
      if (a === 1) {
        const from = at.get(), moved = x.get() - from;
        const to = e.velocityX < -500 || moved > 0.3 ? from + 1 : e.velocityX > 500 || moved < -0.3 ? from - 1 : from;
        if (to === from || to < 0) x.set(withSpring(from, SPRING));
        else runOnJS(go)(to);
      } else if (a === 2) {
        if (e.translationY > 120 || e.velocityY > 900) runOnJS(onClose)();
        else dy.set(withSpring(0, SPRING));
      } else if (a === 3 && e.translationY < -80) runOnJS(act)();
    })
    .onFinalize(() => { axis.set(0); runOnJS(setTouch)(false); });
  const hold = Gesture.LongPress().minDuration(220)
    .onStart(() => { chrome.set(withTiming(0, { duration: 150 })); runOnJS(setHolding)(true); })
    .onFinalize(() => { chrome.set(withTiming(1, { duration: 150 })); runOnJS(setHolding)(false); });
  const press = Gesture.Tap().maxDuration(300).onEnd((e, ok) => { if (ok) runOnJS(stepAt)(e.x); });
  const gesture = Gesture.Race(pan, hold, press);

  // A laptop's keys: arrows move, Escape closes.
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

  const sheet = useAnimatedStyle(() => {
    const d = Math.max(0, dy.get());
    return {
      opacity: shown.get(),
      borderRadius: interpolate(d, [0, 200], [0, radius.lg], Extrapolation.CLAMP),
      transform: [{ translateY: d }, { scale: interpolate(d, [0, H], [1, 0.85], Extrapolation.CLAMP) * interpolate(shown.get(), [0, 1], [0.92, 1]) }],
    };
  });
  const backdrop = useAnimatedStyle(() => ({ opacity: interpolate(Math.max(0, dy.get()), [0, 400], [1, 0.2], Extrapolation.CLAMP) * shown.get() }));
  const top = useAnimatedStyle(() => ({ opacity: chrome.get() }));
  const foot = useAnimatedStyle(() => ({ opacity: chrome.get() * interpolate(Math.abs(x.get() - at.get()), [0, 0.2], [1, 0], Extrapolation.CLAMP) }));

  const visible = [index - 1, index, index + 1].filter(k => k >= 0 && k < n);
  return (
    <View testID="story-viewer" style={styles.root}>
      <Animated.View style={[StyleSheet.absoluteFill, styles.backdrop, backdrop]} />
      <Animated.View style={[styles.sheet, sheet]}>
        <GestureDetector gesture={gesture}>
          <View style={styles.fill} accessible accessibilityLabel={story ? `${story.name}: ${slide?.title ?? ""}` : undefined}
            accessibilityActions={[{ name: "increment", label: "Agli slide" }, { name: "decrement", label: "Pichhli slide" }]}
            onAccessibilityAction={e => page.current?.step(e.nativeEvent.actionName === "decrement" ? -1 : 1)}>
            {visible.map(k => (
              <Face key={stories[k].id} k={k} x={x} W={W} still={still}>
                <StoryPage ref={k === index ? page : undefined} story={stories[k]} edition={edition} pos={k} active={k === index} held={held} chrome={chrome}
                  onLeave={leave} onSlide={k === index ? setSlide : noop} />
              </Face>
            ))}
          </View>
        </GestureDetector>
        <Animated.View style={[styles.close, { top: insets.top + space.sm + 3 + space.md }, top]}>
          <Press testID="story-close" onPress={onClose} accessibilityLabel="Story band karo" hitSlop={12} style={styles.closeBtn}>
            <Icon name="close" size={26} color={colors.custom_s2Ink} />
          </Press>
        </Animated.View>
        {/* Two buttons on every slide: on top the slide's own feature (swipe up does the same), below the edition's Rank
            tool (the Rank slide turns them round). A finger on them holds the slide; a tap on them never counts as "next". */}
        <Animated.View style={[styles.foot, { paddingBottom: insets.bottom + space.lg }, foot]} pointerEvents="box-none">
          <View style={styles.buttons} onTouchStart={() => setTouch(true)} onTouchEnd={() => setTouch(false)} onTouchCancel={() => setTouch(false)}>
            {slide?.action && look ? <StoryButton testID="story-action" big action={slide.action} look={look} onPress={act} /> : <View style={styles.ctaSpace} />}
            {slide?.second && look ? <StoryButton testID="story-action-2" action={slide.second} look={look} onPress={second} /> : null}
          </View>
        </Animated.View>
      </Animated.View>
    </View>
  );
}

/** A feature button is filled with the story's own colour; a Rank button with its tool's jewel colour and a diamond. */
function StoryButton({ action, look, big, testID, onPress }: { action: SlideAction; look: Look; big?: boolean; testID: string; onPress: () => void }) {
  const j = action.rank ? JEWELS[TOOL_JEWEL[action.rank]] : null;
  const ink = j ? j.ink : look.ink;
  return (
    <Press testID={testID} onPress={onPress} accessibilityLabel={action.label}
      style={[big ? styles.cta : styles.cta2, { backgroundColor: j ? j.to : look.accent }, j && { borderWidth: 1, borderColor: j.line }]}>
      {j ? <Diamond width={big ? 16 : 14} tint={ink} /> : null}
      <T w="heavy" size={big ? 16 : 14.5} color={ink} numberOfLines={1}>{action.label}</T>
      <Icon name="arrow-right" size={big ? 20 : 18} color={ink} />
    </Press>
  );
}

/** One side of the cube: the story on the right turns about its left edge, the one on the left about its right edge. */
function Face({ k, x, W, still, children }: { k: number; x: SharedValue<number>; W: number; still: boolean; children: React.ReactNode }) {
  const style = useAnimatedStyle(() => {
    const p = k - x.get();
    const far = Math.abs(p);
    if (still) return { zIndex: far < 0.5 ? 2 : 1, transform: [{ translateX: p * W }] };
    const half = p > 0 ? -W / 2 : W / 2;
    return {
      zIndex: far < 0.5 ? 2 : 1,
      opacity: far >= 1 ? 0 : 1,
      transform: [{ perspective: W * 3 }, { translateX: p * W }, { translateX: half }, { rotateY: `${Math.max(-1, Math.min(1, p)) * 90}deg` }, { translateX: -half }],
    };
  });
  return <Animated.View style={[StyleSheet.absoluteFill, styles.face, style]}>{children}</Animated.View>;
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  backdrop: { backgroundColor: arena.black },
  sheet: { flex: 1, overflow: "hidden" },
  fill: { flex: 1 },
  face: { backfaceVisibility: "hidden" },
  close: { position: "absolute", right: space.sm, zIndex: 5 },
  closeBtn: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  foot: { position: "absolute", left: 0, right: 0, bottom: 0, paddingHorizontal: space.lg, zIndex: 5 },
  buttons: { gap: space.sm },
  cta: { minHeight: 56, borderRadius: radius.pill, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm, paddingHorizontal: space.xl },
  cta2: { minHeight: 48, borderRadius: radius.pill, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: space.sm, paddingHorizontal: space.xl },
  ctaSpace: { minHeight: 56 },
});
