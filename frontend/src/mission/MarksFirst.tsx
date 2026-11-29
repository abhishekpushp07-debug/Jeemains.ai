// A fresh test's result, first of all: its marks. Score, sahi / galat / chhode, accuracy and each subject's marks, all
// from the result itself (nothing more is asked of the website). "View Analysis" is there twice: a big button at the
// bottom, and a thin bar at the top that fills in five seconds. Either one, or the five seconds running out, brings up
// the Mission card as a pop-up (ShareGate.tsx); from there the Analysis always opens. Leaving here before that keeps the
// result's lock (gate.ts), so the next opening starts from the marks again.
import React, { useEffect, useState } from "react";
import { ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import Animated, { Easing, useAnimatedStyle, useSharedValue, withTiming } from "react-native-reanimated";
import { Press, T } from "@/src/components/ui";
import { DCard, Pill, ScreenHeader } from "@/src/components/design";
import { LearningStat } from "@/src/components/LearningTheme";
import { Glyph } from "@/src/components/Glyph";
import { colors, space, subjectColor } from "@/src/theme";
import { fmtSpent } from "@/src/navigation";
import { ShareGate } from "./ShareGate";

const WAIT = 5000; // the bar at the top fills in this long; then the Mission card comes up by itself

export function MarksFirst({ r, onBack, onOpen }: { r: any; onBack: () => void; onOpen: () => void }) {
  const insets = useSafeAreaInsets();
  const narrow = useWindowDimensions().width < 360;
  const [ask, setAsk] = useState(false);
  const fill = useSharedValue(0);
  useEffect(() => {
    fill.value = withTiming(1, { duration: WAIT, easing: Easing.linear });
    const t = setTimeout(() => setAsk(true), WAIT);
    return () => clearTimeout(t);
  }, [fill]);
  const bar = useAnimatedStyle(() => ({ width: `${fill.value * 100}%` }));
  const view = () => setAsk(true);
  const s = r.summary || {};
  const subjects = Object.entries(s.subjects || {}) as [string, any][];
  const line = [s.accuracy != null ? `Accuracy ${s.accuracy}%` : "", r.rules ? `+${r.rules.correct} / ${r.rules.wrong} / 0` : "", s.total_seconds ? `${fmtSpent(s.total_seconds)} used` : ""].filter(Boolean).join(" · ");

  return <View testID="result-marks" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
    <ScreenHeader testID="result-marks-header" backTestID="result-back-button" title={r.title || "Result"} eyebrow={r.exam ? `${r.exam} · Result` : "Result"} onBack={onBack} />
    <Press testID="result-marks-timer" onPress={view} accessibilityLabel="View Analysis" scaleTo={0.99} style={styles.timer}>
      <View style={styles.timerRow}>
        <T w="heavy" size={12.5} color={colors.brandText}>View Analysis</T>
        <Glyph name="chevron-right" size={16} color={colors.brandText} />
      </View>
      <View style={styles.track}><Animated.View style={[styles.fill, bar]} /></View>
    </Press>
    <ScrollView contentContainerStyle={{ padding: space.lg, paddingTop: space.md, gap: space.md }} showsVerticalScrollIndicator={false}>
      <LinearGradient testID="result-marks-card" colors={[colors.brandSecondary, colors.custom_series]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.score}>
        <T w="bold" size={11} color={colors.custom_whiteA70} style={styles.kicker}>TEST SUBMIT HO GAYA · AAPKE MARKS</T>
        <T testID="result-marks-score" w="heavy" size={narrow ? 38 : 44} color={colors.onSurfaceInverse}>{s.score}<T w="semibold" size={20} color={colors.custom_whiteA70}> / {s.maximum}</T></T>
        {line ? <T testID="result-marks-line" size={12.5} color={colors.custom_whiteA70}>{line}</T> : null}
      </LinearGradient>
      <View style={styles.stats}>
        <LearningStat testID="result-marks-correct" label="Sahi" value={s.correct ?? 0} tone="completed" />
        <LearningStat testID="result-marks-incorrect" label="Galat" value={s.incorrect ?? 0} tone="error" />
        <LearningStat testID="result-marks-skipped" label="Chhode" value={s.skipped ?? 0} tone="active" />
      </View>
      {subjects.length ? <DCard testID="result-marks-subjects" style={{ gap: space.md }}>
        <T w="heavy" size={16}>Subject-wise</T>
        {subjects.map(([name, g]) => <View key={name} testID={`result-marks-subject-${name.toLowerCase()}`} style={{ gap: 6 }}>
          <View style={styles.subjectRow}>
            <T w="bold" size={14} color={subjectColor(name)} numberOfLines={1} style={{ flexShrink: 1 }}>{name}</T>
            <T w="bold" size={13}>{g.score} marks · {g.correct}/{g.count} sahi</T>
          </View>
          <View style={styles.subjectTrack}>
            <View style={{ width: `${g.count ? Math.min(100, (g.correct / g.count) * 100) : 0}%`, height: "100%", backgroundColor: subjectColor(name) }} />
          </View>
        </View>)}
      </DCard> : null}
    </ScrollView>
    <View style={[styles.foot, { paddingBottom: insets.bottom + space.md }]}>
      <Pill testID="result-marks-view" kind="brand" size="lg" label="View Analysis" iconRight="arrow-right" onPress={view} />
    </View>
    {ask ? <ShareGate title={r.title} onOpen={onOpen} /> : null}
  </View>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  timer: { marginHorizontal: space.lg, gap: 6, minHeight: 44, justifyContent: "center" },
  timerRow: { flexDirection: "row", alignItems: "center", justifyContent: "flex-end", gap: 2 },
  track: { height: 4, borderRadius: 2, overflow: "hidden", backgroundColor: colors.custom_qFresh },
  fill: { height: "100%", backgroundColor: colors.brandPrimary },
  score: { gap: space.sm, borderRadius: 24, padding: 20, borderWidth: 1, borderColor: colors.brandLine },
  kicker: { letterSpacing: 1.2 },
  stats: { flexDirection: "row", gap: space.sm },
  subjectRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", gap: space.sm },
  subjectTrack: { height: 8, borderRadius: 4, overflow: "hidden", backgroundColor: colors.custom_qFresh },
  foot: { paddingHorizontal: space.lg, paddingTop: space.sm, borderTopWidth: 1, borderTopColor: colors.custom_barLine, backgroundColor: colors.surface },
});
