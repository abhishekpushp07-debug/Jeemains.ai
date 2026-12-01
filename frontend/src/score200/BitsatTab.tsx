// BITSAT under Score 200: one small baby-pink tab under the two cards. It opens BITSAT's own page (/exam/bitsat), the
// one its Home tile used to open, with all of its practice. Gone with BITSAT when the owner hides it on the website.
import React from "react";
import { StyleSheet } from "react-native";
import { useRouter } from "expo-router";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors } from "@/src/theme";
import { useExam } from "@/src/api/examCatalog";

const SLUG = "bitsat";

export function BitsatTab() {
  const router = useRouter();
  const { exam } = useExam(SLUG);
  if (!exam || exam.shown === false) return null;
  const name = exam.name || "BITSAT";
  return <Press testID="s200-bitsat" onPress={() => router.push(`/exam/${SLUG}` as any)} accessibilityLabel={`${name} chapter-wise mocks`} scaleTo={0.96} style={styles.tab}>
    <T w="heavy" size={13} color={colors.custom_seriesPinkInk}>{name}</T>
    <T w="semibold" size={12} color={colors.custom_seriesPinkInk}>· chapter-wise mocks</T>
    <Glyph name="chevron-right" size={14} color={colors.custom_seriesPinkInk} stroke={2} />
  </Press>;
}

const styles = StyleSheet.create({
  tab: { alignSelf: "flex-start", flexDirection: "row", alignItems: "center", gap: 5, minHeight: 44, paddingLeft: 16, paddingRight: 12, borderRadius: 999,
    backgroundColor: colors.custom_seriesPink, borderWidth: 1, borderColor: colors.custom_seriesPinkDeep },
});
