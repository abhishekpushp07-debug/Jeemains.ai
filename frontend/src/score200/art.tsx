// Score 200's art, all vector (no pictures): the folder-tab card shape, the silk waves inside it, and each track's
// mark: WingFire's phoenix wing (feathers fanning up like flame) and Bloodline's crossed blades over a heartbeat line.
// The waves rise and fall a few points, slowly; they rest when the screen is covered, Reduce Motion is on, or this
// phone cannot keep up (src/motion.tsx useStill).
import React, { useEffect } from "react";
import { StyleSheet, View } from "react-native";
import Svg, { Defs, G, LinearGradient as SvgGradient, Path, Polyline, Stop } from "react-native-svg";
import Animated, { cancelAnimation, Easing, useAnimatedStyle, useSharedValue, withRepeat, withTiming } from "react-native-reanimated";
import { useStill } from "@/src/motion";
import { Look, Track } from "./tracks";

/** The folder: a body with a raised tab (top right, or top left) and a 45° notch cut at the bottom left. */
export function folderPath(w: number, h: number, tab: number, tabW: number, side: "right" | "left" = "right", r = 22, notch = 26) {
  const t = tab;
  if (side === "right") {
    const x0 = w - tabW;
    return `M ${r} ${t} L ${x0 - 18} ${t} C ${x0 - 4} ${t} ${x0 - 2} 0 ${x0 + 14} 0 L ${w - r} 0 Q ${w} 0 ${w} ${r} L ${w} ${h - r} Q ${w} ${h} ${w - r} ${h} `
      + `L ${notch} ${h} L 0 ${h - notch} L 0 ${t + r} Q 0 ${t} ${r} ${t} Z`;
  }
  const x1 = tabW;
  return `M ${r} 0 L ${x1 - 14} 0 C ${x1 + 2} 0 ${x1 + 4} ${t} ${x1 + 18} ${t} L ${w - r} ${t} Q ${w} ${t} ${w} ${t + r} L ${w} ${h - r} Q ${w} ${h} ${w - r} ${h} `
    + `L ${notch} ${h} L 0 ${h - notch} L 0 ${r} Q 0 0 ${r} 0 Z`;
}

/** A feather of the wing: a long leaf from the wing's root to its tip. */
function feather(ox: number, oy: number, deg: number, len: number, wid: number) {
  const a = (deg * Math.PI) / 180, cx = Math.cos(a), sy = Math.sin(a);
  const tx = ox + cx * len, ty = oy + sy * len, mx = ox + cx * len * 0.55, my = oy + sy * len * 0.55;
  const px = -sy * wid, py = cx * wid;
  return `M ${ox} ${oy} Q ${mx + px} ${my + py} ${tx} ${ty} Q ${mx - px * 0.35} ${my - py * 0.35} ${ox} ${oy} Z`;
}

function Wing({ w, h, id }: { w: number; h: number; id: string }) {
  const ox = w * 0.9, oy = h * 0.96;
  return <G>
    {Array.from({ length: 7 }, (_, k) => <Path key={k} d={feather(ox, oy, -98 - k * 13, h * (0.86 - k * 0.075), h * (0.09 - k * 0.006))}
      fill={`url(#${id}-feather)`} opacity={0.2 + k * 0.08} />)}
  </G>;
}

function Blades({ w, h, look, id }: { w: number; h: number; look: Look; id: string }) {
  const cx = w * 0.8, cy = h * 0.5, len = h * 0.62;
  const blade = (deg: number) => {
    const a = (deg * Math.PI) / 180, dx = Math.cos(a) * len, dy = Math.sin(a) * len, px = -Math.sin(a) * 5, py = Math.cos(a) * 5;
    return `M ${cx - dx} ${cy - dy} L ${cx + dx * 0.8 + px} ${cy + dy * 0.8 + py} L ${cx + dx} ${cy + dy} L ${cx + dx * 0.8 - px} ${cy + dy * 0.8 - py} Z`;
  };
  const beat = [[0.4, 0.8], [0.55, 0.8], [0.6, 0.64], [0.66, 0.94], [0.71, 0.7], [0.75, 0.8], [1, 0.8]].map(([x, y]) => `${w * x},${h * y}`).join(" ");
  return <G>
    <Path d={blade(-58)} fill={`url(#${id}-steel)`} opacity={0.75} />
    <Path d={blade(-122)} fill={`url(#${id}-steel)`} opacity={0.6} />
    <Polyline points={beat} stroke={look.bright} strokeWidth={2} strokeLinejoin="round" strokeLinecap="round" fill="none" opacity={0.9} />
  </G>;
}

/** The silk: three glossy folds across the lower right, then the track's mark. */
export function Silk({ w, h, track, id }: { w: number; h: number; track: Track; id: string }) {
  const L = track.look;
  return <Svg width={w} height={h} pointerEvents="none">
    <Defs>
      <SvgGradient id={`${id}-fold`} x1="0" y1="1" x2="1" y2="0">
        <Stop offset="0" stopColor={L.mid} stopOpacity="0" />
        <Stop offset="0.55" stopColor={L.bright} stopOpacity="0.75" />
        <Stop offset="1" stopColor={L.gold} stopOpacity="0.95" />
      </SvgGradient>
      <SvgGradient id={`${id}-gloss`} x1="0" y1="0" x2="1" y2="0">
        <Stop offset="0" stopColor={L.light} stopOpacity="0" />
        <Stop offset="0.6" stopColor={L.light} stopOpacity="0.55" />
        <Stop offset="1" stopColor={L.light} stopOpacity="0.1" />
      </SvgGradient>
      <SvgGradient id={`${id}-feather`} x1="1" y1="1" x2="0" y2="0">
        <Stop offset="0" stopColor={L.gold} stopOpacity="1" />
        <Stop offset="1" stopColor={L.bright} stopOpacity="0.1" />
      </SvgGradient>
      <SvgGradient id={`${id}-steel`} x1="0" y1="0" x2="1" y2="1">
        <Stop offset="0" stopColor={L.light} stopOpacity="0.9" />
        <Stop offset="1" stopColor={L.mid} stopOpacity="0.2" />
      </SvgGradient>
    </Defs>
    <Path d={`M ${w * 0.22} ${h} C ${w * 0.46} ${h * 0.52} ${w * 0.68} ${h * 1.08} ${w} ${h * 0.3} L ${w} ${h} Z`} fill={`url(#${id}-fold)`} opacity={0.55} />
    <Path d={`M ${w * 0.36} ${h} C ${w * 0.55} ${h * 0.6} ${w * 0.74} ${h * 0.98} ${w} ${h * 0.46} L ${w} ${h * 0.55} C ${w * 0.76} ${h * 1.04} ${w * 0.57} ${h * 0.7} ${w * 0.46} ${h} Z`} fill={`url(#${id}-gloss)`} />
    <Path d={`M ${w * 0.55} ${h} C ${w * 0.7} ${h * 0.78} ${w * 0.84} ${h * 0.92} ${w} ${h * 0.7} L ${w} ${h} Z`} fill={L.deep} opacity={0.55} />
    {track.motif === "wing" ? <Wing w={w} h={h} id={id} /> : <Blades w={w} h={h} look={L} id={id} />}
  </Svg>;
}

/** The silk, breathing: a few points up and back, every few seconds, unless it must rest. */
export function MovingSilk(props: { w: number; h: number; track: Track; id: string }) {
  const still = useStill();
  const y = useSharedValue(0);
  useEffect(() => {
    if (still) { cancelAnimation(y); y.value = withTiming(0, { duration: 300 }); return; }
    y.value = withRepeat(withTiming(-5, { duration: 2600, easing: Easing.inOut(Easing.sin) }), -1, true);
    return () => cancelAnimation(y);
  }, [still, y]);
  const a = useAnimatedStyle(() => ({ transform: [{ translateY: y.value }] }));
  return <Animated.View pointerEvents="none" style={[StyleSheet.absoluteFill, a]}><Silk {...props} /></Animated.View>;
}

/** The folder card's body: the folder shape in the track's dark-to-bright ramp, with a hairline edge. */
export function Folder({ w, h, look, tab, tabW, side = "right", id }: { w: number; h: number; look: Look; tab: number; tabW: number; side?: "right" | "left"; id: string }) {
  const d = folderPath(w, h, tab, tabW, side);
  return <View pointerEvents="none" style={StyleSheet.absoluteFill}>
    <Svg width={w} height={h}>
      <Defs>
        <SvgGradient id={`${id}-body`} x1="0" y1="0" x2="1" y2="1">
          <Stop offset="0" stopColor={look.night} />
          <Stop offset="0.55" stopColor={look.deep} />
          <Stop offset="1" stopColor={look.mid} />
        </SvgGradient>
      </Defs>
      <Path d={d} fill={`url(#${id}-body)`} />
      <Path d={d} fill="none" stroke={look.line} strokeWidth={1} />
    </Svg>
  </View>;
}
