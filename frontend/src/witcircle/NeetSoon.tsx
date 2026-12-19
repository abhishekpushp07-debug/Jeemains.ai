// Witcircle part 6: what a NEET tab shows while its content is not here yet: NEET's tests, PYQs and mocks come with
// neetlive.ai (plan/plan.md v4, phase 3). Honest, with the way to what works today.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { Button, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";

export function NeetSoon({ title, line, testID, eyebrow = "JALD AA RAHA HAI" }: { title: string; line: string; testID: string; eyebrow?: string }) {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  return (
    <View testID={testID} style={[st.root, { paddingTop: insets.top + space.xxl, paddingBottom: insets.bottom + space.xl }]}>
      <View style={st.badge}><Glyph name="clock-outline" size={30} color={colors.onBrandPrimary} stroke={1.6} /></View>
      <T w="bold" size={12} color={colors.brandText} style={st.eyebrow}>{eyebrow}</T>
      <T w="heavy" size={24} style={st.center}>{title}</T>
      <T size={14} color={colors.muted} style={st.center}>{line}</T>
      <Button testID={`${testID}-quiz`} label="Quiz kholo" icon="lightning-bolt-outline" color={colors.brandPrimary} onPress={() => router.push("/(tabs)/rapid")} style={st.button} />
    </View>
  );
}

const st = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.surface, alignItems: "center", paddingHorizontal: space.xl, gap: space.md },
  badge: { width: 72, height: 72, borderRadius: 24, alignItems: "center", justifyContent: "center", backgroundColor: colors.brandPrimary, marginBottom: space.sm },
  eyebrow: { letterSpacing: 1.2 },
  center: { textAlign: "center" },
  button: { alignSelf: "stretch", marginTop: space.lg },
});
