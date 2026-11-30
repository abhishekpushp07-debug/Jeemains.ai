// One mock on a track's page (dark glass): its number in the track's colour, its name and size, and what the student
// can do with it: Start, Resume (with the time left), its score (opens the result), or "Coming soon".
import React from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { Glyph } from "@/src/components/Glyph";
import { Press, T } from "@/src/components/ui";
import { colors } from "@/src/theme";
import { fmtClock } from "@/src/navigation";
import { Mock } from "./data";
import { Track } from "./tracks";

export function MockRow({ m, track, label, meta, badge, next, onPress, testID }: {
  m: Omit<Mock, "n">; track: Track; label: string; meta: string; badge: string; next?: boolean; onPress: () => void; testID: string;
}) {
  const L = track.look;
  const soon = m.state === "soon";
  const scored = m.state === "done" && m.score != null && !!m.max;
  const what = soon ? "coming soon" : m.state === "start" ? "start" : m.state === "resume" ? `resume${m.left ? `, ${fmtClock(m.left)} left` : ""}`
    : scored ? `score ${m.score} of ${m.max}, open result` : "submitted, open result";
  return <Press testID={testID} onPress={onPress} disabled={soon} scaleTo={0.985} accessibilityLabel={`${label}. ${meta}. ${what}`}
    accessibilityState={{ disabled: soon }} style={[styles.row, next && { borderColor: L.line, backgroundColor: colors.custom_s2GlassLine }]}>
    {soon ? <View style={[styles.badge, styles.badgeSoon]}><T w="heavy" size={15} color={colors.custom_s2Faint}>{badge}</T></View>
      : <LinearGradient colors={[L.bright, L.deep]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.badge}>
        <T w="heavy" size={15} color={colors.custom_s2Ink}>{badge}</T>
      </LinearGradient>}
    <View style={styles.copy}>
      {next ? <T testID={`${testID}-next`} w="heavy" size={9.5} color={L.gold} style={styles.caps}>NEXT UP</T> : null}
      <T w="bold" size={16} color={soon ? colors.custom_s2Muted : colors.custom_s2Ink} numberOfLines={1}>{label}</T>
      <T size={12.5} color={colors.custom_s2Faint} numberOfLines={1}>{meta}</T>
    </View>
    {soon ? <View testID={`${testID}-soon`} style={styles.soon}>
      <Glyph name="lock-outline" size={15} color={colors.custom_s2Faint} />
      <T w="semibold" size={12} color={colors.custom_s2Faint}>Coming soon</T>
    </View> : m.state === "start" ? <View testID={`${testID}-start`} style={[styles.pill, { backgroundColor: L.bright }]}>
      <T w="bold" size={14} color={L.onAction}>Start</T>
    </View> : m.state === "resume" ? <View testID={`${testID}-resume`} style={styles.right}>
      <View style={[styles.pill, styles.outline, { borderColor: L.gold }]}><T w="bold" size={14} color={L.gold}>Resume</T></View>
      {m.left ? <T w="bold" size={10} color={colors.custom_s2Muted} style={styles.caps}>{fmtClock(m.left)} LEFT</T> : null}
    </View> : <View testID={`${testID}-done`} style={styles.right}>
      {scored ? <T w="heavy" size={19} color={colors.custom_s2Ink}>{m.score}<T w="semibold" size={13} color={colors.custom_s2Muted}>/{m.max}</T></T>
        : <T w="semibold" size={13} color={colors.custom_s2Muted}>Submitted</T>}
      <T w="bold" size={10} color={L.light} style={styles.caps}>RESULT ›</T>
    </View>}
  </Press>;
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: 14, minHeight: 76, paddingHorizontal: 14, paddingVertical: 12, borderRadius: 18, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  badge: { width: 46, height: 46, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  badgeSoon: { backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine },
  copy: { flex: 1, minWidth: 0, gap: 1 },
  caps: { letterSpacing: 1.4 },
  soon: { flexDirection: "row", alignItems: "center", gap: 5 },
  right: { alignItems: "flex-end", gap: 4 },
  pill: { minWidth: 84, height: 40, paddingHorizontal: 18, borderRadius: 999, alignItems: "center", justifyContent: "center" },
  outline: { borderWidth: 1.5, height: 36 },
});
