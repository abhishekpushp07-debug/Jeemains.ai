// Phase 4 page kit: a sticky glass header (back, title, optional right action) over a scrolling body.
import { useRouter } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale, RoundButton } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { BounceIcon } from "@/src/kit/feedback";
import { GlassSkeleton, type SkeletonShape } from "@/src/kit/WaterKit";
import { useTheme } from "@/src/theme";
import { InnerWash } from "@/src/tint/tint";
import { SheetButton, useSheetInk, WaterSheet, WaterWash } from "@/src/tint/water";
import { T } from "@/src/type/Text";

/** `wash` (Phase 34c): the study screens' light-teal base with the exam's faint glow (Rapid Fire's pages keep theirs). */
/** `wash="water"` (Phase 34e): the insides' Water Glass: the head on a water-glass sheet over the pearl-aqua page with its
 *  champagne-yellow hint. `head` replaces the head (the subject page draws its own sheet over the plain pearl-aqua page). */
export function Page({ testID, title, subtitle, right, children, scroll = true, wash = false, head: own }: {
  testID: string; title: string; subtitle?: string; right?: React.ReactNode; children: React.ReactNode; scroll?: boolean; wash?: boolean | "water"; head?: React.ReactNode;
}) {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const back = () => (router.canGoBack() ? router.back() : router.replace("/home"));
  const head = own ?? (wash === "water" ? (
    <WaterSheet style={[styles.sheet, { marginTop: insets.top + 8 }]}>
      <View style={styles.sheetRow}>
        <SheetButton testID={`${testID}-back`} label="Back" icon="chevronLeft" onPress={back} />
        <SheetTitle testID={testID} title={title} subtitle={subtitle} />
        {right}
      </View>
    </WaterSheet>
  ) : (
    <View style={[styles.head, { paddingTop: insets.top + 10 }]}>
      <RoundButton testID={`${testID}-back`} accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={back} />
      <View style={{ flex: 1 }}>
        <T testID={`${testID}-title`} variant="title" numberOfLines={2} accessibilityRole="header" style={styles.title}>{title}</T>
        {subtitle ? <T variant="caption" tone="secondary">{subtitle}</T> : null}
      </View>
      {right}
    </View>
  ));
  return (
    <Screen testID={testID}>
      {wash === "water" ? <WaterWash inside /> : own ? <WaterWash /> : wash ? <InnerWash /> : null}
      {head}
      {scroll ? <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 24 }]} showsVerticalScrollIndicator={false}>{children}</ScrollView> : children}
    </Screen>
  );
}

/** The title on a water sheet, in the sheet's ink. */
function SheetTitle({ testID, title, subtitle }: { testID: string; title: string; subtitle?: string }) {
  const ink = useSheetInk() ?? { on: "", soft: "" };
  return (
    <View style={{ flex: 1 }}>
      <T testID={`${testID}-title`} variant="title" numberOfLines={2} accessibilityRole="header" style={[styles.sheetTitle, { color: ink.on }]}>{title}</T>
      {subtitle ? <T variant="caption" style={{ color: ink.soft }}>{subtitle}</T> : null}
    </View>
  );
}

export function IconAction({ testID, icon, label, onPress, on }: { testID: string; icon: IconName; label: string; onPress: () => void; on?: boolean }) {
  const { colors } = useTheme();
  if (useSheetInk()) return <SheetButton testID={testID} icon={icon} label={label} onPress={onPress} on={on} />; // on a water sheet
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress} style={[styles.action, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
      <BounceIcon on={!!on}><Icon name={icon} size={19} color={on ? colors.text : colors.iconMuted} strokeWidth={on ? 2 : 1.6} filled={on} /></BounceIcon>
    </PressScale>
  );
}

/** Phase 36c: a glass shimmer skeleton shaped like what is coming (chapter rows, a chapter, a card deck). */
export function Loading({ testID, shape = "chapters" }: { testID: string; shape?: SkeletonShape }) {
  return <View testID={testID} style={{ paddingTop: 4 }}><GlassSkeleton shape={shape} testID={`${testID}-skeleton`} /></View>;
}

const styles = StyleSheet.create({
  head: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingBottom: 10 },
  title: { fontSize: 24, lineHeight: 30 },
  sheet: { marginHorizontal: 12, marginBottom: 10, paddingVertical: 15, paddingHorizontal: 15 },
  sheetRow: { flexDirection: "row", alignItems: "center", gap: 12 },
  sheetTitle: { fontSize: 22, lineHeight: 28 },
  body: { paddingHorizontal: 16, gap: 12, paddingTop: 4 },
  action: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  loading: { paddingVertical: 48, alignItems: "center" },
});
