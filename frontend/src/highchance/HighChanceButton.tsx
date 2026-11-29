// JEE Main's "High chance questions" button: as big as Misfire's "Naya mock banao", so it is the first thing the thumb
// finds. A glossy face of baby pink and rose (the two keep changing places) with a ray of light that crosses from one
// corner to the opposite one, and rose, blood red, white and light gold running round its edge. Its words are blood red
// so they read on the light face. `soon`: the website has not put the questions up yet ("Jald aa raha hai").
// On a phone set to less motion it rests.
import React from "react";
import { StyleSheet, View, useWindowDimensions } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { colors, hcEdge } from "@/src/theme";

const PINK = [colors.custom_hcPink, colors.custom_hcRose] as const;

export function HighChanceButton({ testID, soon, onPress }: { testID: string; soon: boolean; onPress: () => void }) {
  const { width } = useWindowDimensions();
  const narrow = width < 360, tiny = width < 340; // the smallest phones: the round pieces give way so the name is never cut
  return <Press testID={testID} onPress={onPress} accessibilityLabel={`High chance questions. questions based on highly repetitive concepts${soon ? ". Jald aa raha hai" : ""}`}
    scaleTo={0.97} style={styles.wrap}>
    <Shine radius={24} ring={3} tones={PINK} edge={hcEdge} gloss={colors.custom_seriesPastelGloss} glint={colors.custom_seriesPastelGlint}
      band={64} part={40} corner face={[styles.face, narrow && styles.faceNarrow, tiny && styles.faceTiny]}>
      <View style={[styles.mark, narrow && styles.markNarrow, tiny && styles.markTiny]}><Icon name="bullseye-arrow" size={tiny ? 20 : narrow ? 22 : 26} color={colors.custom_hcBlood} /></View>
      <View style={styles.words}>
        {soon ? <View testID={`${testID}-soon`} style={styles.soon}><T w="heavy" size={9.5} color={colors.custom_chipBloodInk} style={styles.soonWord} numberOfLines={1}>JALD AA RAHA HAI</T></View> : null}
        <T testID={`${testID}-label`} w="heavy" size={tiny ? 16 : narrow ? 17 : 20} color={colors.custom_hcBlood} numberOfLines={2} style={styles.label}>High chance questions</T>
        <T testID={`${testID}-line`} w="semibold" size={12.5} color={colors.custom_hcSoft} numberOfLines={2}>questions based on highly repetitive concepts</T>
      </View>
      <View style={[styles.go, narrow && styles.goNarrow, tiny && styles.goTiny]}><Icon name="arrow-right" size={tiny ? 15 : narrow ? 17 : 19} color={colors.custom_hcPink} /></View>
    </Shine>
  </Press>;
}

const styles = StyleSheet.create({
  // The solid maroon behind the edge lets Android draw the shade too.
  wrap: { borderRadius: 24, backgroundColor: colors.custom_hcDeep, shadowColor: colors.custom_hcDeep, shadowOpacity: 0.4, shadowRadius: 14, shadowOffset: { width: 0, height: 8 }, elevation: 10 },
  // 100 points for the face and 3 for the edge on each side: the size of Misfire's "Naya mock banao".
  face: { minHeight: 100, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 14 },
  faceNarrow: { gap: 10, paddingHorizontal: 12 },
  faceTiny: { gap: 8, paddingHorizontal: 10 },
  mark: { width: 50, height: 50, borderRadius: 25, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_hcGlass, borderWidth: 1, borderColor: colors.custom_hcLine },
  markNarrow: { width: 42, height: 42, borderRadius: 21 },
  markTiny: { width: 36, height: 36, borderRadius: 18 },
  words: { flex: 1, minWidth: 0, gap: 3 },
  label: { letterSpacing: -0.4 },
  soon: { alignSelf: "flex-start", borderRadius: 6, paddingHorizontal: 7, paddingVertical: 2, backgroundColor: colors.custom_chipBlood },
  soonWord: { letterSpacing: 1.2 },
  go: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_hcBlood },
  goNarrow: { width: 32, height: 32, borderRadius: 16 },
  goTiny: { width: 28, height: 28, borderRadius: 14 },
});
