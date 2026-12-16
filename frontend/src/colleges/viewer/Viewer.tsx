// Phase 40: the College Stories engine: Instagram-exact and light. One story = one SECTION (a cube face); each section has
// 1–6 one-screen TABS. It is its own lean module: the shared ChapterViewer (Chapter Stories, Home Stories) is untouched.
// - Tap right / left = next / previous tab; past the last tab the cube turns to the next section. Swipe sideways = next /
//   previous section; swipe down (or X, Esc, Android back) closes. Hold or the pause button pauses; so does the background.
// - Each tab moves on after 60 s untouched. The timer itself is hidden; the current segment fills, as a CSS animation (Reanimated 4):
//   on the compositor on web and on the UI thread on native, with no JS work per frame.
// - Touch: nothing inside a tab sets pointerEvents "auto"/"box-none", so a hidden tab or a face that is not in front
//   ("none" on its wrapper) can never take a tap, on web too (react-native-web re-enables children of "box-none").
// - Speed: a tap re-renders only the section in front (its bars, its header and the new tab). The tab after it is already
//   mounted under the one in front, so its photo is decoded and painted before the tap. Only 3 sections are mounted (the one in front and its
//   neighbours, each showing just its current tab); the cube turn runs first and React updates after it lands.
// - Reduce Motion or Smooth Mode: the sections cross-fade instead of the cube.
import { LinearGradient } from "expo-linear-gradient";
import React, { memo, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Platform, StyleSheet, useWindowDimensions, View, type GestureResponderEvent } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { css, Easing, ReduceMotion, runOnJS, useAnimatedStyle, useSharedValue, withSpring, withTiming, type SharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useInviteBusy } from "@/src/account/invite/Invite";
import { PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { BACKDROP, Face, SPRING, useSheetMotion } from "@/src/stories/Viewer";
import { story, ThemeContext } from "@/src/theme";
import { T } from "@/src/type/Text";
import { College, shownStories } from "../api";
import { flushSeen, loadTabSeen, markTabSeen, resumeAt } from "./seen";
import { toSections, type Section } from "./tabs";
import { photoUri, TabView } from "./TabView";
import { Image } from "expo-image";
import { CollegesBoundary } from "@/src/colleges/ErrorBoundary";  // Phase 49 (REQ-1160): one per section

export const TAB_MS = 60000, SEEN_MS = 2000, TURN_MS = 420;
// REQ-978: under Reduce Motion / Smooth Mode the sections cross-fade. An opacity fade is motion-safe, so it runs even
// when the system setting would make Reanimated skip animations (which would cut from one face to the other).
const FADE = { duration: 180, easing: Easing.inOut(Easing.quad), reduceMotion: ReduceMotion.Never };
const STORY_THEME = { scheme: "dark" as const, colors: story.palette };
const P = "college-story";
type Box = { width: number; top: number; bottom: number };

export function CollegeViewer({ c, start, onClose }: { c: College; start?: string; onClose: () => void }) {
  useInviteBusy(true);
  const [ok, setOk] = useState(false);
  useEffect(() => { void loadTabSeen().then(() => setOk(true)); }, []);
  const sections = useMemo(() => toSections(shownStories(c), c), [c]);
  const none = !sections.length;
  useEffect(() => { if (none) onClose(); }, [none, onClose]);
  if (none || !ok) return <View testID={`${P}-viewer`} style={[styles.root, { backgroundColor: story.bg }]} />;
  const k = start ? sections.findIndex((s) => s.key === start) : -1;
  return <Engine c={c} sections={sections} start={k >= 0 ? k : resumeAt(c.id, sections)} onClose={onClose} />;
}

function Engine({ c, sections, start, onClose }: { c: College; sections: Section[]; start: number; onClose: () => void }) {
  const { width: W, height: H } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const motion = useMotion();
  const still = motion.reduceMotion || motion.smoothLevel > 0;
  const n = sections.length;
  const [si, setSi] = useState(start);
  const [paused, setPaused] = useState(false), [held, setHeld] = useState(false);
  const x = useSharedValue(start), at = useSharedValue(start), turning = useSharedValue(0);
  const dy = useSharedValue(0), enter = useSharedValue(0), axis = useSharedValue(0), chrome = useSharedValue(1);
  const sx = useSharedValue(0), sy = useSharedValue(0);
  const { sheet, backdrop } = useSheetMotion(dy, enter, H);
  useEffect(() => { enter.set(withTiming(1, { duration: 220, easing: Easing.out(Easing.poly(4)) })); }, [enter]);

  // Seen marks are written in batches (never mid-tab): on each section turn, on close and on the way to the background.
  const flush = useCallback(() => flushSeen(c.id, sections), [c.id, sections]);
  useEffect(() => flush, [flush]);
  useEffect(() => { if (!motion.appActive) flush(); }, [motion.appActive, flush]);

  // Phase 49 (REQ-1152): the photos of the next 2 sections are fetched into the memory+disk cache while this one is read.
  useEffect(() => {
    const next = sections.slice(si + 1, si + 3).flatMap((s) => s.tabs.filter((t) => t.pic).slice(0, 2).map((t) => photoUri(t.pic!, W)));
    if (next.length) void Image.prefetch(next, "memory-disk");
  }, [si, sections, W]);
  const landed = useCallback((to: number) => { setSi(to); turning.set(0); flush(); }, [turning, flush]);
  const turn = useCallback((dir: 1 | -1) => {
    if (turning.get()) return;
    const to = at.get() + dir;
    if (to >= n) { onClose(); return; }
    if (to < 0) { x.set(withSpring(at.get(), SPRING)); return; }
    turning.set(1); at.set(to);
    x.set(withTiming(to, still ? FADE : { duration: TURN_MS, easing: Easing.out(Easing.cubic) }, (fin) => { if (fin) runOnJS(landed)(to); }));
  }, [n, onClose, x, at, turning, still, landed]);

  const pan = useMemo(() => Gesture.Pan().manualActivation(true)
    .onTouchesDown((e) => { const t = e.allTouches[0]; if (t) { sx.set(t.absoluteX); sy.set(t.absoluteY); } })
    .onTouchesMove((e, mgr) => {
      if (axis.get() !== 0) return;
      const t = e.allTouches[0];
      if (!t || turning.get()) return;
      const ddx = t.absoluteX - sx.get(), ddy = t.absoluteY - sy.get();
      if (Math.abs(ddx) > 14 && Math.abs(ddx) > Math.abs(ddy)) { axis.set(1); mgr.activate(); }
      else if (ddy > 18 && ddy > Math.abs(ddx)) { axis.set(2); mgr.activate(); }
      else if (Math.abs(ddy) > 24) mgr.fail(); // an upward drag does nothing: there is no vertical scrolling
    })
    .onUpdate((e) => {
      if (axis.get() === 1) {
        let t = at.get() - e.translationX / W;
        if (t < 0) t *= 0.3; else if (t > n - 1) t = n - 1 + (t - n + 1) * 0.3;
        x.set(t);
      } else if (axis.get() === 2) dy.set(Math.max(0, e.translationY));
    })
    .onEnd((e) => {
      if (axis.get() === 1) {
        const from = at.get(), moved = x.get() - from;
        const to = e.velocityX < -500 || moved > 0.3 ? from + 1 : e.velocityX > 500 || moved < -0.3 ? from - 1 : from;
        if (to === from || to < 0 || to >= n) x.set(withSpring(from, SPRING));
        else { turning.set(1); at.set(to); x.set(withTiming(to, still ? FADE : { duration: 260, easing: Easing.out(Easing.cubic) }, (fin) => { if (fin) runOnJS(landed)(to); })); }
      } else if (axis.get() === 2) {
        if (e.translationY > 120 || e.velocityY > 900) runOnJS(onClose)();
        else dy.set(withSpring(0, SPRING));
      }
    })
    .onFinalize(() => { axis.set(0); }), [W, n, x, at, dy, axis, sx, sy, turning, landed, onClose, still]);

  const hold = useCallback((on: boolean) => { setHeld(on); chrome.set(withTiming(on ? 0 : 1, { duration: 150 })); }, [chrome]);
  const chromeStyle = useAnimatedStyle(() => ({ opacity: chrome.get() }));
  const stepRef = useRef<((dir: 1 | -1) => void) | null>(null);
  useEffect(() => {
    if (Platform.OS !== "web" || typeof window === "undefined") return;
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      else if (e.key === "ArrowRight") stepRef.current?.(1);
      else if (e.key === "ArrowLeft") stepRef.current?.(-1);
      else if (e.key === " ") setPaused((p) => !p);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [onClose]);

  const box = useMemo<Box>(() => ({ width: W, top: insets.top + 88, bottom: insets.bottom }), [W, insets.top, insets.bottom]);
  const run = !paused && !held && motion.appActive;
  // After a turn lands, the section that becomes the new far neighbour mounts one frame later (never in the landing frame).
  const [far, setFar] = useState(start);
  useEffect(() => {
    let t: ReturnType<typeof setTimeout> | undefined;
    const f = requestAnimationFrame(() => { t = setTimeout(() => setFar(si), 0); });
    return () => { cancelAnimationFrame(f); if (t) clearTimeout(t); };
  }, [si]);
  const visible = [si - 1, si, si + 1].filter((k) => k >= 0 && k < n && (k === si || Math.abs(k - far) <= 1));
  return (
    <View testID={`${P}-viewer`} style={styles.root}>
      <Animated.View style={[StyleSheet.absoluteFill, { backgroundColor: BACKDROP }, backdrop]} />
      <Animated.View style={[styles.sheet, { backgroundColor: story.bg }, sheet]}>
        <ThemeContext.Provider value={STORY_THEME}>
          <GestureDetector gesture={pan}>
            <View style={styles.fill}>
              {visible.map((k) => (
                <Face key={k} k={k} x={x} W={W} still={still} fade testID={`${P}-face-${k}`}>
                  <SectionFace c={c} section={sections[k]} k={k} m={n} active={k === si} run={k === si && run} box={box} fade={!still}
                    turning={turning} onEdge={turn} onHold={hold} onClose={onClose} chrome={chromeStyle} stepRef={k === si ? stepRef : null} />
                </Face>
              ))}
            </View>
          </GestureDetector>
          <Animated.View style={[styles.buttons, { top: insets.top + 18 }, chromeStyle]}>
            <PressScale testID={`${P}-pause`} onPress={() => setPaused((p) => !p)} accessibilityRole="button" accessibilityLabel={paused ? "Play" : "Pause"} hitSlop={8} style={styles.btn}>
              {paused ? <Icon name="skip" size={20} color={story.palette.onSurface} /> : <PauseIcon />}
            </PressScale>
            <PressScale testID={`${P}-close`} onPress={onClose} accessibilityRole="button" accessibilityLabel="Story band karo" hitSlop={8} style={styles.btn}>
              <Icon name="close" size={24} color={story.palette.onSurface} />
            </PressScale>
          </Animated.View>
        </ThemeContext.Provider>
      </Animated.View>
    </View>
  );
}

const PauseIcon = () => (
  <View style={styles.pause}><View style={[styles.pauseBar, { backgroundColor: story.palette.onSurface }]} /><View style={[styles.pauseBar, { backgroundColor: story.palette.onSurface }]} /></View>
);

/** One section: its segment bars, its header and its tab in front (+ the next tab mounted under it, when in front). */
const SectionFace = memo(function SectionFace({ c, section, k, m, active, run, box, fade, turning, onEdge, onHold, onClose, chrome, stepRef }: {
  c: College; section: Section; k: number; m: number; active: boolean; run: boolean; box: Box; fade: boolean; turning: SharedValue<number>;
  onEdge: (dir: 1 | -1) => void; onHold: (on: boolean) => void; onClose: () => void; chrome: ReturnType<typeof useAnimatedStyle>;
  stepRef: React.MutableRefObject<((dir: 1 | -1) => void) | null> | null;
}) {
  const tabs = section.tabs, N = tabs.length;
  const [ti, setTi] = useState(0);
  // A newly shown tab ignores touches for 350 ms: on phones the browser's click that follows a tap would otherwise
  // land on the link or button the new tab has under the finger ("ghost click"). The tap layer itself stays live.
  const [live, setLive] = useState(true);
  useEffect(() => { if (live) return; const t = setTimeout(() => setLive(true), 350); return () => clearTimeout(t); }, [live, ti]);
  const tab = tabs[Math.min(ti, N - 1)];
  const step = useCallback((dir: 1 | -1) => {
    if (turning.get()) return;
    const to = ti + dir;
    if (dir > 0) markTabSeen(c.id, tab.id);
    if (to >= N) { if (tab.kind === "end") onClose(); else onEdge(1); return; }
    if (to < 0) { onEdge(-1); return; }
    setTi(to); setLive(false);
  }, [ti, N, tab, c.id, onEdge, onClose, turning]);
  if (stepRef) stepRef.current = step;

  // The hidden 60 s: left over across pauses, fresh for each tab; none on the end tab.
  const left = useRef({ id: "", ms: TAB_MS });
  if (left.current.id !== tab.id) left.current = { id: tab.id, ms: TAB_MS };
  const stepNow = useRef(step); stepNow.current = step;
  useEffect(() => {
    if (!run || tab.kind === "end") return;
    const t0 = Date.now(), lt = left.current;
    const t = setTimeout(() => stepNow.current(1), lt.ms);
    return () => { clearTimeout(t); if (lt.id === left.current.id) lt.ms = Math.max(0, lt.ms - (Date.now() - t0)); };
  }, [run, tab.id, tab.kind]);
  useEffect(() => {
    if (!active) return;
    const t = setTimeout(() => markTabSeen(c.id, tab.id), SEEN_MS);
    return () => clearTimeout(t);
  }, [active, tab.id, c.id]);

  // The tab after this one is mounted under the one in front (its photo decoded before the tap), after the tap's frame is painted.
  // A tap then only flips which of the two is visible (no re-render of the tab itself); the tab's testIDs and the next
  // tab under it follow one frame later, in a low-priority update.
  // The section in front when the viewer opens has its tab 2 mounted (and its testIDs on) from the first render.
  const [warm, setWarm] = useState(active ? 1 : -1), [ids, setIds] = useState(active ? 0 : -1);
  useEffect(() => {
    if (!active) return;
    let t: ReturnType<typeof setTimeout> | undefined;
    const f = requestAnimationFrame(() => { t = setTimeout(() => { setIds(ti); setWarm(ti + 1); }, 0); });
    return () => { cancelAnimationFrame(f); if (t) clearTimeout(t); };
  }, [active, ti]);
  const boxOn = useMemo(() => ({ ...box, active: true }), [box]), boxOff = useMemo(() => ({ ...box, active: false }), [box]);
  // The tap layer is a bare responder (no Pressable state, no re-render on touch): a quick release steps, a 260 ms hold
  // pauses until release. Links and buttons inside a tab take the touch first, so they never step.
  const press = useRef<{ t: ReturnType<typeof setTimeout> | null; held: boolean; x: number; y: number }>({ t: null, held: false, x: 0, y: 0 });
  const stepLive = useRef(step); stepLive.current = step;
  const holdLive = useRef(onHold); holdLive.current = onHold;
  const touch = useMemo(() => ({
    onStartShouldSetResponder: () => true,
    onResponderTerminationRequest: () => true,
    onResponderGrant: (e: GestureResponderEvent) => {
      const p = press.current; p.x = e.nativeEvent.pageX; p.y = e.nativeEvent.pageY; p.held = false;
      p.t = setTimeout(() => { p.t = null; p.held = true; holdLive.current(true); }, 260);
    },
    onResponderMove: (e: GestureResponderEvent) => { // a drag is a swipe (the pan's job), never a tap
      const p = press.current;
      if (p.t && Math.abs(e.nativeEvent.pageX - p.x) + Math.abs(e.nativeEvent.pageY - p.y) > 12) { clearTimeout(p.t); p.t = null; }
    },
    onResponderRelease: () => {
      const p = press.current;
      if (p.t) { clearTimeout(p.t); p.t = null; stepLive.current(p.x < box.width * 0.3 ? -1 : 1); }
      else if (p.held) { p.held = false; holdLive.current(false); }
    },
    onResponderTerminate: () => {
      const p = press.current;
      if (p.t) { clearTimeout(p.t); p.t = null; }
      if (p.held) { p.held = false; holdLive.current(false); }
    },
  }), [box.width]);
  // Phase 43c (Q-426): on the tap's own frame the tab that was in front stays mounted and keeps its props (it is only
  // restyled to "under"), so the tap re-renders no TabView at all; it unmounts in the low-priority update a frame later.
  const keep = active && ids >= 0 && ids < N && ids !== ti ? [ids] : [];
  const shown = [...new Set([ti, ...(active && warm === ti + 1 && ti + 1 < N ? [ti + 1] : []), ...keep])].sort((a, b) => a - b); // index order: nodes never move
  const ti0 = Math.min(ti, N - 1);
  return (
    <View testID={active ? `${P}-tap` : undefined} pointerEvents={active ? undefined : "none"} style={StyleSheet.absoluteFill} {...touch}>
      <View testID={`${P}-topic-${section.key}`} style={styles.fill}>
        {shown.map((j) => <View key={tabs[j].id} testID={active && j === ti0 ? `college-tab-${tabs[j].kind}` : undefined} style={[StyleSheet.absoluteFill, j === ti0 ? styles.front : styles.under]} pointerEvents={j === ti0 && live ? undefined : "none"}>
          <CollegesBoundary where={`section-${tabs[j]?.id ?? j}`}><TabView tab={tabs[j]} c={c} box={active && ids === j ? boxOn : boxOff} fade={fade} onClose={onClose} /></CollegesBoundary>
        </View>)}
        <Scrim h={box.top + 70} />
        <Animated.View pointerEvents="none" style={[styles.chrome, { paddingTop: box.top - 80 }, chrome]}>
          <Bars n={N} i={ti} id={tab.id} run={run && tab.kind !== "end"} active={active} />
          <View style={styles.names}>
            <Names title={section.title} short={c.short} active={active} />
            <T testID={active ? `${P}-place` : undefined} variant="caption" style={{ color: story.palette.textSecondary }}>{`${ti + 1} / ${N} · Story ${k + 1} / ${m}`}</T>
          </View>
        </Animated.View>
      </View>
    </View>
  );
});
// The parts of the header that do not change on a tap are memoised, so a tap rebuilds only the bars, "n / N" and the tab.
const Scrim = memo(function Scrim({ h }: { h: number }) {
  return <LinearGradient colors={[...story.chromeScrim]} style={[styles.chromeScrim, { height: h }]} pointerEvents="none" />;
});
const Names = memo(function Names({ title, short, active }: { title: string; short: string; active: boolean }) {
  return <>
    <T testID={active ? `${P}-topic` : undefined} variant="label" numberOfLines={1} style={{ color: story.palette.text }}>{title}</T>
    <T testID={active ? `${P}-chapter` : undefined} variant="caption" numberOfLines={1} style={{ color: story.palette.textSecondary }}>{short}</T>
  </>;
});

/** REQ-966: one segment per tab; the one in front fills over 60 s (a CSS animation, paused with the timer). */
const Bars = memo(function Bars({ n, i, id, run, active }: { n: number; i: number; id: string; run: boolean; active: boolean }) {
  return <View testID={active ? `${P}-segments` : undefined} style={styles.segs}>
    {Array.from({ length: n }, (_, j) => <View key={j} testID={active ? `${P}-seg-${j}` : undefined} style={[styles.seg, { backgroundColor: j < i ? story.seg.done : story.seg.next }]}>
      {j === i && active ? <Animated.View key={id} testID={`${P}-seg-fill`} style={[styles.segFill, {
        animationName: FILL, animationDuration: `${TAB_MS}ms`, animationTimingFunction: "linear", animationFillMode: "forwards", animationPlayState: run ? "running" : "paused",
      }]} /> : null}
    </View>)}
  </View>;
});
const FILL = css.keyframes({ from: { transform: [{ scaleX: 0 }] }, to: { transform: [{ scaleX: 1 }] } }); // compiled once

const styles = StyleSheet.create({
  root: { flex: 1 },
  sheet: { flex: 1, overflow: "hidden" },
  fill: { flex: 1 },
  // The next tab sits fully drawn UNDER the tab in front (both opaque): its photo is decoded and painted before the tap,
  // where an opacity-0 layer would be skipped by the browser until shown.
  front: { zIndex: 1, backgroundColor: story.bg },
  under: { zIndex: 0, backgroundColor: story.bg },
  chromeScrim: { position: "absolute", left: 0, right: 0, top: 0, zIndex: 2 }, // above the front tab (zIndex 1)
  chrome: { position: "absolute", left: 0, right: 0, top: 0, paddingHorizontal: 12, gap: 10, zIndex: 2 },
  segs: { flexDirection: "row", gap: 4 },
  seg: { flex: 1, height: 3, borderRadius: 2, overflow: "hidden" },
  segFill: { position: "absolute", left: 0, top: 0, bottom: 0, right: 0, backgroundColor: story.seg.done, transformOrigin: "left" },
  names: { minHeight: 40, justifyContent: "center", paddingRight: 100 },
  buttons: { position: "absolute", right: 6, flexDirection: "row", gap: 2 },
  btn: { width: 44, height: 44, alignItems: "center", justifyContent: "center" },
  pause: { flexDirection: "row", gap: 4 },
  pauseBar: { width: 4, height: 16, borderRadius: 1.5 },
});
