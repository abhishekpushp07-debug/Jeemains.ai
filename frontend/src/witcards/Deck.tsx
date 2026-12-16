// Phase 59 (REQ-1242, REQ-1243): the Tinder-style deck. Swipe RIGHT = NEXT, LEFT = PREVIOUS. A throw past 30 % of the
// width (or a flick) sends the card off with up to +-12 deg of rotation while the card behind rises from 0.94; short of
// that it springs back, and at either end it rubber-bands. Reanimated + Gesture Handler (UI thread); only the previous,
// current and next cards are mounted (plus the one flying out); a haptic tick on native; <- -> buttons (and the arrow
// keys on web) do the same.
// Speed (Q-560): the card behind keeps its React instance when it becomes the top card (stable keys, the role is only
// a style), and the new index is committed at release while the old card flies out on its own layer.
import { type ReactNode, useCallback, useEffect, useLayoutEffect, useState } from "react";
import { Platform, StyleSheet, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import Animated, { interpolate, runOnJS, useAnimatedStyle, useReducedMotion, useSharedValue, withSpring, withTiming } from "react-native-reanimated";

import { tapFeedback } from "@/src/glass/Glass";
import { Balloon } from "./Balloon";
import type { Hue } from "@/src/theme";

export const THROW = 0.3, FLICK = 800, TILT = 12, BEHIND = 0.94, RUBBER = 0.25, FLY_MS = 180;
const tilt = (x: number, w: number) => {
  "worklet";
  return `${interpolate(x, [-w, 0, w], [-TILT, 0, TILT], "clamp")}deg`;
};

type Props = { n: number; at: number; onAt: (i: number) => void; w: number; h: number; hue: Hue; render: (i: number, active: boolean) => ReactNode; actions?: ReactNode };

export function Deck({ n, at, onAt, w, h, hue, render, actions }: Props) {
  const x = useSharedValue(0); // the top card, following the finger
  const lx = useSharedValue(0); // the card flying out
  const atS = useSharedValue(at);
  const nS = useSharedValue(n);
  const still = useReducedMotion();
  const [leaving, setLeaving] = useState<{ i: number; key: number } | null>(null);
  useEffect(() => { nS.set(n); }, [n, nS]);
  useLayoutEffect(() => { atS.set(at); x.set(0); }, [at, atS, x]); // the new top card is drawn centred
  const gone = useCallback((key: number) => setLeaving((l) => (l && l.key === key ? null : l)), []);
  // JS: the throw is decided. Commit the new index now; the old card finishes its flight on its own layer.
  const commit = useCallback((dir: number, from: number) => {
    const i = atS.get(), t = i + dir;
    if (t < 0 || t >= nS.get()) { x.set(withSpring(0, { damping: 26, stiffness: 260, overshootClamping: true })); return; }
    tapFeedback();
    const key = Date.now();
    lx.set(from);
    setLeaving({ i, key });
    onAt(t);
    lx.set(withTiming(dir * 1.4 * w, { duration: still ? 1 : FLY_MS }, (ok) => { if (ok) runOnJS(gone)(key); }));
  }, [atS, nS, x, lx, onAt, w, still, gone]);
  const go = useCallback((dir: number) => commit(dir, x.get()), [commit, x]);
  const pan = Gesture.Pan().activeOffsetX([-10, 10]).failOffsetY([-16, 16])
    .onUpdate((e) => {
      const dx = e.translationX;
      const end = (dx > 0 && atS.get() >= nS.get() - 1) || (dx < 0 && atS.get() <= 0);
      x.set(end ? dx * RUBBER : dx); // rubber-band at the ends
    })
    .onEnd((e) => {
      const v = x.get();
      const dir = v > 0 ? 1 : -1; // RIGHT = NEXT
      const t = atS.get() + dir;
      if ((Math.abs(v) > THROW * w || Math.abs(e.velocityX) > FLICK) && t >= 0 && t < nS.get()) runOnJS(commit)(dir, v);
      else x.set(withSpring(0, { damping: 26, stiffness: 260, overshootClamping: true })); // back without a wobble
    });
  const topS = useAnimatedStyle(() => ({ zIndex: 2, opacity: 1, transform: [{ translateX: x.get() }, { rotate: tilt(x.get(), w) }, { scale: 1 }] }));
  const leaveS = useAnimatedStyle(() => ({ zIndex: 3, opacity: 1, transform: [{ translateX: lx.get() }, { rotate: tilt(lx.get(), w) }, { scale: 1 }] }));
  const rise = (sign: number) => () => {
    "worklet";
    const p = Math.min(1, Math.max(0, (sign * x.get()) / w));
    return { zIndex: 1, opacity: sign * x.get() > 0 ? 1 : 0, transform: [{ translateX: 0 }, { rotate: "0deg" }, { scale: interpolate(p, [0, 1], [BEHIND, 1]) }] };
  };
  const nextS = useAnimatedStyle(rise(1));
  const prevS = useAnimatedStyle(rise(-1));
  useEffect(() => {
    if (Platform.OS !== "web") return;
    const k = (e: KeyboardEvent) => { if (e.key === "ArrowRight") go(1); else if (e.key === "ArrowLeft") go(-1); };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [go]);
  // the mounted cards, in index order with stable keys; the role picks the style
  // while a card flies out only it and the new top are mounted; the new neighbours mount once it has landed (no mount
  // work during the throw)
  const slots = (leaving ? [leaving.i, at] : [at - 1, at, at + 1]).filter((i) => i >= 0 && i < n);
  slots.sort((a, b) => a - b);
  return <View testID="witcard-deck" style={{ width: w, height: h + 64 }}>
    <GestureDetector gesture={pan}>
      <View style={{ width: w, height: h }}>
        {slots.map((i) => {
          const role = leaving && i === leaving.i ? "leave" : i === at ? "top" : i > at ? "next" : "prev";
          return <Animated.View key={`c${i}`} testID={role === "top" ? "witcard-top" : role === "leave" ? "witcard-leaving" : undefined} pointerEvents={role === "top" ? "auto" : "none"}
            style={[StyleSheet.absoluteFill, role === "top" ? topS : role === "leave" ? leaveS : role === "next" ? nextS : prevS]}>
            {render(i, role === "top")}
          </Animated.View>;
        })}
      </View>
    </GestureDetector>
    <View style={styles.nav}>
      <Balloon testID="witcard-prev" icon="chevronLeft" label="Previous card" round hue={hue} onPress={() => go(-1)} />
      <View style={styles.actions}>{actions}</View>
      <Balloon testID="witcard-next" icon="chevronRight" label="Next card" round hue={hue} onPress={() => go(1)} />
    </View>
  </View>;
}

const styles = StyleSheet.create({
  nav: { height: 64, flexDirection: "row", alignItems: "center", justifyContent: "space-between", paddingTop: 8 },
  actions: { flexDirection: "row", gap: 8, alignItems: "center", paddingHorizontal: 4 },
});
