// Glass objects drawn in code (refs 2–3): story ring, Rapid Fire orb, Rank dial. No raster images.
import { useEffect, useId } from "react";
import { StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import Svg, { Circle, Defs, Ellipse, G, Line, LinearGradient, Path, RadialGradient, Rect, Stop } from "react-native-svg";

import { Icon, IconName } from "@/src/icons/Icon";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";

const uid = (raw: string) => raw.replace(/[^a-zA-Z0-9]/g, "");

/** Instagram-style boundary (Revision 4): a ~2.75 px gradient ring in our palette, a thin gap, then the bubble.
 * It turns slowly (one turn per 12 s) while `running`; still under Reduce Motion / Smooth Mode. */
function StoryBoundary({ size, running, seen }: { size: number; running: boolean; seen: boolean }) {
  const { colors } = useTheme();
  const { decor, appActive } = useMotion();
  const id = uid(useId());
  const turn = useSharedValue(0);
  const run = running && decor && appActive && !seen;
  useEffect(() => {
    if (run) turn.value = withRepeat(withTiming(turn.value + 1, { duration: 12000, easing: Easing.linear }), -1, false);
    else cancelAnimation(turn);
    return () => cancelAnimation(turn);
  }, [run, turn]);
  const style = useAnimatedStyle(() => ({ transform: [{ rotate: `${turn.value * 360}deg` }] }));
  const sw = (2.75 * 100) / size;
  const stops = seen ? [colors.muted, colors.muted] : colors.storyRing; // Phase 34b: a read story's ring is grey and still
  return (
    <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, style, seen && { opacity: 0.45 }]}>
      <Svg width={size} height={size} viewBox="0 0 100 100">
        <Defs>
          <LinearGradient id={`${id}b`} x1="0.1" y1="0.9" x2="0.9" y2="0.1">
            {stops.map((c, i) => <Stop key={i} offset={i / (stops.length - 1)} stopColor={c} />)}
          </LinearGradient>
        </Defs>
        <Circle cx="50" cy="50" r={50 - sw / 2} fill="none" stroke={`url(#${id}b)`} strokeWidth={sw} />
      </Svg>
    </Animated.View>
  );
}

/** Glossy glass ring (Stories) inside its turning boundary. Children sit in the centre. */
export function GlassRing({ size: outer, children, running = false, seen = false }: { size: number; children?: React.ReactNode; running?: boolean; seen?: boolean }) {
  const { scheme } = useTheme();
  const id = uid(useId());
  const d = scheme === "dark";
  const size = Math.round(outer - 2 * (2.75 + 2.5)); // boundary + gap
  return (
    <View style={{ width: outer, height: outer, alignItems: "center", justifyContent: "center" }}>
      <StoryBoundary size={outer} running={running} seen={seen} />
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Defs>
          <LinearGradient id={`${id}r`} x1="0.1" y1="0" x2="0.9" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.62 : 1} />
            <Stop offset="0.5" stopColor={d ? "#FFFFFF" : "#C3CADA"} stopOpacity={d ? 0.08 : 0.9} />
            <Stop offset="1" stopColor={d ? "#FFFFFF" : "#FFFFFF"} stopOpacity={d ? 0.32 : 1} />
          </LinearGradient>
          <RadialGradient id={`${id}d`} cx="0.5" cy="0.5" r="0.5" fx="0.36" fy="0.28">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.17 : 1} />
            <Stop offset="1" stopColor={d ? "#FFFFFF" : "#E7EBF2"} stopOpacity={d ? 0.035 : 1} />
          </RadialGradient>
        </Defs>
        <Circle cx="50" cy="50" r="47.5" fill="none" stroke={d ? "rgba(255,255,255,0.10)" : "rgba(30,36,58,0.10)"} strokeWidth="1" />
        <Circle cx="50" cy="50" r="43.5" fill="none" stroke={`url(#${id}r)`} strokeWidth="5" />
        <Circle cx="50" cy="50" r="37.5" fill={`url(#${id}d)`} stroke={d ? "rgba(255,255,255,0.16)" : "rgba(30,36,58,0.10)"} strokeWidth="0.8" />
        <Path d="M20 58 A31 31 0 0 0 80 58 A35 35 0 0 1 20 58Z" fill="#FFFFFF" opacity={d ? 0.08 : 0.8} />
        <Ellipse cx="37" cy="24" rx="13" ry="5.5" fill="#FFFFFF" opacity={d ? 0.16 : 0.9} transform="rotate(-28 37 24)" />
        <Circle cx="66" cy="22" r="2.2" fill="#FFFFFF" opacity={d ? 0.7 : 1} />
      </Svg>
      <View>{children}</View>
    </View>
    </View>
  );
}

/** Thick glossy glass bubble (refs 2–3): tinted body, thick gradient rim, a refraction ring, a bright refraction
 * crescent at the bottom, a specular highlight and a specular dot. Children sit in the centre. `base` paints a solid
 * disc underneath (for the Phoenix key, which rises over the page). */
export function GlassBubble({ size, children, base, active, blush }: { size: number; children?: React.ReactNode; base?: string; active?: boolean; blush?: boolean }) {
  const { scheme, colors } = useTheme();
  const id = uid(useId());
  const d = scheme === "dark";
  return (
    <View style={{ width: size, height: size, borderRadius: size / 2, alignItems: "center", justifyContent: "center", boxShadow: `0 ${Math.round(size / 7)}px ${Math.round(size / 3)}px -${Math.round(size / 10)}px ${colors.dropShadow}` }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Defs>
          <RadialGradient id={`${id}d`} cx="0.5" cy="0.5" r="0.5" fx="0.34" fy="0.24">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.26 : 0.95} />
            <Stop offset="0.7" stopColor={d ? "#FFFFFF" : "#F1F3F9"} stopOpacity={d ? 0.07 : 0.7} />
            <Stop offset="1" stopColor={blush ? colors.blush : colors.brandPrimary} stopOpacity={blush ? (d ? 0.16 : 0.4) : d ? 0.2 : 0.22} />
          </RadialGradient>
          <LinearGradient id={`${id}r`} x1="0.15" y1="0" x2="0.85" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.75 : 1} />
            <Stop offset="0.5" stopColor={d ? "#FFFFFF" : "#C4CBDD"} stopOpacity={d ? 0.08 : 0.75} />
            <Stop offset="1" stopColor="#FFFFFF" stopOpacity={d ? 0.4 : 1} />
          </LinearGradient>
          <LinearGradient id={`${id}c`} x1="0" y1="0" x2="0" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0} />
            <Stop offset="1" stopColor="#FFFFFF" stopOpacity={d ? 0.34 : 0.9} />
          </LinearGradient>
        </Defs>
        {base ? <Circle cx="50" cy="50" r="48" fill={base} /> : null}
        <Circle cx="50" cy="50" r="45.5" fill={`url(#${id}d)`} />
        <Path d="M16 58 A35 35 0 0 0 84 58 A39 39 0 0 1 16 58Z" fill={`url(#${id}c)`} />
        <Circle cx="50" cy="50" r="37" fill="none" stroke="#FFFFFF" strokeOpacity={d ? 0.16 : 0.85} strokeWidth="1" />
        <Circle cx="50" cy="50" r="45.5" fill="none" stroke={active ? colors.brandPrimary : `url(#${id}r)`} strokeWidth={active ? 4 : 5} />
        <Ellipse cx="36" cy="22" rx="17" ry="7.5" fill="#FFFFFF" opacity={d ? 0.4 : 0.95} transform="rotate(-28 36 22)" />
        <Circle cx="68" cy="20" r="2.6" fill="#FFFFFF" opacity={d ? 0.75 : 1} />
      </Svg>
      {/* wrapped in a View so it paints above the absolutely placed glass on web */}
      <View>{children}</View>
    </View>
  );
}

/** Glass medallion: a glossy glass bubble carrying one line icon (grid tiles, page art). */
export function GlassMedallion({ size, icon, iconSize, blush }: { size: number; icon: IconName; iconSize?: number; blush?: boolean }) {
  const { colors } = useTheme();
  const glyph = iconSize ?? Math.round(size * 0.46);
  return (
    <GlassBubble size={size} blush={blush}>
      <Icon name={icon} size={glyph} strokeWidth={Math.min(1.4, 48 / glyph)} color={colors.onSurface} />
    </GlassBubble>
  );
}

/** Slow continuous rotation for decorative sheens; stops (and rests) when decorative motion is off. */
function useDrift(duration: number) {
  const { decor } = useMotion();
  const r = useSharedValue(0);
  useEffect(() => {
    if (decor) r.value = withRepeat(withTiming(360, { duration, easing: Easing.linear }), -1, false);
    else { cancelAnimation(r); r.value = 0; }
    return () => cancelAnimation(r);
  }, [decor, duration, r]);
  return useAnimatedStyle(() => ({ transform: [{ rotate: `${r.value}deg` }] }));
}

/** Glass orb (Rapid Fire). A soft sheen drifts round its rim (decorative). */
export function GlassOrb({ size }: { size: number }) {
  const { scheme, colors } = useTheme();
  const id = uid(useId());
  const d = scheme === "dark";
  const drift = useDrift(16000);
  return (
    <View style={{ width: size, height: size }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Defs>
          <RadialGradient id={`${id}g`} cx="0.5" cy="0.5" r="0.5">
            <Stop offset="0.55" stopColor={colors.brandPrimary} stopOpacity={d ? 0.22 : 0.2} />
            <Stop offset="1" stopColor={colors.brandPrimary} stopOpacity={0} />
          </RadialGradient>
          <RadialGradient id={`${id}b`} cx="0.5" cy="0.5" r="0.5" fx="0.38" fy="0.32">
            <Stop offset="0" stopColor={colors.orbCore} stopOpacity={d ? 0.9 : 1} />
            <Stop offset="0.5" stopColor={colors.brandPrimary} stopOpacity={d ? 0.32 : 0.34} />
            <Stop offset="1" stopColor={colors.orbEdge} stopOpacity={d ? 0.9 : 0.85} />
          </RadialGradient>
          <LinearGradient id={`${id}c`} x1="0" y1="0" x2="0" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={0} />
            <Stop offset="1" stopColor="#FFFFFF" stopOpacity={d ? 0.38 : 0.75} />
          </LinearGradient>
        </Defs>
        <Circle cx="50" cy="50" r="50" fill={`url(#${id}g)`} />
        <Circle cx="50" cy="50" r="36" fill={`url(#${id}b)`} />
        <Path d="M22 58 A29 29 0 0 0 78 58 A33 33 0 0 1 22 58Z" fill={`url(#${id}c)`} />
        <Ellipse cx="39" cy="33" rx="11" ry="6" fill="#FFFFFF" opacity={0.85} transform="rotate(-32 39 33)" />
        <Circle cx="61" cy="30" r="2" fill="#FFFFFF" opacity={0.7} />
        <Circle cx="50" cy="50" r="36" fill="none" stroke="#FFFFFF" strokeOpacity={d ? 0.35 : 0.9} strokeWidth="0.8" />
        <Path d="M50 41Q50.5 49.5 59 50Q50.5 50.5 50 59Q49.5 50.5 41 50Q49.5 49.5 50 41Z" fill={d ? "#FFFFFF" : colors.onSurface} opacity={d ? 0.72 : 0.55} />
      </Svg>
      <Animated.View style={[StyleSheet.absoluteFill, drift]}>
        <Svg width={size} height={size} viewBox="0 0 100 100">
          <Path d="M24 38 A28 28 0 0 1 44 22" stroke="#FFFFFF" strokeOpacity={d ? 0.45 : 0.9} strokeWidth="1.6" strokeLinecap="round" fill="none" />
        </Svg>
      </Animated.View>
    </View>
  );
}

const polar = (a: number, r: number) => [50 + r * Math.cos((a * Math.PI) / 180), 50 + r * Math.sin((a * Math.PI) / 180)];
const arc = (from: number, to: number, r: number) => {
  const [x1, y1] = polar(from, r);
  const [x2, y2] = polar(to, r);
  return `M${x1.toFixed(2)} ${y1.toFixed(2)} A${r} ${r} 0 ${to - from > 180 ? 1 : 0} 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
};
const START = 135;
const SWEEP = 270;
const VALUE = 0.62; // decorative needle position (not a number shown to anyone)
const tickPath = (major: boolean) => Array.from({ length: 37 }, (_, i) => i)
  .filter((i) => (i % 6 === 0) === major)
  .map((i) => {
    const a = START + (SWEEP * i) / 36;
    const [x1, y1] = polar(a, major ? 43 : 45);
    const [x2, y2] = polar(a, 48);
    return `M${x1.toFixed(2)} ${y1.toFixed(2)}L${x2.toFixed(2)} ${y2.toFixed(2)}`;
  })
  .join("");
const TICKS_MAJOR = tickPath(true); // drawn as two paths, not 37 elements, to keep the first paint cheap
const TICKS_MINOR = tickPath(false);

/** Glass dial (Rank): tick ring, a quiet accent arc and a glass lens. The needle sways gently (decorative). */
export function GlassDial({ size }: { size: number }) {
  const { scheme, colors } = useTheme();
  const { decor } = useMotion();
  const id = uid(useId());
  const d = scheme === "dark";
  const sway = useSharedValue(0);
  useEffect(() => {
    if (decor) sway.value = withRepeat(withSequence(withTiming(4, { duration: 2600, easing: Easing.inOut(Easing.sin) }), withTiming(-2, { duration: 2600, easing: Easing.inOut(Easing.sin) })), -1, true);
    else { cancelAnimation(sway); sway.value = 0; }
    return () => cancelAnimation(sway);
  }, [decor, sway]);
  const needle = useAnimatedStyle(() => ({ transform: [{ rotate: `${sway.value}deg` }] }));
  const end = START + SWEEP * VALUE;
  const [nx, ny] = polar(end, 22);
  return (
    <View style={{ width: size, height: size }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Defs>
          <RadialGradient id={`${id}d`} cx="0.5" cy="0.5" r="0.5" fx="0.38" fy="0.3">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.2 : 1} />
            <Stop offset="1" stopColor={d ? "#FFFFFF" : "#E4E8F0"} stopOpacity={d ? 0.04 : 1} />
          </RadialGradient>
          <LinearGradient id={`${id}a`} x1="0" y1="1" x2="1" y2="0">
            <Stop offset="0" stopColor={colors.brandPrimary} stopOpacity={0.35} />
            <Stop offset="1" stopColor={colors.brandPrimary} stopOpacity={1} />
          </LinearGradient>
        </Defs>
        <Path d={TICKS_MINOR} stroke={colors.objectLine} strokeOpacity={0.55} strokeWidth="0.9" strokeLinecap="round" fill="none" />
        <Path d={TICKS_MAJOR} stroke={colors.objectLine} strokeWidth="0.9" strokeLinecap="round" fill="none" />
        <Path d={arc(START, START + SWEEP, 38)} stroke={d ? "rgba(255,255,255,0.10)" : "rgba(30,36,58,0.08)"} strokeWidth="3.2" strokeLinecap="round" fill="none" />
        <Path d={arc(START, end, 38)} stroke={`url(#${id}a)`} strokeWidth="3.2" strokeLinecap="round" fill="none" />
        <Circle cx="50" cy="50" r="30" fill={`url(#${id}d)`} stroke={d ? "rgba(255,255,255,0.22)" : "rgba(255,255,255,1)"} strokeWidth="0.9" />
        <Ellipse cx="41" cy="35" rx="11" ry="5" fill="#FFFFFF" opacity={d ? 0.14 : 0.9} transform="rotate(-30 41 35)" />
      </Svg>
      <Animated.View style={[StyleSheet.absoluteFill, needle]}>
        <Svg width={size} height={size} viewBox="0 0 100 100">
          <Line x1="50" y1="50" x2={nx} y2={ny} stroke={colors.onSurface} strokeOpacity={0.8} strokeWidth="1.5" strokeLinecap="round" />
          <Circle cx="50" cy="50" r="2.6" fill={colors.onSurface} fillOpacity={0.85} />
        </Svg>
      </Animated.View>
    </View>
  );
}

/** Glass list (Rank "Cut off"): three stacked glass rows, each with a quiet tick and a line. */
export function GlassStack({ size }: { size: number }) {
  const { scheme, colors } = useTheme();
  const id = uid(useId());
  const d = scheme === "dark";
  const rows = [
    { y: 18, x: 14, o: 0.55 },
    { y: 40, x: 9, o: 0.8 },
    { y: 62, x: 4, o: 1 },
  ];
  return (
    <View style={{ width: size, height: size }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100">
        <Defs>
          <LinearGradient id={`${id}f`} x1="0" y1="0" x2="0.3" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.26 : 1} />
            <Stop offset="1" stopColor={d ? "#FFFFFF" : "#E8ECF4"} stopOpacity={d ? 0.06 : 0.9} />
          </LinearGradient>
          <LinearGradient id={`${id}r`} x1="0" y1="0" x2="1" y2="1">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity={d ? 0.7 : 1} />
            <Stop offset="1" stopColor={d ? "#FFFFFF" : "#C4CBDD"} stopOpacity={d ? 0.1 : 0.8} />
          </LinearGradient>
        </Defs>
        {rows.map((r, i) => (
          <G key={i} opacity={r.o}>
            <Rect x={r.x} y={r.y} width={92 - r.x * 1.2} height="18" rx="9" fill={`url(#${id}f)`} stroke={`url(#${id}r)`} strokeWidth="1" />
            <Rect x={r.x + 6} y={r.y + 2} width={50} height="4" rx="2" fill="#FFFFFF" opacity={d ? 0.18 : 0.9} />
            <Circle cx={r.x + 11} cy={r.y + 9} r="4" fill="none" stroke={i === 2 ? colors.brandPrimary : colors.objectLine} strokeWidth="1.4" />
            <Line x1={r.x + 20} y1={r.y + 9} x2={r.x + 52 - i * 4} y2={r.y + 9} stroke={colors.objectLine} strokeWidth="1.4" strokeLinecap="round" />
          </G>
        ))}
      </Svg>
    </View>
  );
}

/** Glass target rings (Rank "Target marks"): ref3-style concentric ring arcs around a small glass bead. */
export function GlassTarget({ size }: { size: number }) {
  const { scheme, colors } = useTheme();
  const d = scheme === "dark";
  const ring = d ? "rgba(255,255,255,0.12)" : "rgba(30,36,58,0.09)";
  return (
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }} pointerEvents="none">
      <Svg width={size} height={size} viewBox="0 0 100 100" style={StyleSheet.absoluteFill}>
        <Circle cx="50" cy="50" r="46" fill="none" stroke={ring} strokeWidth="3" />
        <Path d={arc(-90, 150, 46)} stroke={colors.brandPrimary} strokeWidth="3" strokeLinecap="round" fill="none" />
        <Circle cx="50" cy="50" r="34" fill="none" stroke={ring} strokeWidth="3" />
        <Path d={arc(-90, 60, 34)} stroke={colors.brandPrimary} strokeOpacity={0.6} strokeWidth="3" strokeLinecap="round" fill="none" />
        <Circle cx="50" cy="50" r="22" fill="none" stroke={ring} strokeWidth="3" />
      </Svg>
      <View><GlassBubble size={Math.round(size * 0.3)} /></View>
    </View>
  );
}
