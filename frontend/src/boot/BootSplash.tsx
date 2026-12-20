// Phase 73a: the first-open hand-off. A layer identical to the splash (native splash screen / the web page's
// HTML splash) sits over the app; once the first screen is up it settles: the orb glides down into the Quiz portal
// and shrinks to its size while the navy veil fades (≤ 600 ms). Reduce Motion: a plain fade. It never takes
// touches, so Home is interactive the moment it paints (Q-7301).
// Phones run it on the UI thread (Reanimated); the web uses CSS transitions, which the browser's compositor plays
// smoothly even while the page's thread is still busy with Home's first work.
import { usePathname } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { Image, Platform, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Easing, ReduceMotion, runOnJS, useAnimatedStyle, useSharedValue, withDelay, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useMotion } from "@/src/motion/MotionProvider";
import { TAB_BAR_GAP, usePhoenixSize } from "@/src/nav/tabSpace";
import { usePrefs } from "@/src/prefs/PrefsProvider";

/** The splash's aurora navy, sampled from the master art (also in app.json and public/index.html). */
export const SPLASH_NAVY = "#0B1036";
const WEB = Platform.OS === "web";
// Web: the same file the HTML splash shows (already in the browser cache). Phones: the splash screen's own image.
const SOURCE = WEB ? { uri: "/splash-orb.png" } : require("../../assets/images/adaptive-icon.png");
const BOX = WEB ? 260 : 288; // = the HTML splash's <img> width / the native splash's imageWidth
const ORB = BOX * (WEB ? 0.7 : 0.57); // the orb's diameter inside that image
// Budget (REQ-7304): the layer is gone ≤ 600 ms after Home's first render: it starts on that frame (no delay),
// settles in 460 ms and unmounts 20 ms later.
const DELAY = 0;
const SETTLE = 460;
const VEIL = 360;
const FADE = 150; // the orb melts into the portal over the settle's last 150 ms
const PLAIN = 260; // Reduce Motion fade
const UNMOUNT_PAD = 20;
// The Quiz portal's centre above the screen's bottom edge (GlassTabBar: item padding 9 + label 14 + gaps 3 + 3; measured).
const PORTAL_LIFT = 29;
let played = false; // once per launch
const LANDMARK: Record<string, string[]> = { "/home": ["home-screen", "tab-quiz-orb"], "/choose": ["chooser-screen"] };
const inPage = (ids: string[]) => ids.every((id) => document.querySelector(`[data-testid="${id}"]`));

const reducedOnWeb = () => WEB && typeof window !== "undefined" && !!window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

export function BootSplash() {
  const { ready } = usePrefs();
  // The start route ("/") only decides where to go; the hand-off waits for the real first screen (Home, the chooser
  // or a deep link) so the veil never lifts over an empty frame.
  const path = usePathname();
  const { reduceMotion } = useMotion();
  const { height } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const portal = usePhoenixSize();
  const [done, setDone] = useState(played);
  const [go, setGo] = useState(false);

  // This layer looks exactly like the page's HTML splash, so the HTML one can go as soon as this one is painted.
  useEffect(() => {
    if (!WEB || typeof document === "undefined") return;
    const id = requestAnimationFrame(() => document.getElementById("boot-splash")?.remove());
    return () => cancelAnimationFrame(id);
  }, []);

  const landed = ready && path !== "/";
  // Phones: start as soon as the first screen is routed (Reanimated plays on the UI thread).
  useEffect(() => {
    if (!landed || done || go) return;
    played = true;
    if (!WEB) setGo(true);
  }, [landed, done, go]);

  if (done) return null;
  // Home: into the Quiz portal. Elsewhere (the chooser, a deep link) there is no portal, so the orb swells and fades.
  const toQuiz = path === "/home";
  const move = {
    plain: reduceMotion || reducedOnWeb(),
    dy: toQuiz ? height / 2 - (Math.max(insets.bottom, TAB_BAR_GAP) + PORTAL_LIFT + portal / 2) : 0,
    scale: toQuiz ? portal / ORB : 1.12,
  };
  if (WEB) return <WebLayer armed={landed} landmark={LANDMARK[path]} move={move} onDone={() => setDone(true)} />;
  return <NativeLayer go={go} move={move} onDone={() => setDone(true)} />;
}

type Move = { plain: boolean; dy: number; scale: number };
type NodeRef = React.RefObject<React.ComponentRef<typeof View> | null>;

function Shell({ veil, orb, veilRef, orbRef }: { veil?: object; orb?: object; veilRef?: NodeRef; orbRef?: NodeRef }) {
  const AV = WEB ? View : Animated.View;
  return (
    <View testID="boot-splash" pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" aria-hidden style={[StyleSheet.absoluteFill, styles.center]}>
      <AV ref={veilRef as never} style={[StyleSheet.absoluteFill, styles.veil, veil]} />
      <AV ref={orbRef as never} style={[styles.box, orb]}>
        <Image testID="boot-splash-orb" source={SOURCE} style={styles.box} fadeDuration={0} />
      </AV>
    </View>
  );
}

function NativeLayer({ go, move, onDone }: { go: boolean; move: Move; onDone: () => void }) {
  const veil = useSharedValue(1);
  const fly = useSharedValue(0);
  const orbOpacity = useSharedValue(1);
  useEffect(() => {
    if (!go) return;
    const finish = (ok?: boolean) => {
      "worklet";
      if (ok) runOnJS(onDone)();
    };
    if (move.plain) {
      // A plain fade. ReduceMotion.Never: Reanimated would otherwise skip it to the end (a hard cut).
      const fade = { duration: PLAIN, reduceMotion: ReduceMotion.Never };
      veil.value = withDelay(DELAY, withTiming(0, fade, finish), ReduceMotion.Never);
      orbOpacity.value = withDelay(DELAY, withTiming(0, fade), ReduceMotion.Never);
      return;
    }
    fly.value = withDelay(DELAY, withTiming(1, { duration: SETTLE, easing: Easing.bezier(0.22, 0.8, 0.24, 1) }));
    veil.value = withDelay(DELAY, withTiming(0, { duration: VEIL, easing: Easing.out(Easing.quad) }));
    orbOpacity.value = withDelay(DELAY + SETTLE - FADE, withTiming(0, { duration: FADE }, finish));
    // eslint-disable-next-line react-hooks/exhaustive-deps -- plays once, when `go` turns on
  }, [go]);
  const { dy, scale } = move;
  const veilStyle = useAnimatedStyle(() => ({ opacity: veil.value }));
  const orbStyle = useAnimatedStyle(() => ({ opacity: orbOpacity.value, transform: [{ translateY: fly.value * dy }, { scale: 1 + (scale - 1) * fly.value }] }));
  return <Shell veil={veilStyle} orb={orbStyle} />;
}

/** Web: the first screen's code can still be downloading (lazy routes), so the settle waits for its landmark (Home
 *  and the Quiz portal the orb flies into, or the chooser; at most 3 s). A MutationObserver sees it in the same task
 *  as Home's first render, and the transitions are set straight on the two DOM nodes (no React re-render), so the
 *  settle starts on Home's first painted frame. CSS transitions run on the compositor, so Home's own start-up work
 *  cannot stall them. */
function WebLayer({ armed, landmark, move, onDone }: { armed: boolean; landmark?: string[]; move: Move; onDone: () => void }) {
  const veilRef = useRef<React.ComponentRef<typeof View>>(null);
  const orbRef = useRef<React.ComponentRef<typeof View>>(null);
  const moveRef = useRef(move);
  moveRef.current = move;
  useEffect(() => {
    if (!armed || typeof document === "undefined") return;
    played = true;
    let started = false;
    let end: ReturnType<typeof setTimeout> | undefined;
    let mo: MutationObserver | undefined;
    const start = () => {
      if (started) return;
      started = true;
      mo?.disconnect();
      const m = moveRef.current;
      const veil = veilRef.current as unknown as HTMLElement | null;
      const orb = orbRef.current as unknown as HTMLElement | null;
      veil?.getBoundingClientRect(); // the start values are computed, so the transition always plays
      if (veil) {
        veil.style.transition = m.plain ? `opacity ${PLAIN}ms linear` : `opacity ${VEIL}ms cubic-bezier(0.25,0.46,0.45,0.94)`;
        veil.style.opacity = "0";
      }
      if (orb) {
        orb.style.transition = m.plain ? `opacity ${PLAIN}ms linear` : `transform ${SETTLE}ms cubic-bezier(0.22,0.8,0.24,1), opacity ${FADE}ms linear ${SETTLE - FADE}ms`;
        if (!m.plain) orb.style.transform = `translateY(${m.dy}px) scale(${m.scale})`;
        orb.style.opacity = "0";
      }
      end = setTimeout(onDone, (m.plain ? PLAIN : SETTLE) + UNMOUNT_PAD);
    };
    const fallback = setTimeout(start, 3000);
    if (!landmark || inPage(landmark)) start();
    else {
      mo = new MutationObserver(() => { if (inPage(landmark)) start(); });
      mo.observe(document.body, { childList: true, subtree: true });
    }
    return () => { mo?.disconnect(); clearTimeout(fallback); clearTimeout(end); };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- arms once; the landmark is read when it arms
  }, [armed]);
  return <Shell veilRef={veilRef} orbRef={orbRef} />;
}

const styles = StyleSheet.create({
  center: { alignItems: "center", justifyContent: "center", zIndex: 1000, elevation: 1000 },
  veil: { backgroundColor: SPLASH_NAVY },
  box: { width: BOX, height: BOX },
});
