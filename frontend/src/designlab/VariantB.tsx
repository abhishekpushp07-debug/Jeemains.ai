// Phase 34d Design Lab B, Ink & Pearl: the whole page sits on a deep, subject-tinted teal-indigo field (in the light
// theme too); chapters are bright, lucid pearl tiles that glow on it: a light selection on a darker shade.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { Icon } from "@/src/icons/Icon";
import { lab, radius, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { WaterBar as DeepBar, WaterSwitch as DeepSwitch } from "@/src/tint/water";
import { type Cls, type LabData, LookHeader } from "./data";
import { LabCard, RowBody, Tap } from "./parts";

export function VariantB({ data, cls, setCls }: { data: LabData; cls: Cls; setCls: (c: Cls) => void }) {
  const insets = useSafeAreaInsets();
  const { colors, scheme } = useTheme();
  const light = scheme === "light";
  const h = useHues();
  const t = data.totals;
  // the tiles: pearl with the light theme's ink in the light look; frosted light glass with white text in navy
  const ink = light ? colors.text : lab.onDeep, soft = light ? colors.textSecondary : lab.onDeepSoft, faint = light ? colors.textTertiary : lab.onDeepSoft;
  return (
    <View testID="lab-variant-b" style={[styles.page, { paddingTop: insets.top + 16 }]}>
      <View style={styles.head}>
        <View style={styles.top}>
          <View style={[styles.chip, { borderColor: lab.onDeepFaint, backgroundColor: lab.deepTrack }]}><Icon name={data.icon} size={20} color={lab.onDeep} /></View>
          <View style={{ flex: 1 }}>
            <T variant="eyebrow" style={{ color: lab.onDeepSoft, letterSpacing: 1.6 }}>{`${data.exam} · WIT CARDS`}</T>
            <T variant="title" style={{ color: lab.onDeep }}>{data.subject}</T>
          </View>
          <Icon name="star" size={20} color={lab.onDeepSoft} />
        </View>
        <DeepSwitch testID="lab-b-class" value={cls} onChange={setCls} />
        <View style={{ gap: 8 }}>
          <T variant="caption" style={{ color: lab.onDeepSoft }}>{`${t.chapters} chapters · ${t.cards} Wit Cards · ${t.seen} seen`}</T>
          <DeepBar value={t.cards ? t.seen / t.cards : 0} />
        </View>
      </View>
      {data.blocks.map((b) => (
        <View key={b.group ?? "all"} style={{ gap: 10 }}>
          {b.group ? (
            <View style={styles.group}>
              <View style={[styles.dot, { backgroundColor: h[subjectHueKey(b.group)].stroke }]} />
              <T variant="eyebrow" style={{ color: lab.onDeepSoft }}>{b.group.toUpperCase()}</T>
            </View>
          ) : null}
          {b.chapters.map((c) => (
            <Tap key={c.id} c={c} testID={`lab-b-row-${c.id}`} style={[styles.tile, { backgroundColor: lab.pearl[light ? "light" : "dark"], borderColor: lab.pearlRim[light ? "light" : "dark"], boxShadow: lab.tileShadow[light ? "light" : "dark"] }]}>
              <View style={[styles.sheen, { backgroundColor: lab.tileSheen[light ? "light" : "dark"] }]} />
              <RowBody c={c} data={data} hue={h[subjectHueKey(c.group ?? c.subject)]} ink={ink} soft={soft} faint={faint} />
            </Tap>
          ))}
        </View>
      ))}
      <LookHeader label="ITS WIT CARD" onDeep />
      {/* on the deep field the light card gets an opaque pearl backing, so its glass stays white and its text crisp */}
      <LabCard data={data} hue={h[subjectHueKey(data.subject)]} pearl={light}
        frame={light ? (card) => <View style={{ borderRadius: radius.xl, backgroundColor: lab.pearl.light, boxShadow: lab.tileShadow.light }}>{card}</View> : undefined} />
    </View>
  );
}

const styles = StyleSheet.create({
  page: { paddingHorizontal: 16, gap: 12 },
  head: { gap: 14, marginBottom: 6 },
  top: { flexDirection: "row", alignItems: "center", gap: 12 },
  chip: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  group: { flexDirection: "row", alignItems: "center", gap: 8, marginTop: 6 },
  dot: { width: 6, height: 6, borderRadius: 3 },
  tile: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14, borderRadius: 22, borderWidth: 1, overflow: "hidden" },
  sheen: { position: "absolute", top: 0, left: 24, right: 24, height: 1 },
});
