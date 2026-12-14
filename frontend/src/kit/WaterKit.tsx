// Phase 36c: the shared Water Glass kit for the remaining plain Wit Cards surfaces. One glass sheet (frosted panel,
// soft water rim, grabber; closes by swipe down or a tap outside), the glass error panel, the glass shimmer skeletons
// shaped like the content they stand for (still under Reduce Motion / Smooth Mode), and the small vector empty-state art.
// Looks only: every caller keeps its own words, testIDs and actions. Colours come from the Water Glass tokens.
import { LinearGradient } from "expo-linear-gradient";
import { useEffect, useRef } from "react";
import { Animated as RNAnimated, Modal, PanResponder, Platform, Pressable, StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";
import Animated, { cancelAnimation, Easing, SlideInDown, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import Svg, { Circle, Path, Rect } from "react-native-svg";

import { GlassCard, PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme, water, type WaterInk } from "@/src/theme";
import { T } from "@/src/type/Text";
import { SheetInkProvider, useWaterHue } from "@/src/tint/water";

const WEB = Platform.OS === "web";
const css = (s: object) => s as ViewStyle; // react-native-web's CSS animation props are not in the native style types

/** The ink of text on the frosted glass: the theme's own (deep ink in light, white shades in navy). */
export function useGlassInk(): WaterInk {
  const { colors, scheme } = useTheme();
  return scheme === "light" ? { on: colors.text, soft: colors.textSecondary, faint: colors.hairline, track: colors.glassTop } : water.ink.deep;
}

/* ───────────────────────── the one glass sheet ───────────────────────── */

const SHEET_R = 28;
/** The shared bottom sheet. `children` sit on the frosted panel; `scrimTestID` / `testID` keep each caller's ids. */
export function GlassSheet({ open, onClose, testID, scrimTestID, scrimLabel, children, style }: {
  open: boolean; onClose: () => void; testID: string; scrimTestID: string; scrimLabel?: string; children: React.ReactNode; style?: StyleProp<ViewStyle>;
}) {
  const insets = useSafeAreaInsets();
  const { colors, scheme } = useTheme();
  const { animate } = useMotion();
  const hue = useWaterHue();
  const ink = useGlassInk();
  const dy = useRef(new RNAnimated.Value(0)).current;
  const close = useRef(onClose);
  close.current = onClose;
  useEffect(() => { if (open) dy.setValue(0); }, [open, dy]);
  // Swipe down on the grabber / top of the panel: past 80 pt (or a quick flick) it closes, else it springs back.
  const pan = useRef(PanResponder.create({
    onStartShouldSetPanResponder: () => true, // the grab zone is only the top strip, so it may own the touch
    onMoveShouldSetPanResponder: (_, g) => g.dy > 6 && Math.abs(g.dy) > Math.abs(g.dx),
    onPanResponderMove: (_, g) => dy.setValue(Math.max(0, g.dy)),
    onPanResponderTerminationRequest: () => false,
    onPanResponderRelease: (_, g) => {
      if (g.dy > 80 || g.vy > 0.8) close.current();
      else RNAnimated.spring(dy, { toValue: 0, useNativeDriver: !WEB, bounciness: 4 }).start();
    },
  })).current;
  return (
    <Modal visible={open} transparent animationType={animate ? "fade" : "none"} onRequestClose={onClose} statusBarTranslucent>
      <Pressable testID={scrimTestID} accessibilityRole="button" accessibilityLabel={scrimLabel ?? "Close"} onPress={onClose} style={[StyleSheet.absoluteFill, { backgroundColor: water.scrim[scheme === "light" ? "light" : "dark"] }]} />
      <View pointerEvents="box-none" style={styles.wrap}>
        <Animated.View entering={animate ? SlideInDown.duration(260).easing(Easing.out(Easing.cubic)) : undefined}>
          <RNAnimated.View style={{ transform: [{ translateY: dy }] }}>
            <View style={[styles.base, { backgroundColor: colors.surface }]}>
              <GlassCard testID={testID} radius={SHEET_R} tint={hue} style={[styles.sheet, { paddingBottom: insets.bottom + 16 }, style]}>
                <View {...pan.panHandlers} style={styles.grabZone}>
                  <View testID={`${testID}-grabber`} style={[styles.grabber, { backgroundColor: ink.faint }]} />
                </View>
                <SheetInkProvider value={ink}>{children}</SheetInkProvider>
              </GlassCard>
            </View>
          </RNAnimated.View>
        </Animated.View>
      </View>
    </Modal>
  );
}

/* ───────────────────────── the glass error panel ───────────────────────── */

/** The shared error style: a glass panel with a soft info mark, the caller's words and its retry (the caller's own
 *  label, testID and action, drawn as a glass pill in the water hue's deep ink). */
export function GlassError({ testID, textTestID, text, retry, compact, style }: { testID?: string; textTestID?: string; text: string; retry?: { label: string; testID: string; onPress: () => void }; compact?: boolean; style?: StyleProp<ViewStyle> }) {
  const hue = useWaterHue();
  const ink = useGlassInk();
  return (
    <GlassCard testID={testID} radius={compact ? 16 : 22} tint={hue} style={[compact ? styles.errCompact : styles.err, style]}>
      <View accessibilityRole="alert" accessibilityLiveRegion="polite" style={compact ? styles.errRow : styles.errCol}>
        <View style={[compact ? styles.errMarkSm : styles.errMark, { borderColor: hue.stroke, backgroundColor: ink.track }]}>
          <Icon name="info" size={compact ? 14 : 20} color={hue.ink === "#FFFFFF" ? ink.on : hue.ink} strokeWidth={1.8} />
        </View>
        <T testID={textTestID} variant="callout" style={[{ color: ink.on }, compact ? styles.flex : styles.center]}>{text}</T>
      </View>
      {retry ? (
        <PressScale testID={retry.testID} accessibilityRole="button" accessibilityLabel={retry.label} onPress={() => { tapFeedback(); retry.onPress(); }}
          style={[styles.retry, { borderColor: hue.stroke, backgroundColor: ink.track }]}>
          <Icon name="refresh" size={15} color={hue.ink === "#FFFFFF" ? ink.on : hue.ink} strokeWidth={1.8} />
          <T variant="label" style={{ color: hue.ink === "#FFFFFF" ? ink.on : hue.ink }}>{retry.label}</T>
        </PressScale>
      ) : null}
    </GlassCard>
  );
}

/* ───────────────────────── glass shimmer skeletons ───────────────────────── */

const SWEEP_MS = 1500;
const sweepCss = StyleSheet.create({
  run: css({ animationKeyframes: [{ "0%": { transform: "translateX(-120%)" }, "100%": { transform: "translateX(320%)" } }], animationDuration: `${SWEEP_MS}ms`, animationIterationCount: "infinite", animationTimingFunction: "ease-in-out" }),
});

/** One glass bone with its light sweep (CSS on the web, the UI thread on native; still when motion is off). */
function Bone({ style, round }: { style: StyleProp<ViewStyle>; round?: boolean }) {
  const { colors } = useTheme();
  const { decor, appActive } = useMotion();
  const run = decor && appActive;
  const x = useSharedValue(0);
  useEffect(() => {
    if (run && !WEB) x.value = withRepeat(withTiming(1, { duration: SWEEP_MS, easing: Easing.inOut(Easing.quad) }), -1, false);
    else cancelAnimation(x);
    return () => cancelAnimation(x);
  }, [run, x]);
  const sweep = useAnimatedStyle(() => ({ transform: [{ translateX: `${-120 + 440 * x.value}%` }] }));
  const light = <LinearGradient colors={["rgba(255,255,255,0)", colors.glassGloss, "rgba(255,255,255,0)"]} start={{ x: 0, y: 0.5 }} end={{ x: 1, y: 0.5 }} style={StyleSheet.absoluteFill} />;
  return (
    <View style={[styles.bone, round && styles.round, { backgroundColor: colors.glassTop, borderColor: colors.hairline }, style]}>
      {run ? (WEB ? <View style={[styles.sweep, sweepCss.run]}>{light}</View> : <Animated.View style={[styles.sweep, sweep]}>{light}</Animated.View>) : null}
    </View>
  );
}

/** A glass row: a leading mark, two lines (a heading and a quieter one) and an optional trailing pill. */
function RowBone({ h, lead, square, pill }: { h: number; lead: number; square?: boolean; pill?: boolean }) {
  const hue = useWaterHue();
  return (
    <GlassCard radius={20} tint={hue} style={[styles.rowBone, { minHeight: h }]}>
      <Bone round={!square} style={{ width: lead, height: lead, borderRadius: square ? 12 : lead / 2 }} />
      <View style={styles.lines}>
        <Bone style={styles.line1} />
        <Bone style={styles.line2} />
      </View>
      {pill ? <Bone style={styles.pill} /> : null}
    </GlassCard>
  );
}

export type SkeletonShape = "chapters" | "chapter" | "deck" | "colleges" | "college" | "battles";

/** The glass skeleton shaped like what is coming. The caller's testID stays on the outer view. */
export function GlassSkeleton({ shape, testID }: { shape: SkeletonShape; testID: string }) {
  const hue = useWaterHue();
  let body: React.ReactNode;
  if (shape === "deck") {
    body = (
      <GlassCard radius={26} tint={hue} style={styles.deck}>
        <Bone style={styles.eyebrow} />
        <Bone style={styles.deckTitle} />
        {[0.95, 0.88, 0.92, 0.7].map((w, i) => <Bone key={i} style={[styles.textLine, { width: `${w * 100}%` }]} />)}
        <Bone style={styles.band} />
        {[0.9, 0.6].map((w, i) => <Bone key={i} style={[styles.textLine, { width: `${w * 100}%` }]} />)}
      </GlassCard>
    );
  } else if (shape === "college") {
    body = (
      <>
        <Bone style={styles.hero} />
        {[0.6, 0.9, 0.8].map((w, i) => <Bone key={i} style={[styles.textLine, { width: `${w * 100}%` }]} />)}
        <RowBone h={72} lead={40} square />
        <RowBone h={72} lead={40} square />
      </>
    );
  } else if (shape === "chapter") {
    body = (
      <>
        <View style={styles.rail}>{[0, 1, 2, 3, 4].map((i) => <Bone key={i} round style={styles.ring} />)}</View>
        {[0, 1, 2, 3].map((i) => <RowBone key={i} h={64} lead={28} pill />)}
      </>
    );
  } else {
    const n = shape === "colleges" ? 6 : 5;
    body = Array.from({ length: n }, (_, i) => (
      <RowBone key={i} h={shape === "battles" ? 84 : shape === "colleges" ? 76 : 72} lead={shape === "colleges" ? 48 : 34} square={shape === "colleges"} pill={shape === "chapters"} />
    ));
  }
  return <View testID={testID} accessibilityLabel="Loading" style={styles.stack}>{body}</View>;
}

/* ───────────────────────── empty-state art ───────────────────────── */

export type EmptyKind = "favourites" | "search" | "battles" | "mission";

/** Small vector art for the empty states and the Mission placeholder: frosted glass shapes, a hairline of the exam's
 *  water hue and a white glint. Code only (no bitmaps). */
export function EmptyArt({ kind, size = 120, testID }: { kind: EmptyKind; size?: number; testID?: string }) {
  const { colors, scheme } = useTheme();
  const hue = useWaterHue();
  const s = hue.stroke, glass = colors.glassTop, rim = colors.hairline, glint = scheme === "light" ? "#FFFFFF" : "rgba(255,255,255,0.8)";
  const wash = hue.wash;
  const art: Record<EmptyKind, React.ReactNode> = {
    favourites: (
      <>
        <Rect x={22} y={30} width={62} height={76} rx={14} fill={glass} stroke={rim} />
        <Rect x={36} y={18} width={62} height={76} rx={14} fill={wash} stroke={s} strokeOpacity={0.6} />
        <Path d="M67 38 L72 49 L84 50 L75 58 L78 70 L67 64 L56 70 L59 58 L50 50 L62 49 Z" fill="none" stroke={s} strokeWidth={2.2} strokeLinejoin="round" />
        <Path d="M100 22 L102 28 L108 30 L102 32 L100 38 L98 32 L92 30 L98 28 Z" fill={s} opacity={0.7} />
        <Path d="M44 26 h22" stroke={glint} strokeWidth={2} strokeLinecap="round" />
      </>
    ),
    search: (
      <>
        <Rect x={16} y={28} width={70} height={72} rx={14} fill={glass} stroke={rim} />
        {[44, 58, 72].map((y, i) => <Path key={y} d={`M28 ${y} h${[44, 34, 24][i]}`} stroke={rim} strokeWidth={3} strokeLinecap="round" />)}
        <Circle cx={80} cy={56} r={20} fill={wash} stroke={s} strokeWidth={2.4} />
        <Path d="M94 70 L108 84" stroke={s} strokeWidth={4} strokeLinecap="round" />
        <Path d="M70 48 a12 12 0 0 1 10 -6" stroke={glint} strokeWidth={2} strokeLinecap="round" fill="none" />
      </>
    ),
    battles: (
      <>
        <Circle cx={60} cy={62} r={40} fill={glass} stroke={rim} />
        <Circle cx={60} cy={62} r={30} fill={wash} stroke={s} strokeOpacity={0.55} />
        <Path d="M64 34 L48 64 H60 L54 90 L74 56 H62 Z" fill="none" stroke={s} strokeWidth={2.4} strokeLinejoin="round" />
        <Path d="M38 44 a28 28 0 0 1 14 -10" stroke={glint} strokeWidth={2} strokeLinecap="round" fill="none" />
        <Path d="M100 26 L102 31 L107 33 L102 35 L100 40 L98 35 L93 33 L98 31 Z" fill={s} opacity={0.7} />
      </>
    ),
    mission: (
      <>
        <Circle cx={60} cy={60} r={44} fill={glass} stroke={rim} />
        <Circle cx={60} cy={60} r={32} fill="none" stroke={s} strokeOpacity={0.35} strokeDasharray="3 5" />
        <Circle cx={60} cy={60} r={20} fill={wash} stroke={s} strokeWidth={2} />
        <Circle cx={60} cy={60} r={6} fill={s} />
        <Path d="M60 60 L92 28" stroke={s} strokeWidth={2.4} strokeLinecap="round" />
        <Path d="M92 28 l-10 2 m10 -2 l-2 10" stroke={s} strokeWidth={2.4} strokeLinecap="round" />
        <Path d="M30 42 a34 34 0 0 1 16 -14" stroke={glint} strokeWidth={2.2} strokeLinecap="round" fill="none" />
        <Path d="M22 88 L24 93 L29 95 L24 97 L22 102 L20 97 L15 95 L20 93 Z" fill={s} opacity={0.6} />
      </>
    ),
  };
  return <View testID={testID} accessible={false}><Svg width={size} height={size} viewBox="0 0 120 120">{art[kind]}</Svg></View>;
}

/** An empty state: the art above the caller's own words (passed as children). */
export function EmptyState({ kind, testID, children, size = 112 }: { kind: EmptyKind; testID?: string; children: React.ReactNode; size?: number }) {
  return (
    <View style={styles.empty}>
      <EmptyArt kind={kind} size={size} testID={testID} />
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { flex: 1, justifyContent: "flex-end" },
  base: { borderTopLeftRadius: SHEET_R, borderTopRightRadius: SHEET_R, borderBottomLeftRadius: 0, borderBottomRightRadius: 0 },
  sheet: { paddingHorizontal: 20, paddingTop: 4, gap: 12, borderBottomLeftRadius: 0, borderBottomRightRadius: 0 },
  // a 25 pt strip: easy to catch by thumb or pointer. Phase 37c: on a touch browser the strip keeps the drag (no page
  // scroll / pointercancel taking it), so swipe-down closes there too.
  grabZone: { alignSelf: "stretch", alignItems: "center", paddingTop: 10, paddingBottom: 10, marginBottom: -6, ...(WEB ? ({ touchAction: "none" } as object) : null) },
  grabber: { width: 40, height: 5, borderRadius: 3 },
  err: { padding: 20, gap: 16, alignItems: "center" },
  errCompact: { paddingHorizontal: 12, paddingVertical: 12 },
  errRow: { flexDirection: "row", alignItems: "center", gap: 12 },
  errCol: { alignItems: "center", gap: 12 },
  errMark: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  errMarkSm: { width: 28, height: 28, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  retry: { flexDirection: "row", alignItems: "center", gap: 8, alignSelf: "center", minHeight: 44, paddingHorizontal: 20, borderRadius: 22, borderWidth: 1 },
  flex: { flex: 1 },
  center: { textAlign: "center" },
  stack: { gap: 12 },
  bone: { borderRadius: 8, borderWidth: 1, overflow: "hidden" },
  round: { borderRadius: 999 },
  sweep: { position: "absolute", top: 0, bottom: 0, width: "40%" },
  rowBone: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingVertical: 16 },
  lines: { flex: 1, gap: 8 },
  line1: { height: 12, width: "70%" },
  line2: { height: 10, width: "44%" },
  pill: { width: 48, height: 24, borderRadius: 12 },
  deck: { padding: 20, gap: 12, minHeight: 360 },
  eyebrow: { height: 10, width: 72 },
  deckTitle: { height: 20, width: "64%", marginBottom: 4 },
  textLine: { height: 12 },
  band: { height: 56, borderRadius: 14, marginVertical: 4 },
  hero: { height: 180, borderRadius: 24 },
  rail: { flexDirection: "row", gap: 12, paddingVertical: 4, overflow: "hidden" },
  ring: { width: 64, height: 64 },
  empty: { alignItems: "center", gap: 12, paddingVertical: 12 },
});
