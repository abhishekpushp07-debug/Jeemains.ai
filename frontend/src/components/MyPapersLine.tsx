// A section's thin "Mere papers" line: opens My Tests on Completed, narrowed to this section's kind of paper (the
// website's test_kind), so a section's results and analysis are one tap away from the section itself.
import React from "react";
import { StyleSheet } from "react-native";
import { useRouter } from "expo-router";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";

export function MyPapersLine({ kind, label, testID }: { kind: string; label: string; testID: string }) {
  const router = useRouter();
  return <Press testID={testID} accessibilityRole="button" accessibilityLabel={`${label}. Results aur analysis`} scaleTo={0.99} style={styles.line}
    onPress={() => router.push({ pathname: "/(tabs)/tests", params: { tab: "completed", kind, at: String(Date.now()) } })}>
    <Glyph name="history" size={18} color={colors.custom_savedBlue} />
    <T w="semibold" size={14} style={{ flex: 1 }} numberOfLines={1}>{label}</T>
    <Glyph name="chevron-right" size={16} color={colors.custom_dim} />
  </Press>;
}

const styles = StyleSheet.create({
  line: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 48, paddingHorizontal: space.md, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card },
});
