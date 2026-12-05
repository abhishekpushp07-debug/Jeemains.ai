// JEE Main page, under the big "High chance questions" button: the "Chapter-wise mock" button and the coverage line,
// only when the website says chapter-wise is open for this student. "Mere High chance mocks" then opens the new list
// (every mock, Start / Resume / Result); while it is closed the line opens My Tests, as it always has.
import React, { useCallback } from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useAuth } from "@/src/auth";
import { Icon, Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { MyPapersLine } from "@/src/components/MyPapersLine";
import { useListFocus } from "@/src/useListFocus";
import { colors, space } from "@/src/theme";
import { useCoverage, useCwOpen } from "./api";
import { CoverageLine } from "./parts";

export function CwEntry() {
  const router = useRouter();
  const { user } = useAuth();
  const uid = user?.id || "";
  const { open, again } = useCwOpen(uid);
  const cov = useCoverage(uid, open);
  const covAgain = cov.revalidate;
  useListFocus(useCallback(() => { again(); covAgain(); }, [again, covAgain]));
  if (!open) return null;
  return <View testID="jee-hc-cw" style={styles.wrap}>
    <Press testID="jee-hc-cw-button" onPress={() => router.push("/high-chance/chapterwise")} scaleTo={0.98}
      accessibilityLabel="Chapter-wise mock. Apne chapters chuno, weightage ya khud chuno" style={styles.button}>
      <View style={styles.mark}><Icon name="book-check-outline" size={22} color={colors.custom_hcBlood} /></View>
      <View style={styles.words}>
        <T w="heavy" size={17} color={colors.custom_hcBlood}>Chapter-wise mock</T>
        <T w="semibold" size={12.5} color={colors.custom_hcSoft} numberOfLines={2}>Apne chapters chuno · weightage ya sawaal khud chuno</T>
      </View>
      <View style={styles.go}><Icon name="arrow-right" size={17} color={colors.custom_hcPink} /></View>
    </Press>
    {cov.data ? <CoverageLine testID="jee-hc-coverage" coverage={cov.data} onPress={() => router.push("/high-chance/mine")} /> : null}
  </View>;
}

/** "Mere High chance mocks": the new list when chapter-wise is open, My Tests (High chance results) otherwise. */
export function HcMineLine() {
  const router = useRouter();
  const { user } = useAuth();
  const { open } = useCwOpen(user?.id || "");
  if (!open) return <MyPapersLine kind="high_chance" label="Mere High chance mocks" testID="exam-destination-high-chance-mine" />;
  return <Press testID="exam-destination-high-chance-mine" accessibilityRole="button" accessibilityLabel="Mere High chance mocks. Start, Resume aur Result"
    scaleTo={0.99} style={styles.line} onPress={() => router.push("/high-chance/mine")}>
    <Glyph name="history" size={18} color={colors.custom_savedBlue} />
    <T w="semibold" size={14} style={styles.grow} numberOfLines={1}>Mere High chance mocks</T>
    <Glyph name="chevron-right" size={16} color={colors.custom_dim} />
  </Press>;
}

const styles = StyleSheet.create({
  wrap: { gap: space.sm },
  grow: { flex: 1, minWidth: 0 },
  button: { flexDirection: "row", alignItems: "center", gap: 12, minHeight: 76, paddingHorizontal: 14, paddingVertical: 12, borderRadius: 22, borderWidth: 2, borderColor: colors.custom_hcRose, backgroundColor: colors.custom_card },
  mark: { width: 44, height: 44, borderRadius: 22, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_hcPink },
  words: { flex: 1, minWidth: 0, gap: 2 },
  go: { width: 34, height: 34, borderRadius: 17, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_hcBlood },
  line: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 48, paddingHorizontal: space.md, borderRadius: 14, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card },
});
