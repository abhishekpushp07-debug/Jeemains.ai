// "Soon" screens (pocket u + Revision 2): the Quiz, Rank, Battles and Mission tabs, and the subject / Colleges pages
// (mode "page": a back button on top, no tab bar), until their phases land.
import { useRouter } from "expo-router";
import { afterPaint } from "@/src/kit/afterPaint";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import Animated, { FadeInDown } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { SOON_NOTE } from "@/src/exam/examCopy";
import { GlassCard, GlassPill, PressScale, RoundButton } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { LOOPS, useMotion } from "@/src/motion/MotionProvider";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { useWaterHue, WaterWash } from "@/src/tint/water";

type Action = { label: string; testID: string; onPress: () => void };

/** `water` (Phase 36c): the Water Glass finish (pearl-aqua page, the card in the exam's water hue). */
export function SoonScreen({ id, title, subtitle, art, mode = "tab", note = SOON_NOTE, action, action2, eyebrow, water }: {
  id: string; title: string; subtitle?: string; eyebrow?: string; art: (size: number) => React.ReactNode; mode?: "tab" | "page"; note?: string; action?: Action; action2?: Action; water?: boolean; // 120b: a second action
}) {
  const hue = useWaterHue();
  const insets = useSafeAreaInsets();
  const { width, height } = useWindowDimensions();
  const tabPad = useTabContentPad();
  const pad = mode === "page" ? insets.bottom + 28 : tabPad;
  const { animate } = useMotion();
  const { colors } = useTheme();
  const router = useRouter();
  const compact = width < 370 || height < 760;
  const back = () => (router.canGoBack() ? router.back() : router.replace("/home"));
  return (
    <Screen testID={`${id}-screen`} opaque={mode === "page"}>
      {water ? <WaterWash /> : null}
      <ScrollView contentContainerStyle={[styles.content, { paddingTop: insets.top + 16, paddingBottom: pad, paddingHorizontal: compact ? 18 : 20 }]} showsVerticalScrollIndicator={false}>
        {mode === "page" ? (
          <View style={styles.backRowTop}>
            <RoundButton testID={`${id}-back`} accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
          </View>
        ) : null}
        {eyebrow ? <T testID={`${id}-eyebrow`} variant="eyebrow" tone="tertiary" style={styles.eyebrow}>{eyebrow.toUpperCase()}</T> : null}
        <T testID={`${id}-title`} variant="display" accessibilityRole="header">{title}</T>
        {subtitle ? <T testID={`${id}-subtitle`} variant="callout" tone="secondary" style={styles.sub}>{subtitle}</T> : <View style={styles.subGap} />}
        <Animated.View entering={animate && LOOPS ? FadeInDown.duration(380) : undefined}>
          <GlassCard testID={`${id}-soon-card`} tint={water ? hue : undefined} style={[styles.card, compact && styles.cardCompact]}>
            {art(compact ? 132 : 168)}
            <GlassPill testID={`${id}-soon-note`} style={styles.pill}>
              <Icon name="sparkle" size={14} color={water ? hue.stroke : colors.brandPrimary} />
              <T testID={`${id}-note-text`} variant="label" style={styles.noteText}>{note}</T>
            </GlassPill>
            {action ? (
              <PressScale testID={action.testID} accessibilityRole="button" accessibilityLabel={action.label} onPress={action.onPress} style={[styles.cta, { backgroundColor: colors.ctaBg, borderColor: colors.hairline }]}>
                <T variant="label" style={{ color: colors.ctaText }}>{action.label}</T>
              </PressScale>
            ) : null}
            {action2 ? (
              <PressScale testID={action2.testID} accessibilityRole="button" accessibilityLabel={action2.label} onPress={action2.onPress} style={[styles.cta, { backgroundColor: colors.ctaBg, borderColor: colors.hairline }]}>
                <T variant="label" style={{ color: colors.ctaText }}>{action2.label}</T>
              </PressScale>
            ) : null}
          </GlassCard>
        </Animated.View>
        {mode === "tab" && !action ? <PressScale testID={`${id}-back-home`} accessibilityRole="button" accessibilityLabel="Back to Home" onPress={() => afterPaint(() => router.navigate("/home"))} style={[styles.back, { borderColor: colors.hairline, backgroundColor: colors.surfaceSecondary }]}>
          <View style={styles.backRow}>
            <Icon name="home" size={17} color={colors.onSurface} />
            <T variant="label">Back to Home</T>
          </View>
        </PressScale> : null}
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  content: { flexGrow: 1 },
  sub: { marginTop: 4, marginBottom: 24 },
  subGap: { height: 20 },
  eyebrow: { marginBottom: 4 },
  backRowTop: { marginBottom: 14, alignSelf: "flex-start" },
  noteText: { flexShrink: 1, textAlign: "center" },
  cta: { height: 48, paddingHorizontal: 26, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center", alignSelf: "center" },
  card: { alignItems: "center", paddingVertical: 32, paddingHorizontal: 20, gap: 24 },
  cardCompact: { paddingVertical: 24, gap: 18 },
  pill: { alignSelf: "center" },
  back: { marginTop: 16, alignSelf: "flex-start", height: 44, paddingHorizontal: 16, borderRadius: 22, borderWidth: 1, justifyContent: "center" },
  backRow: { flexDirection: "row", alignItems: "center", gap: 8 },
});
