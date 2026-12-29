// Exam chooser (pocket l): first open, calm screen with the logo and two glass choices.
// Phase 36c: on the pearl-aqua page, each exam is a water-glass card in its own tint (JEE pale teal water, NEET
// baby-pink + light-teal water). Words and the pick are unchanged.
import { useRouter } from "expo-router";
import { LinearGradient } from "@/src/kit/Gradient";
import { ScrollView, StyleSheet, useWindowDimensions, View, type StyleProp, type ViewStyle } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { RubyWordmark } from "@/src/brand/RubyWordmark";
import { EXAM_COPY } from "@/src/exam/examCopy";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { LOOPS, useMotion } from "@/src/motion/MotionProvider";
import { Exam, usePrefs } from "@/src/prefs/PrefsProvider";
import { T } from "@/src/type/Text";
import { WaterWash } from "@/src/tint/water";
import { useTheme, water } from "@/src/theme";
import { soft } from "@/src/tint/tint";

const CHOICES: { exam: Exam; testID: string }[] = [
  { exam: "JEE", testID: "chooser-jee" },
  { exam: "NEET", testID: "chooser-neet" },
];

export default function Choose() {
  const insets = useSafeAreaInsets();
  const { height, width } = useWindowDimensions();
  const { setExam } = usePrefs();
  const { animate } = useMotion();
  const router = useRouter();
  const compact = height < 760 || width < 370;

  const pick = (e: Exam) => { setExam(e); router.replace("/home"); };
  const enter = (i: number) => (animate && LOOPS ? FadeInDown.duration(460).delay(80 + i * 70) : undefined); // P133b: no entrance stagger

  return (
    <Screen testID="chooser-screen" opaque>
      <WaterWash />
      <ScrollView contentContainerStyle={[styles.content, { paddingTop: insets.top + (compact ? 40 : 72), paddingBottom: insets.bottom + 28, paddingHorizontal: compact ? 20 : 24 }]} showsVerticalScrollIndicator={false}>
        <Animated.View entering={enter(0)} style={styles.brand}>
          {/* Phase 75: the owner's ruby wordmark on our glass page (replaces the orb mark + outlined wordmark) */}
          <View testID="chooser-logo" accessible accessibilityRole="image" accessibilityLabel="Wit Cards">
            <RubyWordmark testID="chooser-wordmark" height={compact ? 78 : 94} />
          </View>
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
                <WaterChoice exam={c.exam} testID={`${c.testID}-card`} style={[styles.choice, compact && styles.choiceCompact]}>
                  <View style={styles.choiceWords}>
                    <T variant="title" style={styles.choiceTitle}>{c.exam}</T>
                    <T variant="callout" tone="secondary" numberOfLines={1}>{EXAM_COPY[c.exam].rapidFire}</T>
                  </View>
                  <Chevron exam={c.exam} />
                </WaterChoice>
              </PressScale>
            </Animated.View>
          ))}
        </View>
      </ScrollView>
    </Screen>
  );
}

/** An exam's water-glass card: glass in its own tint (JEE pale teal water; NEET baby pink into light teal water). */
function WaterChoice({ exam, testID, style, children }: { exam: Exam; testID: string; style: StyleProp<ViewStyle>; children: React.ReactNode }) {
  const { scheme } = useTheme();
  const h = water.hue[scheme === "light" ? "light" : "dark"];
  const wash: [string, string, ...string[]] = exam === "JEE" ? [soft(h.JEE, 0.26), soft(h.JEE, 0.08), soft(h.JEE, 0.18)] : [soft(h.NEET, 0.3), soft(h.NEET, 0.06), soft(h.JEE, 0.22)];
  return (
    <GlassCard testID={testID} radius={22} tint={h[exam]} style={style}>
      <View pointerEvents="none" style={[StyleSheet.absoluteFill, styles.wash]}>
        <LinearGradient colors={wash} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
      </View>
      {children}
    </GlassCard>
  );
}

/** The round chevron in the card's water hue. */
function Chevron({ exam }: { exam: Exam }) {
  const { colors, scheme } = useTheme();
  const h = water.hue[scheme === "light" ? "light" : "dark"][exam];
  return (
    <View style={[styles.chev, { borderColor: soft(h, 0.5), backgroundColor: colors.glassTop }]}>
      <Icon name="chevronRight" size={18} color={h.ink} />
    </View>
  );
}

const styles = StyleSheet.create({
  content: { flexGrow: 1 },
  brand: { alignItems: "center", gap: 16 },
  spacer: { flexGrow: 1, minHeight: 40, maxHeight: 120 },
  head: { gap: 8, marginBottom: 20 },
  list: { gap: 12 },
  choice: { flexDirection: "row", alignItems: "center", paddingHorizontal: 20, paddingVertical: 20, gap: 12 },
  choiceCompact: { paddingHorizontal: 16, paddingVertical: 16 },
  choiceWords: { flex: 1, gap: 4 },
  choiceTitle: { letterSpacing: 0.4 },
  wash: { borderRadius: 22, overflow: "hidden" },
  chev: { width: 38, height: 38, borderRadius: 19, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
