// Phase 34d Design Lab C, Gem Grid: chapters as a 2-column grid of glass tiles, each with its own soft gem tint cycling
// through 5 calm hues, a small icon chip and a progress ring; the Class switch and filters on a frosted darker strip.
import React, { useState } from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, Segmented } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ProgressRing } from "@/src/kit/motion2";
import { type HueKey, lab, useTheme } from "@/src/theme";
import { useExamHue, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { type Cls, type LabData, LookHeader } from "./data";
import { LabCard, Tap } from "./parts";

const GEMS: HueKey[] = ["sky", "violet", "amber", "green", "rose"];
const TABS = [{ value: "Class 11" as Cls, label: "Class 11", testID: "lab-c-class-11" }, { value: "Class 12" as Cls, label: "Class 12", testID: "lab-c-class-12" }];
type Filter = "all" | "cards" | "fav";

export function VariantC({ data, cls, setCls }: { data: LabData; cls: Cls; setCls: (c: Cls) => void }) {
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const { colors, scheme } = useTheme();
  const h = useHues();
  const ex = useExamHue();
  const [filter, setFilter] = useState<Filter>("all");
  const tileW = Math.floor((Math.min(width, 592) - 32 - 10) / 2);
  const keep = (id: string) => filter === "all" || (filter === "cards" ? (data.counts[id] ?? 0) > 0 : data.favs.includes(id));
  let k = 0;
  return (
    <View testID="lab-variant-c" style={{ gap: 14 }}>
      <View style={[styles.strip, { paddingTop: insets.top + 12, backgroundColor: lab.strip[scheme === "light" ? "light" : "dark"], borderColor: colors.rim }]}>
        <View style={styles.top}>
          <T variant="title">{data.subject}</T>
          <T variant="caption" tone="secondary">{`${data.exam} · ${data.totals.chapters} chapters`}</T>
        </View>
        <Segmented testID="lab-c-class" options={TABS} value={cls} onChange={setCls} accent={ex.stroke} />
        <View style={styles.filters}>
          {(["all", "cards", "fav"] as const).map((f) => (
            <PressScale key={f} testID={`lab-c-filter-${f}`} onPress={() => setFilter(f)} accessibilityRole="button" accessibilityState={{ selected: filter === f }}
              style={[styles.chip, { borderColor: filter === f ? (scheme === "light" ? ex.ink : ex.stroke) : colors.rim, backgroundColor: colors.glassTop }]}>
              <T variant="caption" style={{ color: filter === f ? (scheme === "light" ? ex.ink : colors.text) : colors.textSecondary }}>{f === "all" ? "All" : f === "cards" ? "With Wit Cards" : "Favourites"}</T>
            </PressScale>
          ))}
        </View>
      </View>
      <View style={styles.body}>
        {data.blocks.map((b) => {
          const list = b.chapters.filter((c) => keep(c.id));
          if (!list.length) return null;
          return (
            <View key={b.group ?? "all"} style={{ gap: 10 }}>
              {b.group ? <T variant="eyebrow" tone="tertiary" style={{ marginTop: 4 }}>{b.group.toUpperCase()}</T> : null}
              <View style={styles.grid}>
                {list.map((c) => {
                  const hue = h[GEMS[k++ % GEMS.length]];
                  const cards = data.counts[c.id] ?? 0;
                  return (
                    <Tap key={c.id} c={c} testID={`lab-c-tile-${c.id}`} style={{ width: tileW }}>
                      <GlassCard tint={hue} radius={22} style={styles.tile}>
                        <View style={styles.tileTop}>
                          <View style={[styles.gem, { borderColor: hue.wash.replace(/[\d.]+\)$/, "0.45)"), backgroundColor: colors.glassTop }]}>
                            <Icon name={data.icon} size={16} color={hue.stroke} />
                          </View>
                          {cards ? <ProgressRing value={(data.done[c.id] ?? 0) / cards} size={24} color={hue.stroke} /> : null}
                        </View>
                        <T variant="headline">{c.name}</T>
                        <T variant="caption" tone="secondary">{`${c.subtopics.length} subtopics`}</T>
                        <T variant="caption" tone="tertiary">{cards ? `${cards} Wit Cards` : "Soon"}{data.favs.includes(c.id) ? "  ★" : ""}</T>
                      </GlassCard>
                    </Tap>
                  );
                })}
              </View>
            </View>
          );
        })}
        <LookHeader label="ITS WIT CARD" />
        <LabCard data={data} hue={h[GEMS[0]]} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  strip: { paddingHorizontal: 16, paddingBottom: 14, gap: 12, borderBottomWidth: StyleSheet.hairlineWidth },
  top: { gap: 2 },
  filters: { flexDirection: "row", gap: 8, flexWrap: "wrap" },
  chip: { minHeight: 36, paddingHorizontal: 14, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  body: { paddingHorizontal: 16, gap: 12 },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 10 },
  tile: { padding: 14, gap: 6, minHeight: 150 },
  tileTop: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: 4 },
  gem: { width: 32, height: 32, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
