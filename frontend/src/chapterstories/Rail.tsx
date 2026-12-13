// Phase 34f: the chapter page's story rail (Instagram-like). One ring per subtopic: a round thumb (its first card's
// diagram or formula, else a water-glass monogram with the topic's number) and its short name. The ring is the exam's
// water gradient while the topic has unseen cards, soft grey once all are seen. Only topics with cards are on the rail
// (the rest stay "Soon" in the list below). The rail opens at the first ring with unseen cards.
import { LinearGradient } from "expo-linear-gradient";
import React, { memo, useEffect, useRef } from "react";
import { ScrollView, StyleSheet, View } from "react-native";

import { PressScale } from "@/src/glass/Glass";
import { useTheme, water, type Hue } from "@/src/theme";
import { useWater } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { Diagram, Formula, type Glyphs } from "@/src/witcards/WitCardView";
import type { Ring } from "./model";

export const RING = 66, THUMB = 58, CELL = 86, GAP = 8;

export function Thumb({ ring, glyphs, hue, size = THUMB }: { ring: Ring; glyphs: Glyphs; hue: Hue; size?: number }) {
  const { colors } = useTheme();
  const c = ring.cards[0];
  return (
    <View style={[styles.thumb, { width: size, height: size, borderRadius: size / 2, backgroundColor: colors.glassTop }]}>
      {c?.diagram ? <Diagram spec={c.diagram} width={size * 0.78} />
        : c?.formula_svg ? <View style={{ transform: [{ scale: 0.62 }] }}><Formula svg={c.formula_svg} glyphs={glyphs} maxWidth={size * 1.25} /></View>
        : (
          <View style={[StyleSheet.absoluteFill, styles.mono, { backgroundColor: hue.wash }]}>
            <T variant="label" style={{ color: hue.ink, fontSize: size > 40 ? 15 : 11 }}>{ring.section ?? String(ring.num)}</T>
          </View>
        )}
    </View>
  );
}

const RingCell = memo(function RingCell({ ring, seen, glyphs, hue, onOpen }: { ring: Ring; seen: string[]; glyphs: Glyphs; hue: Hue; onOpen: (r: Ring) => void }) {
  const { colors } = useTheme();
  const { look, ex } = useWater();
  const fresh = ring.cards.some((c) => !seen.includes(c.id));
  const state = fresh ? "new" : "seen";
  return (
    <PressScale testID={`story-ring-${ring.key}`} accessibilityRole="button" accessibilityLabel={`${ring.name}${fresh ? ", new cards" : ", seen"}`}
      accessibilityState={{ selected: fresh }} onPress={() => onOpen(ring)} style={styles.cell}>
      <View testID={`story-ring-${ring.key}-${state}`} style={styles.ringBox}>
        {fresh ? <LinearGradient colors={water.ring[ex]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.ring} />
          : <View style={[styles.ring, { borderWidth: 2.5, borderColor: water.ringSeen[look] }]} />}
        <View style={[styles.gapRing, { backgroundColor: colors.surface }]}>
          <Thumb ring={ring} glyphs={glyphs} hue={hue} />
        </View>
      </View>
      <T testID={`story-ring-${ring.key}-name`} variant="caption" numberOfLines={3} style={[styles.name, { color: colors.textSecondary }]}>{ring.name}</T>
    </PressScale>
  );
});

/** `lead` (Phase 34h): the Story streak flame pill, first on the rail. */
export function StoryRail({ rings, seen, glyphs, hue, onOpen, lead, leadW = 0 }: { rings: Ring[]; seen: string[]; glyphs: Glyphs; hue: Hue; onOpen: (r: Ring) => void; lead?: React.ReactNode; leadW?: number }) {
  const ref = useRef<React.ComponentRef<typeof ScrollView>>(null);
  // Opens at the first ring with unseen cards (decided once, when the rings first arrive).
  const first = rings.findIndex((r) => r.cards.some((c) => !seen.includes(c.id)));
  const placed = useRef(false);
  useEffect(() => {
    if (placed.current || !rings.length) return;
    placed.current = true;
    if (first > 0) requestAnimationFrame(() => ref.current?.scrollTo({ x: Math.max(0, leadW + first * (CELL + GAP) - 12), animated: false }));
  }, [rings, first, leadW]);
  return (
    <ScrollView ref={ref} testID="story-rail" horizontal showsHorizontalScrollIndicator={false} style={styles.rail} contentContainerStyle={styles.railRow}>
      {lead}
      {rings.map((r) => <RingCell key={r.key} ring={r} seen={seen} glyphs={glyphs} hue={hue} onOpen={onOpen} />)}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  rail: { flexGrow: 0, marginHorizontal: -16 },
  railRow: { paddingHorizontal: 16, gap: GAP, paddingTop: 2, paddingBottom: 2 },
  cell: { width: CELL, alignItems: "center", gap: 6, flexShrink: 0 },
  ringBox: { width: RING, height: RING, alignItems: "center", justifyContent: "center" },
  ring: { position: "absolute", left: 0, top: 0, width: RING, height: RING, borderRadius: RING / 2 },
  gapRing: { width: RING - 5, height: RING - 5, borderRadius: (RING - 5) / 2, alignItems: "center", justifyContent: "center" },
  thumb: { overflow: "hidden", alignItems: "center", justifyContent: "center" },
  mono: { alignItems: "center", justifyContent: "center" },
  name: { textAlign: "center", fontSize: 11, lineHeight: 14 },
});
