// Phase 34f: Chapter Stories, exactly like Instagram. Each topic of the chapter (4.1, 4.2…) is one story; its Wit Cards
// are the story's taps (one segment each). Built on the Phase 34b engine (cube faces, sheet pull-down, springs).
// - True black in both themes: white text and formulas, calm dark-glass bands, diagrams on a pearl plate, a faint
//   exam glow at the top edge only.
// - Tap right = next card, left = previous; after the topic's last card the cube turns to the next topic; swipe
//   sideways = previous / next topic; swipe down or X = close. Hold or the pause button pauses.
// - Each card moves on by itself after 60 s, with no timer shown; scrolling a long card resets the 60 s.
// - A card counts as seen after 2 s (the Wit Cards seen sync). Leaving a topic's last card: a "Topic done ✓ k / m"
//   chip. After the last topic: the finish card (pearl shimmer, light confetti, Rapid Fire, Agla chapter).
// - Reduce Motion: the faces cross-fade (no cube), no confetti, no shimmer; the timing is unchanged.
// Phase 39b: the same engine runs the College Story viewer through `mode` (its own pages, per-page timing, seen marks,
// names and end card); without a mode it is exactly the Chapter Stories viewer.
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import React, { memo, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Platform, Pressable, ScrollView, StyleSheet, useWindowDimensions, View, type NativeScrollEvent, type NativeSyntheticEvent } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { Easing, ReduceMotion, runOnJS, useAnimatedReaction, useAnimatedStyle, useSharedValue, withDelay, withSpring, withTiming, type SharedValue } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PrimaryButton } from "@/src/account/ui";
import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { BACKDROP, Face, SPRING, useSheetMotion } from "@/src/stories/Viewer";
import { story, ThemeContext, water } from "@/src/theme";
import { T } from "@/src/type/Text";
import { useMarks, type WitCard } from "@/src/witcards/data";
import { WitCardView } from "@/src/witcards/WitCardView";
import { faceSpec } from "@/src/keyfact/fit";
import { StreakChip } from "./Flame";
import type { Pack, Ring } from "./model";
import { useInviteBusy } from "@/src/account/invite/Invite";

export const AUTO_MS = 60000, SEEN_MS = 2000;
const STORY_THEME = { scheme: "dark" as const, colors: story.palette };
const W_MAX = 560;

/** Phase 39b: what a non-chapter story set brings to the engine. A ring's `cards` are its pages (any objects with an id). */
export type StoryMode = {
  tid: string; // testID prefix ("college-story")
  exam: "JEE" | "NEET"; // the top glow
  autoMs: (page: any) => number; // when an untouched page moves on (6 s photo, 60 s info)
  bleed: (page: any) => boolean; // a full-bleed page: no scroll, the page fills the face
  render: (page: any, at: { width: number; active: boolean; ring: Ring }) => React.ReactNode;
  backdrop?: (ring: Ring, page: any) => React.ReactNode; // behind a scrolling page
  names: (ring: Ring, k: number, m: number, i: number) => [string, string, string];
  onSeen: (ring: Ring) => void;
  finish: (active: boolean) => React.ReactNode;
  startAt?: (ring: Ring) => number;
};
type Props = { pack?: Pack; rings: Ring[]; start: number; startCard: number; onClose: () => void; onRapid?: () => void; onNext?: () => void; mode?: StoryMode };

export function ChapterViewer({ pack, rings, start, startCard, onClose, onRapid, onNext, mode }: Props) {
  useInviteBusy(true); // Phase 37b: never mid-story; an invitation raised now waits for the close
  const { width: W, height: H } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const still = useMotion().reduceMotion;
  const { seen, markSeen, streak } = useMarks();
  const ex = mode ? mode.exam : pack!.chapter.id.startsWith("neet-") ? "NEET" : "JEE";
  const P = mode?.tid ?? "chapter-story";
  const n = rings.length + 1; // the topics, then the finish card
  const [index, setIndex] = useState(start);
  // Where each topic stands: its first unseen card, decided once (the opening topic: the card asked for).
  const [pos, setPos] = useState<number[]>(() => rings.map((r, k) => (k === start ? startCard : mode ? mode.startAt?.(r) ?? 0 : Math.max(0, r.cards.findIndex((c) => !seen.includes(c.id))))));
  const [paused, setPaused] = useState(false), [held, setHeld] = useState(false);
  const [done, setDone] = useState<string | null>(null); // the "Topic done" chip's text while it shows
  const x = useSharedValue(start), at = useSharedValue(start), dy = useSharedValue(0), axis = useSharedValue(0);
  const enter = useSharedValue(0), chrome = useSharedValue(1), top = useSharedValue(0);
  const sx = useSharedValue(0), sy = useSharedValue(0);
  const { sheet, backdrop } = useSheetMotion(dy, enter, H);
  const ring = rings[index] ?? null;
  const i = ring ? Math.min(pos[index] ?? 0, ring.cards.length - 1) : 0;
  const card = ring?.cards[i] ?? null;

  useEffect(() => { enter.value = withTiming(1, { duration: 250, easing: Easing.out(Easing.poly(4)) }); }, [enter]);
  useEffect(() => { at.value = index; top.value = 0; }, [index, at, top]);

  const fullySeen = useCallback((r: Ring, extra?: string) => r.cards.every((c) => c.id === extra || seen.includes(c.id)), [seen]);
  // Iteration 97 (measured): while the cube turns, the incoming face is a 3D-rotated element; its tap area's box sits partly off
  // screen, so a tap at the screen's right edge landed on nothing (a 6 s stall per topic). During the turn one flat, invisible
  // tap layer takes the taps with the same semantics (left 30 % back, else next); it goes away when the turn settles.
  // Iteration 101 (measured with the tester's tap-through): who owns the tap. "layer" during the turn - the flat layer holds the tap
  // testID, so a tap point taken from its box is always on screen (the rotating card's box is partly off screen); "none" for a short
  // grace after the turn - the layer still takes taps but no element holds the testID, so a lookup waits; then "card".
  const [phase, setPhase] = useState<"layer" | "none" | "card">("card");
  const turning = phase !== "card";
  const turnT = useRef<ReturnType<typeof setTimeout> | null>(null), graceT = useRef<ReturnType<typeof setTimeout> | null>(null);
  const endTurn = useCallback(() => {
    if (turnT.current) clearTimeout(turnT.current);
    turnT.current = null;
    setPhase((p) => (p === "layer" ? "none" : p));
    if (graceT.current) clearTimeout(graceT.current);
    graceT.current = setTimeout(() => setPhase("card"), 100);
  }, []);
  const startTurn = useCallback(() => {
    if (graceT.current) clearTimeout(graceT.current);
    setPhase("layer");
    if (turnT.current) clearTimeout(turnT.current);
    turnT.current = setTimeout(endTurn, 600); // iteration 100: the spring is flat by ~0.3 s
  }, [endTurn]);
  useEffect(() => () => { if (turnT.current) clearTimeout(turnT.current); if (graceT.current) clearTimeout(graceT.current); }, []);
  // Iteration 100 (measured): the spring reports "finished" only when its energy is tiny, well after the face looks flat, so the layer
  // covered the card for the whole fallback. The turn now ends as soon as the face is within ~6 px of its place.
  // Within ~1.5 px it also lands exactly (the spring's sub-pixel tail kept the card "moving" for another second); never mid-drag.
  useAnimatedReaction(() => axis.value === 0 && Math.abs(x.value - at.value) < 0.004, (near, was) => {
    if (near && was === false) { x.value = at.value; runOnJS(endTurn)(); }
  }, [endTurn]);
  const go = useCallback((to: number, from?: string) => {
    if (to >= n || to < 0) { if (to >= n) onClose(); else x.value = withSpring(index, SPRING); return; }
    if (to !== index) {
      if (to === index + 1 && ring && from && !mode) {
        const k = rings.filter((r) => fullySeen(r, from)).length;
        setDone(`Topic done ✓ ${k} / ${rings.length}`);
      }
      setIndex(to); tapFeedback(); startTurn();
    }
    const end = (fin?: boolean) => { "worklet"; if (fin) runOnJS(endTurn)(); };
    x.value = still ? withTiming(to, { duration: 220, reduceMotion: ReduceMotion.Never }, end) : withSpring(to, SPRING, end);
  }, [n, index, onClose, x, still, ring, rings, fullySeen, mode, startTurn, endTurn]);
  useEffect(() => { if (!done) return; const t = setTimeout(() => setDone(null), 1600); return () => clearTimeout(t); }, [done]);
  // Iteration 96: the chip fades with a plain opacity value, not entering/exiting layout animations (an exiting view could take the tap).
  const doneO = useSharedValue(0);
  const [chip, setChip] = useState<string | null>(null); // the chip's text, kept through its 220 ms fade-out
  useEffect(() => {
    if (done) { setChip(done); doneO.value = still ? 1 : withTiming(1, { duration: 180 }); return; }
    doneO.value = still ? 0 : withTiming(0, { duration: 220 });
    const t = setTimeout(() => setChip(null), still ? 0 : 220);
    return () => clearTimeout(t);
  }, [done, still, doneO]);
  const doneStyle = useAnimatedStyle(() => ({ opacity: doneO.value }));

  const step = useCallback((dir: 1 | -1) => {
    if (!ring) { if (dir < 0) go(index - 1); return; } // on the finish card
    const next = i + dir;
    if (next >= ring.cards.length) { go(index + 1, card?.id); return; }
    if (next < 0) { go(index - 1); return; }
    setPos((p) => p.map((v, k) => (k === index ? next : v)));
  }, [ring, i, index, go, card]);
  const stepAt = useCallback((px: number) => step(px < W * 0.3 ? -1 : 1), [W, step]);

  // Seen after 2 s in front; the hidden 60 s moves on (paused by the button or a hold; reset by scrolling).
  const cardId = card?.id ?? "";
  const seenRef = useRef(mode?.onSeen); seenRef.current = mode?.onSeen;
  useEffect(() => {
    if (!cardId) return;
    const t = setTimeout(() => (seenRef.current && ring ? seenRef.current(ring) : markSeen(cardId, true)), SEEN_MS);
    return () => clearTimeout(t);
  }, [cardId, markSeen]); // eslint-disable-line react-hooks/exhaustive-deps
  // Phase 34h: today's 5th new card seen in here raises the tiny flame chip for 1.5 s.
  const doneAtOpen = useRef(streak.today_done);
  const [flameChip, setFlameChip] = useState(0);
  useEffect(() => {
    if (mode || !streak.today_done || doneAtOpen.current) return;
    doneAtOpen.current = true; setFlameChip(Math.max(1, streak.current));
  }, [streak.today_done, streak.current, mode]);
  useEffect(() => { if (!flameChip) return; const t = setTimeout(() => setFlameChip(0), 1500); return () => clearTimeout(t); }, [flameChip]);
  const timer = useRef<{ t: ReturnType<typeof setTimeout> | null; left: number; since: number; id: string }>({ t: null, left: AUTO_MS, since: 0, id: "" });
  const stepRef = useRef(step); stepRef.current = step;
  const arm = useCallback(() => {
    const tm = timer.current;
    if (tm.t) clearTimeout(tm.t);
    tm.since = Date.now();
    tm.t = setTimeout(() => { tm.t = null; stepRef.current(1); }, tm.left);
  }, []);
  const stop = useCallback(() => { const tm = timer.current; if (tm.t) { clearTimeout(tm.t); tm.t = null; tm.left = Math.max(0, tm.left - (Date.now() - tm.since)); } }, []);
  const running = !!card && !paused && !held;
  const ms = mode && card ? mode.autoMs(card) : AUTO_MS;
  useEffect(() => {
    const tm = timer.current;
    if (tm.id !== cardId) { tm.id = cardId; tm.left = ms; if (tm.t) { clearTimeout(tm.t); tm.t = null; } }
    if (running) arm(); else stop();
    return stop;
  }, [cardId, running, arm, stop, ms]);
  const resetOnScroll = useCallback(() => { timer.current.left = ms; if (running) arm(); }, [running, arm, ms]);

  const pan = Gesture.Pan().manualActivation(true)
    .onTouchesDown((e) => { const t = e.allTouches[0]; if (t) { sx.value = t.absoluteX; sy.value = t.absoluteY; } })
    .onTouchesMove((e, mgr) => {
      if (axis.value !== 0) return;
      const t = e.allTouches[0];
      if (!t) return;
      const ddx = t.absoluteX - sx.value, ddy = t.absoluteY - sy.value;
      if (Math.abs(ddx) > 14 && Math.abs(ddx) > Math.abs(ddy)) { axis.value = 1; mgr.activate(); }
      else if (ddy > 22 && ddy > Math.abs(ddx) && top.value <= 1) { axis.value = 2; mgr.activate(); }
      else if (Math.abs(ddy) > 14) mgr.fail(); // the long card scrolls
    })
    .onUpdate((e) => {
      if (axis.value === 1) {
        let t = at.value - e.translationX / W;
        if (t < 0) t *= 0.3; else if (t > n - 1) t = n - 1 + (t - n + 1) * 0.3;
        x.value = t;
      } else if (axis.value === 2) dy.value = Math.max(0, e.translationY);
    })
    .onEnd((e) => {
      if (axis.value === 1) {
        const from = at.value, moved = x.value - from;
        const to = e.velocityX < -500 || moved > 0.3 ? from + 1 : e.velocityX > 500 || moved < -0.3 ? from - 1 : from;
        if (to === from || to < 0 || to >= n) x.value = withSpring(from, SPRING);
        else runOnJS(go)(to);
      } else if (axis.value === 2) {
        if (e.translationY > 120 || e.velocityY > 900) runOnJS(onClose)();
        else dy.value = withSpring(0, SPRING);
      }
    })
    .onFinalize(() => { axis.value = 0; });

  useEffect(() => {
    if (Platform.OS !== "web" || typeof window === "undefined") return;
    const key = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
      else if (e.key === "ArrowRight") step(1);
      else if (e.key === "ArrowLeft") step(-1);
      else if (e.key === " ") setPaused((p) => !p);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [onClose, step]);

  const hold = useCallback((on: boolean) => { setHeld(on); chrome.value = withTiming(on ? 0 : 1, { duration: 150 }); }, [chrome]);
  const chromeStyle = useAnimatedStyle(() => ({ opacity: chrome.value }));
  const visible = [index - 1, index, index + 1].filter((k) => k >= 0 && k < n);
  const seenAll = pack ? pack.cards.filter((c) => seen.includes(c.id)).length : 0;

  return (
    <View testID={`${P}-viewer`} style={styles.root}>
      <Animated.View style={[StyleSheet.absoluteFill, { backgroundColor: BACKDROP }, backdrop]} />
      <Animated.View style={[styles.sheet, { backgroundColor: story.bg }, sheet]}>
        <ThemeContext.Provider value={STORY_THEME}>
          <LinearGradient pointerEvents="none" colors={[story.glow[ex], "transparent"]} style={[styles.glow, { height: insets.top + 150 }]} />
          <GestureDetector gesture={pan}>
            <View style={styles.fill}>
              {visible.map((k) => (
                <Face key={k} k={k} x={x} W={W} still={still} fade testID={`${P}-face-${k}`}>
                  {k < rings.length ? (
                    <TopicPage ring={rings[k]} k={k} m={rings.length} i={k === index ? i : Math.min(pos[k] ?? 0, rings[k].cards.length - 1)} active={k === index}
                      pack={pack} onTap={stepAt} onHold={hold} onScrolled={resetOnScroll} top={top} chrome={chromeStyle} mode={mode} turning={turning} />
                  ) : mode ? mode.finish(k === index) : (
                    <Finish active={k === index} still={still} seen={seenAll} total={pack!.cards.length} name={pack!.chapter.name} next={pack!.next?.name ?? null} onRapid={onRapid!} onNext={onNext!} />
                  )}
                </Face>
              ))}
              {/* flat, full-screen and always mounted (never detached mid-tap); it takes the taps only during a turn and passes them to the
                  card otherwise. Iteration 101: it keeps taking taps through a 100 ms grace after the turn (no element holds the testID then),
                  so a click resolved on it just as the turn ended still lands */}
              <Pressable testID={phase === "layer" ? `${P}-tap` : undefined} onPress={(e) => { tapLog(`layer-press-${phase}`, e.nativeEvent.pageX); stepAt(e.nativeEvent.pageX); }} accessibilityRole="none" pointerEvents={turning ? "auto" : "none"} style={styles.turnLayer} />
            </View>
          </GestureDetector>
          <Animated.View style={[styles.buttons, { top: insets.top + 18 }, chromeStyle]}>
            {card ? (
              <PressScale testID={`${P}-pause`} onPress={() => setPaused((p) => !p)} accessibilityRole="button" accessibilityLabel={paused ? "Play" : "Pause"} hitSlop={8} style={styles.btn}>
                {paused ? <Icon name="skip" size={20} color={story.palette.onSurface} /> : <PauseIcon />}
              </PressScale>
            ) : null}
            <PressScale testID={`${P}-close`} onPress={onClose} accessibilityRole="button" accessibilityLabel="Story band karo" hitSlop={8} style={styles.btn}>
              <Icon name="close" size={24} color={story.palette.onSurface} />
            </PressScale>
          </Animated.View>
          {flameChip ? <View pointerEvents="none" style={[styles.doneWrap, { top: insets.top + 132 }]}><StreakChip days={flameChip} still={still} /></View> : null}
          {chip ? (
            <Animated.View pointerEvents="none" style={[styles.doneWrap, { bottom: insets.bottom + 56 }, doneStyle]}>
              <View testID={done ? "chapter-story-done" : undefined} pointerEvents="none" style={[styles.done, { backgroundColor: story.chip, borderColor: story.chipRim }]}>
                <T variant="label" style={{ color: story.palette.text }}>{chip}</T>
              </View>
            </Animated.View>
          ) : null}
        </ThemeContext.Provider>
      </Animated.View>
    </View>
  );
}

const PauseIcon = () => (
  <View style={styles.pause}><View style={[styles.pauseBar, { backgroundColor: story.palette.onSurface }]} /><View style={[styles.pauseBar, { backgroundColor: story.palette.onSurface }]} /></View>
);

/** One topic's story: its segments, its name and the card in front (scrolls inside the face when long). */
// Iteration 101: opt-in tap log for checks (set globalThis.__wcTapLog = [] in the page); a no-op otherwise.
const tapLog = (ev: string, x?: number) => { const g = globalThis as { __wcTapLog?: unknown[] }; if (g.__wcTapLog) g.__wcTapLog.push([Date.now(), ev, x]); };

const TopicPage = memo(function TopicPage({ ring, k, m, i, active, pack, onTap, onHold, onScrolled, top, chrome, mode, turning }: {
  ring: Ring; k: number; m: number; i: number; active: boolean; pack?: Pack; onTap: (px: number) => void; onHold: (on: boolean) => void; onScrolled: () => void;
  top: SharedValue<number>; chrome: ReturnType<typeof useAnimatedStyle>; mode?: StoryMode; turning?: boolean;
}) {
  const P = mode?.tid ?? "chapter-story";
  const { width: W, height: H } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const { fav_cards, toggleCard } = useMarks();
  const card: WitCard | undefined = ring.cards[i];
  const cardW = Math.min(W - 24, W_MAX);
  const ref = useRef<React.ComponentRef<typeof ScrollView>>(null);
  const last = useRef(0), long = useRef(false);
  const [more, setMore] = useState(false);
  const [box, setBox] = useState({ view: 0, content: 0 });
  useEffect(() => { ref.current?.scrollTo({ y: 0, animated: false }); last.current = 0; }, [card?.id]);
  useEffect(() => { setMore(box.content > box.view + 8); }, [box]);
  const onScroll = (e: NativeSyntheticEvent<NativeScrollEvent>) => {
    const y = e.nativeEvent.contentOffset.y;
    if (active) top.value = y;
    if (Math.abs(y - last.current) > 24) { last.current = y; onScrolled(); }
    const end = y + e.nativeEvent.layoutMeasurement.height >= e.nativeEvent.contentSize.height - 24;
    if (end === more) setMore(!end);
  };
  const [chromeH, setChromeH] = useState(insets.top + 76); // the card starts under the bars and the names, however they wrap
  const segs = useMemo(() => ring.cards.map((c, j) => ({ id: c.id, on: j <= i })), [ring.cards, i]);
  const bleed = !!mode && !!card && mode.bleed(card);
  const names = mode ? mode.names(ring, k, m, i) : [`${ring.section ? `${ring.section} ` : ""}${ring.name}`, pack!.chapter.name, `Card ${i + 1} / ${ring.cards.length} · Topic ${k + 1} / ${m}`];
  // Iteration 96: every tap registers. The face may still be settling from the cube turn when the finger lands; a press the
  // responder cancels for that motion (no onPress, no long press, no drag) still counts as the same tap.
  const press = useRef({ t: 0, x: 0, y: 0, fired: false });
  const tapProps = {
    onPressIn: (e: any) => { tapLog("card-in", e.nativeEvent.pageX); press.current = { t: Date.now(), x: e.nativeEvent.pageX, y: e.nativeEvent.pageY, fired: false }; },
    onPress: (e: any) => { tapLog("card-press", e.nativeEvent.pageX); press.current.fired = true; onTap(e.nativeEvent.pageX); },
    onLongPress: () => { press.current.fired = true; long.current = true; onHold(true); }, delayLongPress: 260,
    onPressOut: (e: any) => {
      tapLog("card-out", e?.nativeEvent?.pageX);
      if (long.current) { long.current = false; onHold(false); return; }
      const p = press.current, ex = e?.nativeEvent?.pageX ?? p.x, ey = e?.nativeEvent?.pageY ?? p.y;
      if (p.t && !p.fired && Date.now() - p.t < 260 && Math.abs(ex - p.x) < 10 && Math.abs(ey - p.y) < 10) {
        setTimeout(() => { if (!press.current.fired && press.current.t === p.t) { press.current.fired = true; onTap(p.x); } }, 0);
      }
    },
    pressRetentionOffset: { top: H, bottom: H, left: W, right: W }, accessibilityRole: "none" as const };
  // Iteration 96: the next 3 cards' figures are fetched ahead, so fast taps never show a grey placeholder.
  useEffect(() => {
    if (!active) return;
    // Phase 76 (REQ-7614): a key-fact face is drawn live, so its image is never fetched ahead
    const urls = ring.cards.slice(i + 1, i + 4).filter((c) => !faceSpec(c.figure)).map((c) => c.figure?.url).filter((u): u is string => !!u);
    if (urls.length) Image.prefetch(urls, "memory-disk").catch(() => {});
  }, [active, ring.cards, i]);
  return (
    <View testID={`${P}-topic-${ring.key}`} style={styles.fill}>
      {mode && card && !bleed ? mode.backdrop?.(ring, card) : null}
      {bleed ? (
        <Pressable testID={active && !turning ? `${P}-tap` : undefined} {...tapProps} style={StyleSheet.absoluteFill}>
          {mode!.render(card, { width: W, active, ring })}
        </Pressable>
      ) : <ScrollView ref={ref} style={styles.fill} contentContainerStyle={{ paddingTop: chromeH + 8, paddingBottom: insets.bottom + 40, minHeight: H }} showsVerticalScrollIndicator={false}
        onScroll={onScroll} scrollEventThrottle={64} onLayout={(e) => { const v = e.nativeEvent.layout.height; setBox((b) => (b.view === v ? b : { ...b, view: v })); }}
        onContentSizeChange={(_, h) => setBox((b) => (b.content === h ? b : { ...b, content: h }))}>
        <Pressable testID={active && !turning ? `${P}-tap` : undefined} {...tapProps} style={styles.tapArea}>
          {card && mode ? mode.render(card, { width: cardW, active, ring }) : card ? (
            <WitCardView bare card={card} glyphs={pack!.glyphs} subtopic={undefined} width={cardW} index={i + 1} total={ring.cards.length}
              starred={fav_cards.includes(card.id)} onStar={() => toggleCard(card.id)} />
          ) : null}
        </Pressable>
      </ScrollView>}
      {more && !bleed ? (
        <View pointerEvents="none" style={styles.fadeWrap}>
          <LinearGradient colors={["transparent", story.bg]} style={styles.fade} />
          <View testID={active ? `${P}-scroll-hint` : undefined} style={[styles.hint, { bottom: insets.bottom + 12, backgroundColor: story.chip, borderColor: story.chipRim }]}>
            <T variant="caption" style={{ color: story.palette.textSecondary }}>Scroll</T>
            <View style={{ transform: [{ rotate: "90deg" }] }}><Icon name="chevronRight" size={12} color={story.palette.textSecondary} /></View>
          </View>
        </View>
      ) : null}
      {mode ? <LinearGradient colors={[...story.chromeScrim]} style={[styles.chromeScrim, { height: insets.top + 150 }]} pointerEvents="none" /> : null}
      <Animated.View pointerEvents="none" onLayout={(e) => { const h = Math.round(e.nativeEvent.layout.height); if (Math.abs(h - chromeH) > 1) setChromeH(h); }} style={[styles.chrome, { paddingTop: insets.top + 8 }, chrome]}>
        <View testID={active ? `${P}-segments` : undefined} style={styles.segs}>
          {segs.map((s, j) => <View key={s.id} testID={active ? `${P}-seg-${j}` : undefined} style={[styles.seg, { backgroundColor: s.on ? story.seg.done : story.seg.next }, s.on ? styles.segLit : null]} />)}
        </View>
        <View style={styles.names}>
          <T testID={active ? `${P}-topic` : undefined} variant="label" style={{ color: story.palette.text }}>{names[0]}</T>
          <T testID={active ? `${P}-chapter` : undefined} variant="caption" style={{ color: mode ? story.palette.textSecondary : story.palette.textTertiary }}>{names[1]}</T>
          <T testID={active ? `${P}-place` : undefined} variant="caption" style={{ color: mode ? story.palette.textSecondary : story.palette.textTertiary }}>{names[2]}</T>
        </View>
      </Animated.View>
    </View>
  );
});

/** The calm finish card: the chapter's seen count, a soft pearl shimmer, a light confetti burst, and the two ways on. */
function Finish({ active, still, seen, total, name, next, onRapid, onNext }: { active: boolean; still: boolean; seen: number; total: number; name: string; next: string | null; onRapid: () => void; onNext: () => void }) {
  const insets = useSafeAreaInsets();
  const sweep = useSharedValue(0);
  useEffect(() => { if (active && !still) sweep.value = withDelay(250, withTiming(1, { duration: 1600, easing: Easing.inOut(Easing.quad) })); }, [active, still, sweep]);
  const shine = useAnimatedStyle(() => ({ opacity: sweep.value > 0 && sweep.value < 1 ? 1 : 0, transform: [{ translateX: -260 + sweep.value * 520 }, { rotate: "18deg" }] }));
  return (
    <View testID={active ? "chapter-story-finish" : undefined} style={[styles.finish, { paddingBottom: insets.bottom + 24 }]}>
      {active && !still ? <Confetti /> : null}
      <View style={[styles.finishCard, { borderColor: story.chipRim, backgroundColor: story.chip }]}>
        <Animated.View pointerEvents="none" style={[styles.shine, shine]}><LinearGradient colors={["transparent", story.shimmer, "transparent"]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 0 }} style={StyleSheet.absoluteFill} /></Animated.View>
        <Icon name="sparkle" size={26} color={story.palette.text} />
        <T testID="chapter-story-finish-title" variant="title" style={{ color: story.palette.text, textAlign: "center" }}>Chapter complete</T>
        <T testID="chapter-story-finish-seen" variant="callout" style={{ color: story.palette.textSecondary, textAlign: "center" }}>{`${name} · ${seen} / ${total} seen`}</T>
      </View>
      <View style={styles.finishButtons}>
        <PrimaryButton testID="chapter-story-rapid" label="Is chapter ka Rapid Fire" onPress={onRapid} arrow glow />
        {next ? (
          <PressScale testID="chapter-story-next-chapter" onPress={onNext} accessibilityRole="button" accessibilityLabel={`Agla chapter: ${next}`} style={[styles.cta2, { borderColor: story.chipRim, backgroundColor: story.chip }]}>
            <T variant="label" style={{ color: story.palette.text }}>Agla chapter</T>
            <Icon name="arrowRight" size={18} color={story.palette.text} />
          </PressScale>
        ) : null}
      </View>
    </View>
  );
}

const BITS = Array.from({ length: 18 }, (_, k) => ({ a: (k / 18) * Math.PI * 2 + (k % 3) * 0.2, d: 90 + (k % 5) * 26, s: 5 + (k % 3) * 2, c: water.confetti[k % water.confetti.length] }));
function Confetti() {
  const t = useSharedValue(0);
  useEffect(() => { t.value = withTiming(1, { duration: 1400, easing: Easing.out(Easing.quad) }); }, [t]);
  return <View pointerEvents="none" style={styles.confetti}>{BITS.map((b, k) => <Bit key={k} b={b} t={t} />)}</View>;
}
function Bit({ b, t }: { b: (typeof BITS)[number]; t: SharedValue<number> }) {
  const style = useAnimatedStyle(() => ({
    opacity: t.value < 0.75 ? 1 : (1 - t.value) * 4,
    transform: [{ translateX: Math.cos(b.a) * b.d * t.value }, { translateY: Math.sin(b.a) * b.d * t.value + 60 * t.value * t.value }, { rotate: `${t.value * 240}deg` }],
  }));
  return <Animated.View style={[styles.bit, { width: b.s, height: b.s * 1.6, backgroundColor: b.c }, style]} />;
}

const styles = StyleSheet.create({
  turnLayer: { position: "absolute", top: 0, left: 0, right: 0, bottom: 0, zIndex: 3 }, // above the two turning faces (zIndex 1-2), below the chrome
  root: { flex: 1 },
  sheet: { flex: 1, overflow: "hidden" },
  fill: { flex: 1 },
  glow: { position: "absolute", left: 0, right: 0, top: 0 },
  tapArea: { flexGrow: 1, alignItems: "center" },
  chromeScrim: { position: "absolute", left: 0, right: 0, top: 0 }, // story mode: the names stay readable over photos
  chrome: { position: "absolute", left: 0, right: 0, top: 0, paddingHorizontal: 12, gap: 10 },
  segs: { flexDirection: "row", gap: 4 },
  seg: { flex: 1, height: 3, borderRadius: 2 },
  segLit: { boxShadow: "0 0 6px rgba(255,255,255,0.55)" }, // Phase 63b: the filled progress glows like lit glass
  names: { minHeight: 40, justifyContent: "center", paddingRight: 100 },
  buttons: { position: "absolute", right: 6, flexDirection: "row", gap: 2 },
  // Phase 63b: the pause / close controls as glossy glass droplets (same 44 pt box, same tap zone)
  btn: { width: 44, height: 44, alignItems: "center", justifyContent: "center", borderRadius: 22, backgroundColor: "rgba(255,255,255,0.1)", borderWidth: 1, borderColor: "rgba(255,255,255,0.26)",
    boxShadow: "inset 0 1.5px 0 rgba(255,255,255,0.55), inset 0 -6px 10px -6px rgba(255,255,255,0.25), 0 4px 12px rgba(0,0,0,0.35)" },
  pause: { flexDirection: "row", gap: 4 },
  pauseBar: { width: 4, height: 16, borderRadius: 1.5 },
  fadeWrap: { position: "absolute", left: 0, right: 0, bottom: 0, height: 120, alignItems: "center" },
  fade: { position: "absolute", left: 0, right: 0, top: 0, bottom: 0 },
  hint: { position: "absolute", flexDirection: "row", alignItems: "center", gap: 6, paddingHorizontal: 12, minHeight: 28, borderRadius: 14, borderWidth: 1 },
  doneWrap: { position: "absolute", left: 0, right: 0, alignItems: "center" },
  done: { paddingHorizontal: 18, minHeight: 40, borderRadius: 20, borderWidth: 1, justifyContent: "center" },
  finish: { flex: 1, justifyContent: "center", paddingHorizontal: 20, gap: 24 },
  finishCard: { borderRadius: 26, borderWidth: 1, paddingVertical: 32, paddingHorizontal: 20, alignItems: "center", gap: 10, overflow: "hidden" },
  shine: { position: "absolute", top: -40, bottom: -40, width: 120 },
  finishButtons: { gap: 10 },
  cta2: { minHeight: 48, borderRadius: 24, borderWidth: 1, flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 8, paddingHorizontal: 24 },
  confetti: { position: "absolute", left: "50%", top: "38%", width: 0, height: 0 },
  bit: { position: "absolute", borderRadius: 1.5 },
});
