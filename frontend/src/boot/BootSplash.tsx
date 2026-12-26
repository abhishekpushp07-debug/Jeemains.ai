// Phase 75 (was 73a): the first-open hand-off with the owner's ruby logo.
// A layer identical to the splash sits over the app: the flat gold-peach colour, the gold-glow art (the owner's art
// with the word and caption lifted out, covering the screen), his "— WITCARDS —" caption and the ruby wordmark, where the
// native splash / the web page's HTML splash put it. Once the first screen is up it settles in ≤ 600 ms: on Home the
// ruby word glides and shrinks into the header wordmark while the gold glow dissolves into the theme background;
// on the chooser or a deep link it all fades. Reduce Motion: a plain fade. It never takes touches (Q-7301).
// Phones run it on the UI thread (Reanimated); the web uses CSS transitions (the compositor plays them even while
// Home's first work keeps the page's thread busy).
import { Image as ExpoImage } from "expo-image";
import { usePathname } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { Image, Platform, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Easing, ReduceMotion, runOnJS, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";

import { getHeaderTarget, onHeaderTarget, showHeaderWordmark, type Rect } from "@/src/boot/handoff";
import { useMotion } from "@/src/motion/MotionProvider";
import { usePrefs } from "@/src/prefs/PrefsProvider";

/** The flat gold-peach of the owner's art (median of its outer ring); also app.json's splash and index.html. */
export const SPLASH_GOLD = "#FBC28D";
const WEB = Platform.OS === "web";
// Geometry (dp), all from the art: 1504×1680, the word's box at (127, 648) 1264×424. The word is centred on screen.
const WORD_W = 303;
const K = WORD_W / 1264;
const WORD_H = 424 * K;
const PLATE_ASPECT = 1680 / 1504; // the glow plate (the art without the word and caption) covers the screen
// The caption "— WITCARDS —" sits where the art has it: its box at (509, 1046) 643×56, relative to the word's centre.
const CAP_W = 643 * K;
const CAP_H = 56 * K;
const CAP_DX = (509 - 759) * K;
const CAP_DY = (1046 - 860) * K;
// The native splash shows the word at app.json's imageWidth: Android 12+ fits it inside its 192 dp icon circle.
const NATIVE_W = Platform.OS === "android" ? 180 : WORD_W;
const GLOW = WEB ? { uri: "/brand/splash-glow.webp" } : require("../../assets/images/brand/splash-glow.webp");
const WORD = WEB ? { uri: "/brand/wordmark.png" } : require("../../assets/images/brand/wordmark.png");
const CAPTION = WEB ? { uri: "/brand/splash-caption.png" } : require("../../assets/images/brand/splash-caption.png");
// Budget (REQ-7508): gone ≤ 600 ms after the first screen's first render. Phase 106 part 2 (CTO): the flight is
// ≤ 250 ms on a cold start and skipped on a warm one (web: the app's code came from the browser cache).
const SETTLE = 240;
const VEIL = 200;
const FADE = 400; // chooser / deep link
const PLAIN = 300; // Reduce Motion
const BLOOM = 240; // phones: the native splash (flat colour + word) blooms into the full glow art
const UNMOUNT_PAD = 20;
let played = false; // once per launch
const LANDMARK: Record<string, string[]> = { "/home": ["home-screen", "home-logo"], "/choose": ["chooser-screen"] };
const inPage = (ids: string[]) => ids.every((id) => document.querySelector(`[data-testid="${id}"]`));
const warmOnWeb = () => {
  try {
    const code = performance.getEntriesByType("resource").find((e) => /\/entry-[^/]*\.js/.test(e.name)) as PerformanceResourceTiming | undefined;
    return !!code && code.transferSize === 0 && code.decodedBodySize > 0;
  } catch { return false; }
};
const reducedOnWeb = () => WEB && typeof window !== "undefined" && !!window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;

type Mode = "fly" | "fade" | "plain";
type Plan = { mode: Mode; dx: number; dy: number; k: number };

/** Where the word flies: the header wordmark's centre and size, relative to the splash word (screen centre). */
function planFor(mode: Mode, t: Rect | null, width: number, height: number): Plan {
  if (mode !== "fly" || !t) return { mode: mode === "fly" ? "fade" : mode, dx: 0, dy: 0, k: 1 };
  return { mode, dx: t.x + t.w / 2 - width / 2, dy: t.y + t.h / 2 - height / 2, k: t.w / WORD_W };
}

export function BootSplash() {
  const { ready } = usePrefs();
  // The start route ("/") only decides where to go; the hand-off waits for the real first screen.
  const path = usePathname();
  const { reduceMotion } = useMotion();
  const [done, setDone] = useState(played);
  const [go, setGo] = useState(false);
  const landed = ready && path !== "/";
  useEffect(() => {
    if (!landed || done || go) return;
    played = true;
    if (!WEB) setGo(true);
  }, [landed, done, go]);
  const finish = () => { showHeaderWordmark(); setDone(true); };
  if (done) return null;
  const mode: Mode = reduceMotion || reducedOnWeb() ? "plain" : path === "/home" ? "fly" : "fade";
  if (WEB) return <WebLayer armed={landed} landmark={LANDMARK[path]} mode={mode} onDone={finish} />;
  return <NativeLayer go={go} mode={mode} onDone={finish} />;
}

type ShellProps = { veil?: object; word?: object; glow?: object; refs?: { veil: NodeRef; word: NodeRef }; onLoad?: () => void };
type NodeRef = React.RefObject<React.ComponentRef<typeof View> | null>;

/** The splash picture. Laid out exactly like public/index.html's #boot-splash. */
function Shell({ veil, word, glow, refs, onLoad }: ShellProps) {
  const { width, height } = useWindowDimensions();
  const AV = WEB ? View : Animated.View;
  const cx = width / 2, cy = height / 2;
  const pw = Math.max(width, height / PLATE_ASPECT);
  const ph = pw * PLATE_ASPECT;
  return (
    <View testID="boot-splash" pointerEvents="none" accessibilityElementsHidden importantForAccessibility="no-hide-descendants" aria-hidden style={[StyleSheet.absoluteFill, styles.top]}>
      <AV ref={refs?.veil as never} style={[StyleSheet.absoluteFill, styles.gold, veil]}>
        <AV style={[StyleSheet.absoluteFill, glow]}>
          <ExpoImage testID="boot-splash-glow" source={GLOW} onLoad={onLoad} style={[styles.abs, { left: cx - pw / 2, top: cy - ph / 2, width: pw, height: ph }]} contentFit="fill" transition={0} />
          <Image testID="boot-splash-caption" source={CAPTION} onLoad={onLoad} fadeDuration={0} resizeMode="contain" style={[styles.abs, { left: cx + CAP_DX, top: cy + CAP_DY, width: CAP_W, height: CAP_H }]} />
        </AV>
      </AV>
      <AV ref={refs?.word as never} style={[styles.abs, { left: cx - WORD_W / 2, top: cy - WORD_H / 2, width: WORD_W, height: WORD_H }, word]}>
        <Image testID="boot-splash-word" source={WORD} onLoad={onLoad} style={StyleSheet.absoluteFill} resizeMode="contain" fadeDuration={0} />
      </AV>
    </View>
  );
}

function NativeLayer({ go, mode, onDone }: { go: boolean; mode: Mode; onDone: () => void }) {
  const { width, height } = useWindowDimensions();
  const bloom = useSharedValue(0);
  const veil = useSharedValue(1);
  const fly = useSharedValue(0);
  const wordOpacity = useSharedValue(1);
  const plan = useSharedValue<Plan>({ mode: "fade", dx: 0, dy: 0, k: 1 });
  // From the native splash (flat colour + the word at its native width) into the full glow art.
  useEffect(() => { bloom.value = withTiming(1, { duration: BLOOM, easing: Easing.out(Easing.quad), reduceMotion: ReduceMotion.Never }); }, [bloom]);
  useEffect(() => {
    if (!go) return;
    let started = false;
    const finish = (ok?: boolean) => {
      "worklet";
      if (ok) runOnJS(onDone)();
    };
    const start = () => {
      if (started) return;
      started = true;
      const p = planFor(mode, getHeaderTarget(), width, height);
      plan.value = p;
      const never = ReduceMotion.Never;
      if (p.mode === "fly") {
        fly.value = withTiming(1, { duration: SETTLE, easing: Easing.bezier(0.22, 0.8, 0.24, 1), reduceMotion: never }, finish);
        veil.value = withTiming(0, { duration: VEIL, easing: Easing.out(Easing.quad), reduceMotion: never });
      } else {
        const d = p.mode === "plain" ? PLAIN : FADE;
        showHeaderWordmark(); // nothing flies: the header word (if any) is simply under the fade
        veil.value = withTiming(0, { duration: d, reduceMotion: never }, finish);
        wordOpacity.value = withTiming(0, { duration: d, reduceMotion: never });
      }
    };
    // Home reports where its header word sits a frame after it lays out; wait for it briefly.
    if (mode !== "fly" || getHeaderTarget()) { start(); return; }
    const off = onHeaderTarget(() => { if (getHeaderTarget()) start(); });
    const t = setTimeout(start, 300);
    return () => { off(); clearTimeout(t); };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- plays once, when `go` turns on
  }, [go]);
  const native0 = NATIVE_W / WORD_W;
  const glowStyle = useAnimatedStyle(() => ({ opacity: bloom.value }));
  const veilStyle = useAnimatedStyle(() => ({ opacity: veil.value }));
  const wordStyle = useAnimatedStyle(() => {
    const p = plan.value;
    const s = (native0 + (1 - native0) * bloom.value) * (1 + (p.k - 1) * fly.value);
    return { opacity: wordOpacity.value, transform: [{ translateX: p.dx * fly.value }, { translateY: p.dy * fly.value }, { scale: s }] };
  });
  return <Shell veil={veilStyle} glow={glowStyle} word={wordStyle} />;
}

/** Web: the first screen's code can still be downloading (lazy routes), so the settle waits for its landmark (Home
 *  and its header word, or the chooser; at most 3 s). A MutationObserver sees it in the same task as that first
 *  render; the header word's rectangle is read from the page and the transitions are set straight on the DOM nodes,
 *  so the settle starts on the first screen's first painted frame. */
function WebLayer({ armed, landmark, mode, onDone }: { armed: boolean; landmark?: string[]; mode: Mode; onDone: () => void }) {
  const veilRef = useRef<React.ComponentRef<typeof View>>(null);
  const wordRef = useRef<React.ComponentRef<typeof View>>(null);
  const loaded = useRef(0);
  // This layer looks exactly like the page's HTML splash; swap once its three pictures are decoded (or after 1.5 s).
  const dropHtml = () => document.getElementById("boot-splash")?.remove();
  const onLoad = () => { loaded.current += 1; if (loaded.current >= 3) requestAnimationFrame(dropHtml); };
  useEffect(() => {
    if (typeof document === "undefined") return;
    const t = setTimeout(dropHtml, 1500);
    return () => clearTimeout(t);
  }, []);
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
      dropHtml();
      if (warmOnWeb()) { showHeaderWordmark(); onDone(); return; } // warm start: Home is simply there
      const el = document.querySelector('[data-testid="home-logo"]');
      const r = el?.getBoundingClientRect();
      const p = planFor(mode, r && r.width > 0 ? { x: r.left, y: r.top, w: r.width, h: r.height } : null, window.innerWidth, window.innerHeight);
      const veil = veilRef.current as unknown as HTMLElement | null;
      const word = wordRef.current as unknown as HTMLElement | null;
      veil?.getBoundingClientRect(); // the start values are computed, so the transitions always play
      if (p.mode === "fly") {
        if (veil) { veil.style.transition = `opacity ${VEIL}ms cubic-bezier(0.25,0.46,0.45,0.94)`; veil.style.opacity = "0"; }
        if (word) { word.style.transition = `transform ${SETTLE}ms cubic-bezier(0.22,0.8,0.24,1)`; word.style.transform = `translate(${p.dx}px, ${p.dy}px) scale(${p.k})`; }
        end = setTimeout(onDone, SETTLE + UNMOUNT_PAD);
      } else {
        const d = p.mode === "plain" ? PLAIN : FADE;
        showHeaderWordmark();
        for (const n of [veil, word]) if (n) { n.style.transition = `opacity ${d}ms linear`; n.style.opacity = "0"; }
        end = setTimeout(onDone, d + UNMOUNT_PAD);
      }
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
  return <Shell refs={{ veil: veilRef, word: wordRef }} onLoad={onLoad} />;
}

const styles = StyleSheet.create({
  top: { zIndex: 1000, elevation: 1000, overflow: "hidden" },
  gold: { backgroundColor: SPLASH_GOLD },
  abs: { position: "absolute" },
});
