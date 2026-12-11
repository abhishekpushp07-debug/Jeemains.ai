// Exam chooser (pocket l): first open, calm screen with the logo and two glass choices.
import { useRouter } from "expo-router";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { LogoMark, Wordmark } from "@/src/brand/Logo";
import { EXAM_COPY } from "@/src/exam/examCopy";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { useMotion } from "@/src/motion/MotionProvider";
import { Exam, usePrefs } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const CHOICES: { exam: Exam; testID: string }[] = [
  { exam: "JEE", testID: "chooser-jee" },
  { exam: "NEET", testID: "chooser-neet" },
];

export default function Choose() {
  const insets = useSafeAreaInsets();
  const { height, width } = useWindowDimensions();
  const { setExam } = usePrefs();
  const { animate } = useMotion();
  const { colors } = useTheme();
  const router = useRouter();
  const compact = height < 760 || width < 370;

  const pick = (e: Exam) => { setExam(e); router.replace("/home"); };
  const enter = (i: number) => (animate ? FadeInDown.duration(460).delay(80 + i * 70) : undefined);

  return (
    <Screen testID="chooser-screen">
      <ScrollView contentContainerStyle={[styles.content, { paddingTop: insets.top + (compact ? 40 : 72), paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 20 : 24 }]} showsVerticalScrollIndicator={false}>
        <Animated.View entering={enter(0)} style={styles.brand}>
          <LogoMark testID="chooser-logo" size={compact ? 64 : 76} />
          <Wordmark testID="chooser-wordmark" height={compact ? 20 : 23} />
        </Animated.View>

        <View style={styles.spacer} />

        <Animated.View entering={enter(1)} style={styles.head}>
          <T testID="chooser-title" variant="title" accessibilityRole="header">Choose your exam</T>
          <T variant="callout" tone="secondary">Rank, Rapid Fire and Stories follow it. You can change it any time in Me.</T>
        </Animated.View>

        <View style={styles.list}>
          {CHOICES.map((c, i) => (
            <Animated.View key={c.exam} entering={enter(2 + i)}>
              <PressScale testID={c.testID} accessibilityRole="button" accessibilityLabel={c.exam} onPress={() => pick(c.exam)}>
                <GlassCard style={[styles.choice, compact && styles.choiceCompact]} radius={22}>
                  <View style={styles.choiceWords}>
                    <T variant="title" style={styles.choiceTitle}>{c.exam}</T>
                    <T variant="callout" tone="secondary" numberOfLines={1}>{EXAM_COPY[c.exam].rapidFire}</T>
                  </View>
                  <View style={[styles.chev, { borderColor: colors.hairline, backgroundColor: colors.surfaceSecondary }]}>
                    <Icon name="chevronRight" size={18} color={colors.onSurface} />
                  </View>
                </GlassCard>
              </PressScale>
            </Animated.View>
          ))}
        </View>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { flexGrow: 1 },
  brand: { alignItems: "center", gap: 16 },
  spacer: { flexGrow: 1, minHeight: 40, maxHeight: 120 },
  head: { gap: 8, marginBottom: 20 },
  list: { gap: 12 },
  choice: { flexDirection: "row", alignItems: "center", paddingHorizontal: 22, paddingVertical: 20, gap: 12 },
  choiceCompact: { paddingHorizontal: 18, paddingVertical: 16 },
  choiceWords: { flex: 1, gap: 4 },
  choiceTitle: { letterSpacing: 0.4 },
  chev: { width: 38, height: 38, borderRadius: 19, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
