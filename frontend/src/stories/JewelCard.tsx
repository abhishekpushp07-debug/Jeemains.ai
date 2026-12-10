import React, { useEffect, useState } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { Keyframe } from "react-native-reanimated";
import { LinearGradient } from "expo-linear-gradient";
import { Icon, T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { useLowMotion } from "@/src/motion";
import { Diamond } from "@/src/rank/Diamond";
import { JEWELS } from "@/src/rank/JewelFace";
import { TOOL_JEWEL } from "@/src/rank/ToolGrid";
import { radius, space, storyFx } from "@/src/theme";
import type { Look, Tile } from "./config";
import type { Slide } from "./slides";

// A live story's slide as a jewel tile (Stories 2.0, plan/plan.md "jewel-box"): the Rank tab's tile family made big. The
// story's two colours from corner to corner (a Rank slide: that tool's own jewel, with the diamond in its corner), gloss
// on the upper half, a glint that crosses corner to corner, and a thin edge of the story's colours that keeps running.
// A title that starts with a number shows that number big, counting up from 0. The card rises 12 points as it comes.
// Reduce Motion or a phone that cannot keep up: everything still (Shine and useLowMotion decide, as on the Rank tab).
// The rise runs only on the story in front: measured on a turned side of the cube (a neighbour drawn ahead), the web
// kept that squeezed width on the card, so the card is drawn afresh (no rise) there and rises once it is in front.
export const RISE = new Keyframe({ 0: { opacity: 0, transform: [{ translateY: 12 }] }, 100: { opacity: 1, transform: [{ translateY: 0 }] } }).duration(220);
const COUNT_MS = 600;

/** "30 asli papers" → 30 and "asli papers"; a title without a leading number has no big number. */
export function bigNumber(title: string): { n: number; rest: string } | null {
  const m = /^(\d{1,6})\s+(\S.*)$/.exec(title);
  return m ? { n: Number(m[1]), rest: m[2] } : null;
}

export const JewelCard = React.memo(function JewelCard({ slide, look, front = true }: { slide: Slide; look: Look; front?: boolean }) {
  const low = useLowMotion();
  // A short phone (an SE-sized one): a smaller number and title, two rows at most, so the card stays clear of the buttons.
  const compact = useWindowDimensions().height < 760;
  const rank = slide.kind === "rank" && slide.tool ? JEWELS[TOOL_JEWEL[slide.tool]] : null;
  const tile: Tile = rank ?? look.tile;
  const big = bigNumber(slide.title);
  return (
    <Animated.View key={front ? "front" : "side"} testID={rank ? `story-jewel-${slide.tool}` : "story-jewel"} entering={low || !front ? undefined : RISE} style={styles.wrap}>
      <Shine radius={28} ring={2} edge={tile.edge} gloss={tile.gloss} glint={tile.glint} band={56} part={34} corner face={[styles.face, compact && styles.faceCompact]}
        backdrop={<LinearGradient pointerEvents="none" colors={[tile.from, tile.to]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />}>
        {rank ? <View testID="story-gem" pointerEvents="none" style={styles.gem}><Diamond width={72} tint={tile.ink} sparkle opacity={0.5} /></View> : null}
        <View style={styles.top}>
          <View style={[styles.chip, { backgroundColor: tile.chip, borderColor: tile.line }]}>
            <Icon name={slide.icon ?? look.icon} size={20} color={tile.ink} />
          </View>
          {slide.eyebrow ? <T w="heavy" size={11} color={tile.soft} style={styles.eyebrow} numberOfLines={2}>{slide.eyebrow}</T> : null}
        </View>
        {big ? <CountUp testID="story-slide-big" value={big.n} color={tile.ink} still={low} size={compact ? 48 : 60} /> : null}
        <T testID="story-slide-title" w="heavy" size={big ? 22 : compact ? 24 : 28} color={tile.ink} numberOfLines={2} style={styles.title}>{big ? big.rest : slide.title}</T>
        {slide.subtitle ? <T size={compact ? 14 : 15} color={tile.soft} numberOfLines={compact ? 2 : 3}>{slide.subtitle}</T> : null}
        {slide.stats?.length ? (
          <View style={styles.stats}>
            {slide.stats.slice(0, 3).map(s => (
              <View key={s.label} style={styles.stat}>
                <T w="heavy" size={20} color={tile.ink} numberOfLines={1}>{s.value}</T>
                <T w="semibold" size={11} color={tile.soft} numberOfLines={1}>{s.label}</T>
              </View>
            ))}
          </View>
        ) : null}
        {slide.rows?.length ? (
          <View style={styles.rows}>
            {slide.rows.slice(0, compact ? 2 : 3).map((r, i) => (
              <View key={`${i}-${r.title}`} style={[styles.row, i > 0 && styles.rowLine]}>
                <View style={[styles.dot, { backgroundColor: tile.line }]} />
                <View style={styles.rowText}>
                  <T w="bold" size={14} color={tile.ink} numberOfLines={1}>{r.title}</T>
                  {r.sub ? <T size={12} color={tile.soft} numberOfLines={1}>{r.sub}</T> : null}
                </View>
              </View>
            ))}
          </View>
        ) : null}
      </Shine>
    </Animated.View>
  );
});

/** The big number, counting from 0 in 600 ms; screen readers hear the slide's whole title instead (the viewer's label). */
export function CountUp({ value, color, still, size, testID }: { value: number; color: string; still: boolean; size: number; testID: string }) {
  const [shown, setShown] = useState(still ? value : 0);
  useEffect(() => {
    if (still || value <= 0) { setShown(value); return; }
    let frame = 0;
    const t0 = Date.now();
    const tick = () => {
      const k = Math.min(1, (Date.now() - t0) / COUNT_MS);
      setShown(Math.round(value * (1 - Math.pow(1 - k, 3))));
      if (k < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [value, still]);
  return <T testID={testID} w="heavy" size={size} color={color} style={[styles.big, { lineHeight: Math.round(size * 1.1) }]} accessibilityElementsHidden importantForAccessibility="no-hide-descendants">{String(shown)}</T>;
}

const styles = StyleSheet.create({
  wrap: { alignSelf: "stretch" },
  face: { padding: space.xl, gap: space.sm },
  faceCompact: { padding: space.lg, gap: space.xs },
  gem: { position: "absolute", right: -10, bottom: -12 },
  top: { flexDirection: "row", alignItems: "center", gap: space.md, marginBottom: space.xs },
  chip: { width: 40, height: 40, borderRadius: 20, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  eyebrow: { flex: 1, letterSpacing: 1.5 },
  big: { fontVariant: ["tabular-nums"] },
  title: { lineHeight: 30 },
  stats: { flexDirection: "row", gap: space.sm, marginTop: space.md },
  stat: { flex: 1, minWidth: 0, alignItems: "center", paddingVertical: space.md, borderRadius: radius.md, backgroundColor: storyFx.glass, borderWidth: 1, borderColor: storyFx.glassLine },
  rows: { marginTop: space.md, borderRadius: radius.md, backgroundColor: storyFx.glass, borderWidth: 1, borderColor: storyFx.glassLine, paddingHorizontal: space.lg },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, paddingVertical: space.md },
  rowLine: { borderTopWidth: 1, borderTopColor: storyFx.glassLine },
  dot: { width: 8, height: 8, borderRadius: 4 },
  rowText: { flex: 1, minWidth: 0 },
});
