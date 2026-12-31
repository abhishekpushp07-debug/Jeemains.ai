// Phase 104 (REQ-10412..10415, 10424..10426): JEE Home's one ∞ "Match" bubble, in place of the three subject portals
// (MatchPortals is kept, just not on Home). The glass sphere and its MATCH pill stay still; only the colourful infinity
// inside turns, coin-style about its vertical axis (6 s a turn):
//   layer 1  the still full art (always there: placeholder, offline, reduced motion, low-end, Home off screen);
//   layer 2  the empty sphere + MATCH pill (same layout as layer 1), only while turning;
//   layer 3  the infinity cut out of its white source (assets/images/match_infinity.webp, soft anti-aliased edge; at 0° it
//            sits exactly over the still art's infinity), only while turning.
// The turn is a transform only: Reanimated on the UI thread on native (no JS per frame), a CSS keyframe on web (the
// compositor). Layers 2 and 3 unmount when it stops, so a stopped bubble is the still art and costs nothing.
import { Image } from "expo-image";
import { router } from "expo-router";
import { memo, useEffect, useMemo, useState } from "react";
import { Platform, StyleSheet, Text, View, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { afterPaint } from "@/src/kit/afterPaint";
import { useLevels } from "@/src/match/state/levels";
import { schedulePrefetch, type Portal } from "@/src/match/state/portal";
import { useMotion } from "@/src/motion/MotionProvider";
import { useNote } from "@/src/note/Note";
import { StoryRing } from "@/src/objects/StoryRing";
import { fonts, radius, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { BubbleFace } from "@/src/witcards/SubjectArt";
import { BUBBLE_ART, MATCH_SPIN, small } from "@/src/witcards/subjectArt";
import { RESTING_NOTE } from "./PortalRings";
import { ResumePrompt } from "./ResumePrompt";

const WEB = Platform.OS === "web";
const TURN_MS = 6000;
const BAND = ["#4F75F3", "#EE3FA2", "#FF8C2E", "#B25AEE"] as const; // the old portals' candy colours, one band
const INFINITY = require("@/assets/images/match_infinity.webp"); // eslint-disable-line @typescript-eslint/no-require-imports

/** No device tier exists yet: on web the browser's own hints (≤ 2 GB memory or ≤ 4 cores) count as low-end. On native
 *  Smooth Mode's frame probe is the tier (its slowest level turns `decor` off). */
const LOW_END = WEB && typeof navigator !== "undefined"
  && (((navigator as Navigator & { deviceMemory?: number }).deviceMemory ?? 8) <= 2 || (navigator.hardwareConcurrency ?? 8) <= 4);

const css = (s: object) => s as ViewStyle; // react-native-web's CSS animation props are not in the native style types
const turnCss = StyleSheet.create({
  turn: css({ animationKeyframes: [{ "0%": { transform: "perspective(400px) rotateY(0deg)" }, "100%": { transform: "perspective(400px) rotateY(360deg)" } }],
    animationDuration: `${TURN_MS}ms`, animationIterationCount: "infinite", animationTimingFunction: "linear", willChange: "transform" }),
});

export function MatchBubble({ portal, col, ring, running, slot }: { portal: Portal; col: number; ring: number; running: boolean; slot: { i: number; n: number } }) {
  const note = useNote();
  const { levels } = useLevels();
  const { decor, appActive } = useMotion();
  const low = useMemo(() => { const ls = Object.values(levels).map((v) => v.level); return ls.length ? Math.min(...ls) : null; }, [levels]);
  const recent = useMemo(() => Object.entries(levels).sort((a, b) => b[1].at - a[1].at).slice(0, 3).map(([k]) => k), [levels]);
  const on = portal.state === "on", resting = portal.state === "resting";
  useEffect(() => (on ? schedulePrefetch((c) => import("@/src/match/state/api").then((m) => m.loadPack(c)), recent, () => import("@/src/witcards/data").then((m) => m.loadSyllabus("JEE"))) : undefined), [on, recent]);
  // REQ-10413 / 10414: the turning layers exist only when motion is allowed (decor: off under Reduce Motion and Smooth
  // Mode's slowest level; LOW_END); while Home is off screen or the app is away they hold still (paused, not unmounted,
  // so leaving Home does no extra work in the tap frame)
  const spin = on && decor && !LOW_END;
  const paused = !running || !appActive;
  const tap = () => {
    tapFeedback();
    if (resting) { note(RESTING_NOTE); return; } // JRN-10414: the calm note, Home stays (setup still opens from a deep link / Resume)
    afterPaint(() => router.push("/match"));
  };
  const badge = resting ? "Resting" : low ? `L ${low}` : "New";
  return (
    <>
      <PressScale testID="match-bubble" accessibilityRole="button" accessibilityLabel={resting ? `Match. ${RESTING_NOTE}` : `Match, ${low ? `level ${low}` : "new"}. Open`}
        onPress={tap} style={[styles.item, { width: col }]}>
        <View testID={`match-bubble-${resting ? "resting" : spin && !paused ? "spinning" : spin ? "paused" : "still"}`}>
          <StoryRing size={ring} running={running} seen={resting} colorsOf={BAND} slot={slot}>
            <InfinityFace spin={spin} paused={paused} />
          </StoryRing>
          <Badge text={badge} quiet={resting} />
        </View>
        <T testID="match-bubble-label" variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{"Match\nPlay"}</T>
      </PressScale>
      <ResumePrompt where="home" />
    </>
  );
}

/** The art layers inside the ring face. */
const InfinityFace = memo(function InfinityFace({ spin, paused }: { spin: boolean; paused: boolean }) {
  const [still, setStill] = useState(false); // the turning layers never show before the still art is in
  const { colors } = useTheme();
  return (
    <>
      <BubbleFace testID="match-bubble-art" id="match" onLoad={() => setStill(true)} placeholder={<Text allowFontScaling={false} style={[styles.ph, { color: colors.onSurface }]}>∞</Text>} />
      {spin && still ? <Spin paused={paused} /> : null}
    </>
  );
});

function Spin({ paused }: { paused: boolean }) {
  const base = BUBBLE_ART.matchBase;
  const c = base.crop;
  const [orig, setOrig] = useState(false);
  const [n, setN] = useState(0); // both layers in: show them together, so the still art never blinks
  const r = useSharedValue(0);
  useEffect(() => {
    if (!WEB && !paused) { // resume from where it held: the rest of this turn, then whole turns
      const from = r.value % 360;
      r.value = from;
      r.value = withRepeat(withTiming(from + 360, { duration: TURN_MS, easing: Easing.linear }), -1, false);
    }
    return () => cancelAnimation(r);
  }, [r, paused]);
  const turn = useAnimatedStyle(() => ({ transform: [{ perspective: 400 }, { rotateY: `${r.value}deg` }] }));
  const w = MATCH_SPIN.w / c.s, h = MATCH_SPIN.w / MATCH_SPIN.aspect / c.s;
  const box = { position: "absolute" as const, width: `${w * 100}%` as const, height: `${h * 100}%` as const,
    left: `${((MATCH_SPIN.cx - MATCH_SPIN.w / 2 - c.x) / c.s) * 100}%` as const, top: `${((MATCH_SPIN.cy - MATCH_SPIN.w / MATCH_SPIN.aspect / 2 - c.y) / c.s) * 100}%` as const };
  const seen = () => setN((k) => k + 1);
  const img = <Image testID="match-bubble-infinity" source={INFINITY} contentFit="fill" style={StyleSheet.absoluteFill} onLoad={seen} onError={seen} />;
  return (
    <View testID="match-bubble-spin" pointerEvents="none" style={[StyleSheet.absoluteFill, { opacity: n >= 2 ? 1 : 0 }]}>
      <Image source={{ uri: orig ? base.uri : small(base.uri, 384) }} cachePolicy="memory-disk" contentFit="fill" allowDownscaling onLoad={seen} onError={() => (orig ? seen() : setOrig(true))}
        style={{ position: "absolute", width: `${100 / c.s}%`, height: `${100 / c.s}%`, left: `${(-100 * c.x) / c.s}%`, top: `${(-100 * c.y) / c.s}%` }} />
      {WEB ? <View style={[box, turnCss.turn, paused ? css({ animationPlayState: "paused" }) : null]}>{img}</View> : <Animated.View style={[box, turn]}>{img}</Animated.View>}
    </View>
  );
}

/** REQ-10426: the level / New badge sits at the ring's top-right corner, clear of the MATCH pill at the bottom. */
function Badge({ text, quiet }: { text: string; quiet: boolean }) {
  const { colors } = useTheme();
  return (
    <View style={styles.badgeWrap} pointerEvents="none">
      <View style={[styles.badge, quiet ? { backgroundColor: colors.barFillStill, borderColor: colors.hairline } : styles.badgeOn]}>
        <Text testID="match-bubble-badge" allowFontScaling={false} style={[styles.badgeT, { color: quiet ? colors.textSecondary : "#FFFFFF" }]}>{text}</Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  item: { alignItems: "center", gap: 10 },
  label: { textAlign: "center", height: 32, lineHeight: 16 },
  ph: { fontSize: 26, lineHeight: 30, fontFamily: fonts.bold }, // Phase 141: monochrome (ink from the theme at use)
  badgeWrap: { position: "absolute", top: -7, right: -12 },
  badge: { height: 17, paddingHorizontal: 7, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
  badgeOn: { backgroundColor: "#0B7F83", borderColor: "#FFFFFF" },
  badgeT: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4, fontFamily: fonts.bold },
});
