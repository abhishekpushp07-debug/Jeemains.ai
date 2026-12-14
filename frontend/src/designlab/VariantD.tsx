// Phase 34d Design Lab D, Water Glass: a light pearl-aqua page; the selection panel is a deeper, water-like frosted
// teal glass sheet (a refraction highlight, a luminous rim); the list sits on lighter pearl; the subject's hue only in
// markers.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Marker, subjectHueKey, useHues } from "@/src/tint/tint";
import { useWater, WaterBar, WaterSheet, WaterSwitch } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { type Cls, type LabData, LookHeader } from "./data";
import { LabCard, RowBody, Tap } from "./parts";

export function VariantD({ data, cls, setCls }: { data: LabData; cls: Cls; setCls: (c: Cls) => void }) {
  const insets = useSafeAreaInsets();
  const { ink } = useWater(data.exam);
  const h = useHues();
  const t = data.totals;
  return (
    <View testID="lab-variant-d" style={{ gap: 14 }}>
      <WaterSheet exam={data.exam} style={{ marginHorizontal: 12, marginTop: insets.top + 8 }}>
        <View style={styles.top}>
          <View style={[styles.chip, { borderColor: ink.faint, backgroundColor: ink.track }]}><Icon name={data.icon} size={20} color={ink.on} /></View>
          <View style={{ flex: 1 }}>
            <T variant="eyebrow" style={{ color: ink.soft, letterSpacing: 1.6 }}>{`${data.exam} · WIT CARDS`}</T>
            <T variant="title" style={{ color: ink.on }}>{data.subject}</T>
          </View>
          <Icon name="star" size={20} color={ink.soft} />
        </View>
        <WaterSwitch testID="lab-d-class" value={cls} onChange={setCls} exam={data.exam} />
        <View style={{ gap: 8 }}>
          <T variant="caption" style={{ color: ink.soft }}>{`${t.chapters} chapters · ${t.cards} Wit Cards · ${t.seen} seen`}</T>
          <WaterBar value={t.cards ? t.seen / t.cards : 0} />
        </View>
      </WaterSheet>
      <View style={styles.list}>
        {data.blocks.map((b) => (
          <View key={b.group ?? "all"} style={{ gap: 10 }}>
            {b.group ? <T variant="eyebrow" tone="tertiary" style={{ marginTop: 6 }}>{b.group.toUpperCase()}</T> : null}
            {b.chapters.map((c) => {
              const hue = h[subjectHueKey(c.group ?? c.subject)];
              return (
                <Tap key={c.id} c={c} testID={`lab-d-row-${c.id}`} style={{}}>
                  <GlassCard style={styles.row}>
                    <Marker color={hue.stroke} top={18} bottom={18} left={7} />
                    <RowBody c={c} data={data} hue={hue} />
                  </GlassCard>
                </Tap>
              );
            })}
          </View>
        ))}
        <LookHeader label="ITS WIT CARD" />
        <LabCard data={data} hue={h.teal} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  top: { flexDirection: "row", alignItems: "center", gap: 12 },
  chip: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  list: { paddingHorizontal: 16, gap: 12 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14 },
});
