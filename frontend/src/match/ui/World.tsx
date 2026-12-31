// Phase 94c (UI v5): the Match world screen - the exam's theme (NEET pink / JEE teal) as context, the app palette
// re-inked for it, and a still background: a soft vertical gradient, faint flowing wave lines and translucent bubble
// droplets with specular highlights (one SVG, drawn once - no per-frame work).
import { LinearGradient } from "@/src/kit/Gradient";
import { createContext, memo, useContext, useMemo } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import Svg, { Circle, Defs, Ellipse, Path, RadialGradient, Rect, Stop } from "react-native-svg";

import { usePrefs } from "@/src/prefs/PrefsProvider";
import { ThemeContext } from "@/src/theme";
import { WORLDS, worldPalette, type World } from "./world";

const WorldContext = createContext<World>(WORLDS.JEE);
export const useWorld = () => useContext(WorldContext);

export function WorldScreen({ children, testID }: { children: React.ReactNode; testID?: string }) {
  const exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const w = WORLDS[exam];
  const theme = useMemo(() => ({ scheme: "light" as const, colors: worldPalette(w) }), [w]);
  return (
    <WorldContext.Provider value={w}>
      <ThemeContext.Provider value={theme}>
        <View testID={testID} style={[styles.root, { backgroundColor: w.bg[1] }]}>
          {/* Phase 141 (REQ-14101): a plain page - no gradient, wave lines or bubbles */}
          <View testID={`match-world-${w.name}`} style={styles.fill}>{children}</View>
        </View>
      </ThemeContext.Provider>
    </WorldContext.Provider>
  );
}

// Bubbles: [x, y] as screen fractions, r in px. Several hug the left / right edges where the board's sides sit.
// v5.1: more of them, and bigger (the reference's large translucent droplets).
const BUBBLES: [number, number, number][] = [
  [0.03, 0.16, 34], [0.12, 0.07, 10], [0.96, 0.12, 26], [0.66, 0.13, 18], [0.99, 0.3, 40], [0.02, 0.45, 14],
  [0.05, 0.6, 52], [0.99, 0.5, 20], [0.95, 0.74, 34], [0.03, 0.84, 30], [0.88, 0.92, 54], [0.5, 0.97, 16],
  [0.2, 0.94, 12], [0.84, 0.05, 7], [0.01, 0.3, 6], [0.97, 0.62, 9], [0.32, 0.03, 8], [0.08, 0.72, 7],
  [0.93, 0.4, 6], [0.62, 0.9, 9], [0.4, 0.88, 22],
];

const Background = memo(function Background({ w }: { w: World }) {
  const { width: W, height: H } = useWindowDimensions();
  const waves = [0.2, 0.34, 0.58, 0.8].map((y, i) => {
    const a = H * y, d = H * (0.05 + 0.02 * i);
    return `M ${-20} ${a} C ${W * 0.3} ${a - d}, ${W * 0.55} ${a + d * 1.4}, ${W + 20} ${a - d * 0.6}`;
  });
  // v5.1: big soft swirls - two broad ribbons sweeping across, lighter than the ground
  const swirls = [
    `M ${-W * 0.2} ${H * 0.3} C ${W * 0.25} ${H * 0.18}, ${W * 0.6} ${H * 0.42}, ${W * 1.2} ${H * 0.22} L ${W * 1.2} ${H * 0.34} C ${W * 0.65} ${H * 0.52}, ${W * 0.2} ${H * 0.3}, ${-W * 0.2} ${H * 0.44} Z`,
    `M ${-W * 0.2} ${H * 0.72} C ${W * 0.3} ${H * 0.6}, ${W * 0.7} ${H * 0.86}, ${W * 1.2} ${H * 0.66} L ${W * 1.2} ${H * 0.8} C ${W * 0.7} ${H * 0.98}, ${W * 0.25} ${H * 0.74}, ${-W * 0.2} ${H * 0.88} Z`,
  ];
  return (
    <View pointerEvents="none" style={StyleSheet.absoluteFill}>
      <LinearGradient colors={w.bg} locations={[0, 0.45, 1]} style={StyleSheet.absoluteFill} />
      <Svg width={W} height={H} style={StyleSheet.absoluteFill}>
        <Defs>
          <RadialGradient id="bub" cx="42%" cy="38%" r="62%">
            <Stop offset="0" stopColor="#FFFFFF" stopOpacity="0.08" />
            <Stop offset="0.7" stopColor={w.bubbleTint} stopOpacity="0.3" />
            <Stop offset="1" stopColor="#FFFFFF" stopOpacity="0.85" />
          </RadialGradient>
          <RadialGradient id="cornerL" cx="0%" cy="100%" r="70%"><Stop offset="0" stopColor={w.corner} stopOpacity="0.75" /><Stop offset="1" stopColor={w.corner} stopOpacity="0" /></RadialGradient>
          <RadialGradient id="cornerR" cx="100%" cy="100%" r="70%"><Stop offset="0" stopColor={w.corner} stopOpacity="0.65" /><Stop offset="1" stopColor={w.corner} stopOpacity="0" /></RadialGradient>
          <RadialGradient id="topLight" cx="50%" cy="0%" r="70%"><Stop offset="0" stopColor="#FFFFFF" stopOpacity="0.6" /><Stop offset="1" stopColor="#FFFFFF" stopOpacity="0" /></RadialGradient>
        </Defs>
        <Rect x={0} y={0} width={W} height={H} fill="url(#topLight)" />
        <Rect x={0} y={H * 0.45} width={W} height={H * 0.55} fill="url(#cornerL)" />
        <Rect x={0} y={H * 0.45} width={W} height={H * 0.55} fill="url(#cornerR)" />
        {swirls.map((d, i) => <Path key={`s${i}`} d={d} fill={w.swirl} />)}
        {waves.map((d, i) => <Path key={i} d={d} stroke={w.wave} strokeWidth={i % 2 ? 1.2 : 2} fill="none" opacity={0.9 - i * 0.12} />)}
        {waves.map((d, i) => <Path key={`b${i}`} d={d} stroke={w.wave} strokeWidth={0.9} fill="none" opacity={0.55} transform={`translate(0 ${10 + i * 3})`} />)}
        {BUBBLES.map(([x, y, r], i) => (
          <Bubble key={i} cx={x * W} cy={y * H} r={r} rim={w.bubbleRim} />
        ))}
      </Svg>
    </View>
  );
});

/** A droplet: translucent body, bright rim, a specular crescent top-left and a soft glint bottom-right. */
function Bubble({ cx, cy, r, rim }: { cx: number; cy: number; r: number; rim: string }) {
  return <>
    <Circle cx={cx} cy={cy} r={r} fill="url(#bub)" stroke={rim} strokeWidth={r > 12 ? 1.4 : 0.9} strokeOpacity={0.85} />
    <Ellipse cx={cx - r * 0.38} cy={cy - r * 0.42} rx={r * 0.32} ry={r * 0.16} fill="#FFFFFF" opacity={0.95} transform={`rotate(-35 ${cx - r * 0.38} ${cy - r * 0.42})`} />
    {r > 10 ? <Circle cx={cx + r * 0.45} cy={cy + r * 0.48} r={r * 0.09} fill="#FFFFFF" opacity={0.7} /> : null}
  </>;
}

const styles = StyleSheet.create({ root: { flex: 1, overflow: "hidden" }, fill: { flex: 1 } });
