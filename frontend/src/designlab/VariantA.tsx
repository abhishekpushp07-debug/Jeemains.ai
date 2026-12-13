// Phase 34d Design Lab A, Deep Jewel Header: a rich, darker jewel panel in the subject's hue holds the title, the Class
// switch and the progress; the chapters below are luminous pearl glass cards. The card wears a jewel strip.
import { LinearGradient } from "expo-linear-gradient";
import React from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { lab, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { WaterBar as DeepBar, WaterSwitch as DeepSwitch } from "@/src/tint/water";
import { type Cls, type LabData, LookHeader } from "./data";
import { LabCard, RowBody, Tap } from "./parts";

export function VariantA({ data, cls, setCls }: { data: LabData; cls: Cls; setCls: (c: Cls) => void }) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const h = useHues();
  const jewel = lab.jewel[data.subject];
  const t = data.totals;
  return (
    <View testID="lab-variant-a" style={{ gap: 14 }}>
      <View style={[styles.panel, { marginTop: insets.top + 8 }]}>
        <LinearGradient colors={jewel} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
        <LinearGradient colors={[lab.gloss, "transparent"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 0.55 }} style={StyleSheet.absoluteFill} />
        <View style={[StyleSheet.absoluteFill, styles.rim, { borderColor: lab.onDeepFaint }]} />
        <View style={styles.top}>
          <View style={[styles.chip, { borderColor: lab.onDeepFaint, backgroundColor: lab.deepTrack }]}><Icon name={data.icon} size={22} color={lab.onDeep} /></View>
          <Icon name="star" size={20} color={lab.onDeepSoft} />
        </View>
        <T variant="eyebrow" style={{ color: lab.onDeepSoft, letterSpacing: 1.6 }}>{`${data.exam} · WIT CARDS`}</T>
        <T variant="display" style={{ color: lab.onDeep }}>{data.subject}</T>
        <DeepSwitch testID="lab-a-class" value={cls} onChange={setCls} />
        <View style={{ gap: 8 }}>
          <T variant="caption" style={{ color: lab.onDeepSoft }}>{`${t.chapters} chapters · ${t.cards} Wit Cards · ${t.seen} seen`}</T>
          <DeepBar value={t.cards ? t.seen / t.cards : 0} />
        </View>
      </View>
      <View style={styles.list}>
        {data.blocks.map((b) => (
          <View key={b.group ?? "all"} style={{ gap: 10 }}>
            {b.group ? <T variant="eyebrow" style={{ color: h[subjectHueKey(b.group)].ink === "#FFFFFF" ? colors.textTertiary : h[subjectHueKey(b.group)].ink, marginTop: 6 }}>{b.group.toUpperCase()}</T> : null}
            {b.chapters.map((c) => {
              const hue = h[subjectHueKey(c.group ?? c.subject)];
              return (
                <Tap key={c.id} c={c} testID={`lab-a-row-${c.id}`} style={{}}>
                  <GlassCard style={styles.row}><RowBody c={c} data={data} hue={hue} /></GlassCard>
                </Tap>
              );
            })}
          </View>
        ))}
        <LookHeader label="ITS WIT CARD" />
        <LabCard data={data} hue={h[subjectHueKey(data.subject)]} frame={(card) => (
          <View style={{ gap: 0 }}>
            <View style={styles.strip}>
              <LinearGradient colors={jewel} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
              <T variant="eyebrow" style={{ color: lab.onDeep, letterSpacing: 1.4 }}>{`${data.subject.toUpperCase()} · ${data.card?.cards.length ?? 0} WIT CARDS`}</T>
            </View>
            {card}
          </View>
        )} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  panel: { marginHorizontal: 12, borderRadius: 30, overflow: "hidden", padding: 20, gap: 12 },
  rim: { borderRadius: 30, borderWidth: 1 },
  top: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  chip: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  list: { paddingHorizontal: 16, gap: 12 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14 },
  strip: { borderTopLeftRadius: 22, borderTopRightRadius: 22, overflow: "hidden", paddingHorizontal: 18, paddingVertical: 10, marginBottom: -12, paddingBottom: 22 },
});
