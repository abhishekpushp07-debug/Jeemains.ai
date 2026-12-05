// Under one of our questions on a shift's card: "Yeh sawaal yahan bhi hai", every place this same question appears in the
// app (the website's `locations`, oldest first): its section (AITS, PYQ, High Chance, Chapter-wise, Bloodline, Wing Fire,
// Mocks) and its label ("AITS Mock 12 · Q 5"). Only read: a tap opens nothing (the owner, 5 Dec 2026), so no test starts
// by mistake. The 2025 and 2026 PYQs appear only here, as a place, never as a real paper. No places: nothing is drawn.
import React from "react";
import { StyleSheet, View } from "react-native";
import { T } from "@/src/components/ui";
import { colors } from "@/src/theme";
import type { Place } from "./api";

export function Places({ places, testID }: { places?: Place[]; testID: string }) {
  const rows = Array.isArray(places) ? places.filter((p) => p && typeof p.section === "string" && typeof p.label === "string" && p.label) : [];
  if (!rows.length) return null;
  return <View testID={testID} style={styles.box}>
    <T testID={`${testID}-title`} w="heavy" size={11} color={colors.custom_goldDeep}>Yeh sawaal yahan bhi hai</T>
    {rows.map((p, i) => <View key={`${p.section}-${p.label}`} testID={`${testID}-${i}`} style={styles.row}>
      <View style={styles.section}><T w="heavy" size={10} color={colors.custom_matchedInk} numberOfLines={1}>{p.section}</T></View>
      <T testID={`${testID}-${i}-label`} w="semibold" size={12.5} color={colors.custom_softText} style={styles.label}>{p.label}</T>
    </View>)}
  </View>;
}

const styles = StyleSheet.create({
  box: { gap: 6, marginTop: 10, paddingTop: 10, borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  row: { flexDirection: "row", alignItems: "flex-start", gap: 8 },
  section: { flexShrink: 0, maxWidth: "45%", paddingHorizontal: 8, paddingVertical: 2, borderRadius: 10, borderWidth: 1, borderColor: colors.custom_matchedLine, backgroundColor: colors.custom_card },
  label: { flex: 1, minWidth: 0, lineHeight: 18 },
});
