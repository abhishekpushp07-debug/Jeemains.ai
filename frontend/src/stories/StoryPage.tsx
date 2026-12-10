import React, { forwardRef, useCallback, useEffect, useImperativeHandle, useState } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, ReduceMotion, runOnJS, useAnimatedStyle, useSharedValue, withTiming, type SharedValue } from "react-native-reanimated";
import { LinearGradient } from "expo-linear-gradient";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Icon, T } from "@/src/components/ui";
import { colors, radius, space } from "@/src/theme";
import { LOOK, type Story } from "./config";
import { Glow } from "./Glow";
import { SlideCard } from "./SlideCard";
import { useSlides, type Slide } from "./slides";

export const SLIDE_MS = 5000;
export type PageControls = { step: (dir: 1 | -1) => void };
type Props = { story: Story; edition: number; pos: number; active: boolean; held: boolean; chrome: SharedValue<number>; onLeave: (dir: 1 | -1) => void; onSlide: (s: Slide | null) => void };

// One story: its bars, its name and the slide in front. Its bar fills while it is the story in front, its slide is
// ready and no finger is down; a full bar moves on by itself. edition and pos (its place in the row) pick its spotlight
// and its Rank tool (src/stories/slides.ts).
export const StoryPage = forwardRef<PageControls, Props>(function StoryPage({ story, edition, pos, active, held, chrome, onLeave, onSlide }, ref) {
  const look = LOOK[story.id];
  const insets = useSafeAreaInsets();
  const { slides, ready } = useSlides(story, edition, pos);
  const [at, setAt] = useState(0);
  // The list `at` points into. When the slides change (the plain ones giving way to the real ones once the data is in),
  // the student stays on the same slide by its key (the Rank slide stays the Rank slide); a slide that is gone (the
  // plain hero) gives way to the new first slide with a fresh bar.
  const [list, setList] = useState(slides);
  const [fresh, setFresh] = useState(0);
  if (list !== slides) {
    const key = list[Math.min(at, list.length - 1)]?.key;
    const j = key ? slides.findIndex(s => s.key === key) : -1;
    setList(slides);
    if (j < 0) { setAt(0); setFresh(n => n + 1); } else if (j !== at) setAt(j);
  }
  const i = Math.min(at, Math.max(0, slides.length - 1));
  const slide = slides[i] ?? null;
  const prog = useSharedValue(0);
  const ms = SLIDE_MS;

  const step = useCallback((dir: 1 | -1) => {
    if (dir === 1 ? i >= slides.length - 1 : i === 0) { onLeave(dir); return; }
    prog.set(0);
    setAt(i + dir);
  }, [i, slides.length, onLeave, prog]);
  useImperativeHandle(ref, () => ({ step }), [step]);

  // Back in front: its slide starts again from the beginning.
  useEffect(() => { if (active) prog.set(0); }, [active, prog]);
  // A new first slide after the swap above: its bar from empty (before the bar below picks up where it was).
  useEffect(() => { if (fresh) prog.set(0); }, [fresh, prog]);
  // Keyed by the slide's key: fresher numbers for the same slide do not restart its bar.
  const slideKey = slide?.key ?? "";
  useEffect(() => {
    if (!active || held || !ready || !slideKey) { cancelAnimation(prog); return; }
    const left = Math.max(0, 1 - prog.get());
    // The bar is the slide's reading time, not a flourish: under Reduce Motion it still takes its full 5 seconds
    // (left to the system, Reanimated would finish it at once and race through every story).
    prog.set(withTiming(1, { duration: left * ms, easing: Easing.linear, reduceMotion: ReduceMotion.Never }, done => { if (done) runOnJS(step)(1); }));
    return () => cancelAnimation(prog);
  }, [active, held, ready, slideKey, ms, step, prog]);
  useEffect(() => { if (active) onSlide(ready ? slide : null); }, [active, ready, slide, onSlide]);

  const chromeStyle = useAnimatedStyle(() => ({ opacity: chrome.get() }));
  return (
    <View testID={`story-page-${story.id}`} style={styles.fill}>
      <LinearGradient colors={look.deep} style={StyleSheet.absoluteFill} start={{ x: 0.2, y: 0 }} end={{ x: 0.8, y: 1 }} />
      <Glow colors={look.ring} id={story.id} rest={!active} />
      <Animated.View style={[styles.chrome, { paddingTop: insets.top + space.sm }, chromeStyle]} pointerEvents="none">
        <View style={styles.bars}>
          {(slides.length ? slides : [null]).map((s, k) => <Bar key={s?.key ?? "wait"} testID={`story-bar-${k}`} part={k < i ? 1 : k > i ? 0 : -1} prog={prog} />)}
        </View>
        <View style={styles.head}>
          <LinearGradient colors={look.world} style={[styles.mini, { borderColor: look.accent }]}>
            <Icon name={look.icon} size={16} color={look.accent} />
          </LinearGradient>
          <T testID="story-name" w="bold" size={14} color={colors.custom_s2Ink} numberOfLines={1} style={styles.name}>{story.name}</T>
        </View>
      </Animated.View>
      {ready && slide ? <SlideCard testID="story-slide" slide={slide} look={look} front={active} /> : <Waiting />}
    </View>
  );
});

/** part: 1 = seen, 0 = still to come, -1 = the one in front (fills with prog). */
const Bar = React.memo(function Bar({ part, prog, testID }: { part: number; prog: SharedValue<number>; testID: string }) {
  const fill = useAnimatedStyle(() => ({ transform: [{ scaleX: part === -1 ? prog.get() : part }] }));
  return <View testID={testID} style={styles.track}><Animated.View style={[styles.fillBar, fill]} /></View>;
});

function Waiting() {
  return (
    <View testID="story-waiting" style={styles.waiting}>
      <View style={styles.waitDisc} />
      <View style={[styles.waitLine, { width: 180 }]} />
      <View style={[styles.waitLine, { width: 120 }]} />
    </View>
  );
}

const styles = StyleSheet.create({
  fill: { flex: 1, overflow: "hidden" },
  chrome: { paddingHorizontal: space.md, gap: space.md },
  bars: { flexDirection: "row", gap: space.xs },
  track: { flex: 1, height: 3, borderRadius: 2, backgroundColor: colors.custom_s2GlassLine, overflow: "hidden" },
  fillBar: { position: "absolute", left: 0, top: 0, right: 0, bottom: 0, backgroundColor: colors.custom_s2Ink, transformOrigin: "0% 50%" },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44, paddingRight: 56 },
  mini: { width: 32, height: 32, borderRadius: 16, borderWidth: 1.5, alignItems: "center", justifyContent: "center" },
  name: { flexShrink: 1 },
  waiting: { flex: 1, alignItems: "center", justifyContent: "center", gap: space.md },
  waitDisc: { width: 120, height: 120, borderRadius: 60, backgroundColor: colors.custom_s2Glass, marginBottom: space.lg },
  waitLine: { height: 14, borderRadius: radius.sm, backgroundColor: colors.custom_s2Glass },
});
