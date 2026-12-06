import React from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { Icon, T } from "@/src/components/ui";
import { colors, radius, space } from "@/src/theme";
import type { Look } from "./config";
import type { Slide } from "./slides";

// The body of one slide: a big lit icon, the words, up to three numbers and up to three rows. Drawn, never a photo,
// so a slide is ready the moment its numbers are.
export const SlideCard = React.memo(function SlideCard({ slide, look, testID }: { slide: Slide; look: Look; testID?: string }) {
  return (
    <View testID={testID} style={styles.body}>
      <View style={styles.hero}>
        <LinearGradient colors={[look.accent + "55", look.accent + "00"]} style={styles.glow} start={{ x: 0.5, y: 0.5 }} end={{ x: 1, y: 1 }} />
        <View style={[styles.disc, slide.soon && styles.discSoon, { borderColor: look.accent }]}>
          <Icon name={slide.soon ? "clock-outline" : look.icon} size={64} color={look.accent} />
        </View>
      </View>
      {slide.eyebrow ? <T w="heavy" size={11} color={colors.custom_s2Faint} style={styles.eyebrow} numberOfLines={1}>{slide.eyebrow}</T> : null}
      <T testID={testID ? `${testID}-title` : undefined} w="heavy" size={28} color={colors.custom_s2Ink} style={styles.center} numberOfLines={2}>{slide.title}</T>
      {slide.subtitle ? <T size={15} color={colors.custom_s2Muted} style={styles.center} numberOfLines={3}>{slide.subtitle}</T> : null}
      {slide.stats?.length ? (
        <View style={styles.stats}>
          {slide.stats.slice(0, 3).map(s => (
            <View key={s.label} style={styles.stat}>
              <T w="heavy" size={22} color={colors.custom_s2Ink} numberOfLines={1}>{s.value}</T>
              <T w="semibold" size={11} color={colors.custom_s2Muted} numberOfLines={1}>{s.label}</T>
            </View>
          ))}
        </View>
      ) : null}
      {slide.rows?.length ? (
        <View style={styles.rows}>
          {slide.rows.slice(0, 3).map((r, i) => (
            <View key={`${i}-${r.title}`} style={[styles.row, i > 0 && styles.rowLine]}>
              <View style={[styles.dot, { backgroundColor: look.accent }]} />
              <View style={{ flex: 1 }}>
                <T w="bold" size={14} color={colors.custom_s2Ink} numberOfLines={1}>{r.title}</T>
                {r.sub ? <T size={12} color={colors.custom_s2Muted} numberOfLines={1}>{r.sub}</T> : null}
              </View>
            </View>
          ))}
        </View>
      ) : null}
    </View>
  );
});

const styles = StyleSheet.create({
  body: { flex: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: space.xl, gap: space.sm },
  hero: { width: 160, height: 160, alignItems: "center", justifyContent: "center", marginBottom: space.lg },
  glow: { position: "absolute", width: 160, height: 160, borderRadius: 80 },
  disc: { width: 120, height: 120, borderRadius: 60, borderWidth: 2, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_s2Glass },
  discSoon: { borderStyle: "dashed" },
  eyebrow: { letterSpacing: 2 },
  center: { textAlign: "center" },
  stats: { flexDirection: "row", gap: space.sm, marginTop: space.lg, alignSelf: "stretch" },
  stat: { flex: 1, alignItems: "center", paddingVertical: space.md, borderRadius: radius.md, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine },
  rows: { alignSelf: "stretch", marginTop: space.lg, borderRadius: radius.md, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine, paddingHorizontal: space.lg },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, paddingVertical: space.md },
  rowLine: { borderTopWidth: 1, borderTopColor: colors.custom_s2GlassLine },
  dot: { width: 8, height: 8, borderRadius: 4 },
});
