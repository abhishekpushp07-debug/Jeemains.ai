// Phase 4 page kit: a sticky glass header (back, title, optional right action) over a scrolling body.
import { useRouter } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale, RoundButton } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { BounceIcon, Skeleton } from "@/src/kit/feedback";
import { useTheme } from "@/src/theme";
import { InnerWash } from "@/src/tint/tint";
import { T } from "@/src/type/Text";

/** `wash` (Phase 34c): the study screens' light-teal base with the exam's faint glow (Rapid Fire's pages keep theirs). */
export function Page({ testID, title, subtitle, right, children, scroll = true, wash = false }: {
  testID: string; title: string; subtitle?: string; right?: React.ReactNode; children: React.ReactNode; scroll?: boolean; wash?: boolean;
}) {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const head = (
    <View style={[styles.head, { paddingTop: insets.top + 10 }]}>
      <RoundButton testID={`${testID}-back`} accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={() => (router.canGoBack() ? router.back() : router.replace("/home"))} />
      <View style={{ flex: 1 }}>
        <T testID={`${testID}-title`} variant="title" numberOfLines={2} accessibilityRole="header" style={styles.title}>{title}</T>
        {subtitle ? <T variant="caption" tone="secondary">{subtitle}</T> : null}
      </View>
      {right}
    </View>
  );
  return (
    <Screen testID={testID}>
      {wash ? <InnerWash /> : null}
      {head}
      {scroll ? <ScrollView contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + 24 }]} showsVerticalScrollIndicator={false}>{children}</ScrollView> : children}
    </Screen>
  );
}

export function IconAction({ testID, icon, label, onPress, on }: { testID: string; icon: IconName; label: string; onPress: () => void; on?: boolean }) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress} style={[styles.action, { borderColor: colors.hairline, backgroundColor: colors.glassTop }]}>
      <BounceIcon on={!!on}><Icon name={icon} size={19} color={on ? colors.text : colors.iconMuted} strokeWidth={on ? 2 : 1.6} filled={on} /></BounceIcon>
    </PressScale>
  );
}

export function Loading({ testID }: { testID: string }) {
  return <View testID={testID} style={{ paddingTop: 4 }}><Skeleton rows={5} testID={`${testID}-skeleton`} /></View>; // kit: skeleton shimmer
}

const styles = StyleSheet.create({
  head: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingBottom: 10 },
  title: { fontSize: 24, lineHeight: 30 },
  body: { paddingHorizontal: 16, gap: 12, paddingTop: 4 },
  action: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  loading: { paddingVertical: 48, alignItems: "center" },
});
