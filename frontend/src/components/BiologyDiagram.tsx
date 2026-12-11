import React, { useState } from "react";
import { Image, StyleSheet, View } from "react-native";
import Svg, { Circle, Ellipse, G, Line, Path, Text as SvgText } from "react-native-svg";
import { T } from "./ui";
import { colors, radius, space } from "@/src/theme";
import { ArtSpec, BIO_ART, BIO_IMAGES } from "./bioArt";

type Shape = { type: string; d?: string; cx?: number; cy?: number; rx?: number; ry?: number; fill?: string; stroke?: string; strokeWidth?: number };
export type Diagram = { kind: string; target: string; title: string; note: string; shapes: Shape[]; labels: { letter: string; x: number; y: number; toX: number; toY: number }[] };
const ink = (token?: string) => token ? colors[token as keyof typeof colors] || colors.onSurface : "none";

// The letters sit on a white picture, so their three colours stay the same in both themes (backend tools/bio_figure.py
// draws the same for the AI checks).
const MARK = { target: "#B45309", ink: "#374151", paper: "#FFFFFF", letter: "#111827" };
const ART_MAX_H = 250; // a tall picture is shown at most this high, so the options stay close on a small phone

/** A professional picture (src/components/bioArt.ts), bundled with the app (offline too), with the six letters over it. */
function ArtDiagram({ diagram, spec, testID }: { diagram: Diagram; spec: ArtSpec; testID: string }) {
  const [w, setW] = useState(0);
  const [bx, by, bw, bh] = spec.box, r = spec.r;
  const height = Math.min(w * bh / bw, ART_MAX_H), width = height * bw / bh;
  return <View testID={testID} style={styles.panel} accessibilityLabel={`${spec.title}. Identify highlighted label ${diagram.target}. ${spec.note}`}>
    <View style={styles.heading}>
      <T testID={`${testID}-title`} size={10} w="bold" color={colors.muted} style={styles.title}>{spec.title}</T>
      <T testID={`${testID}-target`} size={11} w="heavy" color={colors.custom_neonAmber}>LABEL {diagram.target}</T>
    </View>
    <View style={styles.paper} onLayout={(e) => setW(Math.round(e.nativeEvent.layout.width))}>
      {w ? <View testID={`${testID}-art`} style={{ width, height }}>
        <Image testID={`${testID}-picture`} source={BIO_IMAGES[diagram.kind]} style={{ width, height }} resizeMode="contain" />
        <Svg testID={`${testID}-drawing`} style={StyleSheet.absoluteFill} width={width} height={height} viewBox={`${bx} ${by} ${bw} ${bh}`}>
          {Object.entries(spec.labels).map(([letter, { at: [ax, ay], to: [tx, ty] }]) => {
            const on = letter === diagram.target, ink = on ? MARK.target : MARK.ink;
            return <G key={letter}>
              <Line x1={ax} y1={ay} x2={tx} y2={ty} stroke={MARK.paper} strokeWidth={r * 0.36} strokeLinecap="round" />
              <Line x1={ax} y1={ay} x2={tx} y2={ty} stroke={ink} strokeWidth={r * (on ? 0.2 : 0.13)} strokeLinecap="round" />
              <Circle cx={tx} cy={ty} r={r * 0.28} fill={ink} stroke={MARK.paper} strokeWidth={r * 0.1} />
              <Circle cx={ax} cy={ay} r={r} fill={on ? ink : MARK.paper} stroke={ink} strokeWidth={r * 0.14} />
              <SvgText testID={`${testID}-label-${letter.toLowerCase()}`} x={ax} y={ay + r * 0.38} textAnchor="middle" fontSize={r * 1.12} fontWeight="bold" fill={on ? MARK.paper : MARK.letter}>{letter}</SvgText>
            </G>;
          })}
        </Svg>
      </View> : null}
    </View>
    <T testID={`${testID}-note`} size={10} color={colors.muted}>{spec.note}</T>
    <T testID={`${testID}-credit`} size={9} color={colors.muted}>{spec.credit}</T>
  </View>;
}

// A card whose figure has a professional picture shows it; any other figure is the app's own vector drawing from the
// card JSON (readable offline too).
export function BiologyDiagram({ diagram, testID = "biology-diagram" }: { diagram?: Diagram | null; testID?: string }) {
  if (!diagram) return null;
  const spec = BIO_ART[diagram.kind];
  if (spec && BIO_IMAGES[diagram.kind]) return <ArtDiagram diagram={diagram} spec={spec} testID={testID} />;
  return <View testID={testID} style={styles.panel} accessibilityLabel={`${diagram.title}. Identify highlighted label ${diagram.target}. ${diagram.note}`}>
    <View style={styles.heading}>
      <T testID={`${testID}-title`} size={10} w="bold" color={colors.muted} style={styles.title}>{diagram.title}</T>
      <T testID={`${testID}-target`} size={11} w="heavy" color={colors.custom_neonAmber}>LABEL {diagram.target}</T>
    </View>
    <Svg testID={`${testID}-drawing`} width="100%" height={166} viewBox="0 0 320 194">
      {diagram.shapes.map((shape, i) => {
        const props = { fill: ink(shape.fill), stroke: ink(shape.stroke), strokeWidth: shape.strokeWidth || 0, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
        return shape.type === "ellipse" ? <Ellipse key={i} {...props} cx={shape.cx} cy={shape.cy} rx={shape.rx} ry={shape.ry} /> : <Path key={i} {...props} d={shape.d} />;
      })}
      {diagram.labels.map((label) => {
        const active = label.letter === diagram.target;
        const color = active ? colors.custom_neonAmber : colors.muted;
        return <G key={label.letter}>
          <Line x1={label.x} y1={label.y} x2={label.toX} y2={label.toY} stroke={color} strokeWidth={active ? 2 : 1} />
          <Circle cx={label.toX} cy={label.toY} r={active ? 3 : 2} fill={color} />
          <Circle cx={label.x} cy={label.y} r={10} fill={active ? colors.custom_neonAmber : colors.surfaceSecondary} stroke={color} />
          <SvgText testID={`${testID}-label-${label.letter.toLowerCase()}`} x={label.x} y={label.y + 4} textAnchor="middle" fontSize={12} fontWeight="bold" fill={active ? colors.custom_gameBg : colors.onSurface}>{label.letter}</SvgText>
        </G>;
      })}
    </Svg>
    <T testID={`${testID}-note`} size={10} color={colors.muted}>{diagram.note}</T>
  </View>;
}

const styles = StyleSheet.create({
  panel: { backgroundColor: colors.surface, borderRadius: radius.md, padding: space.sm, borderWidth: 1, borderColor: colors.border, gap: 2 },
  heading: { flexDirection: "row", alignItems: "center", gap: space.sm },
  title: { flex: 1 },
  paper: { backgroundColor: MARK.paper, borderRadius: radius.sm, alignItems: "center", overflow: "hidden", paddingVertical: 4 },
});