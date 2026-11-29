// Misfire's "Naya mock banao" (the Mock and the Offline Misfire tabs): twice as deep as a normal button, so it is the
// first thing the thumb finds. A glossy blood-red face with a glass glint from corner to corner and ruby, gold, white,
// rose and flame running round its edge (the series day cards' Analysis button, bigger), and a deep shade under it so it
// stands clear of the dark-red card it sits on. Same words, and the same screen it opens, as the button before it.
import React from "react";
import { StyleSheet, View, useWindowDimensions } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { bloodEdge, colors } from "@/src/theme";

const BLOOD = [colors.custom_chipBlood, colors.custom_chipBloodDeep] as const;

export function MakeMockButton({ testID, onPress }: { testID: string; onPress: () => void }) {
  const narrow = useWindowDimensions().width < 360;
  return <Press testID={testID} onPress={onPress} accessibilityLabel="Naya mock banao" scaleTo={0.97} style={styles.wrap}>
    <Shine radius={24} ring={3} tones={BLOOD} edge={bloodEdge} gloss={colors.custom_chipBloodGloss} glint={colors.custom_chipBloodGlint}
      band={64} part={40} corner face={[styles.face, narrow && styles.faceNarrow]}>
      <View style={[styles.flame, narrow && styles.flameNarrow]}><Icon name="fire" size={narrow ? 22 : 26} color={colors.custom_chipBloodInk} /></View>
      <View style={styles.words}>
        <T testID={`${testID}-label`} w="heavy" size={narrow ? 17 : 20} color={colors.custom_chipBloodInk} numberOfLines={1} style={styles.label}>Naya mock banao</T>
        <T w="semibold" size={12.5} color={colors.custom_chipBloodSoft} numberOfLines={2}>Subject, chapter aur ginti chuno</T>
      </View>
      <View style={[styles.go, narrow && styles.goNarrow]}><Icon name="arrow-right" size={narrow ? 17 : 19} color={colors.custom_chipBlood} /></View>
    </Shine>
  </Press>;
}

const styles = StyleSheet.create({
  // The solid red behind the edge lets Android draw the shade too.
  wrap: { borderRadius: 24, backgroundColor: colors.custom_chipBloodDeep, shadowColor: colors.custom_misfireRim, shadowOpacity: 0.7, shadowRadius: 14, shadowOffset: { width: 0, height: 8 }, elevation: 10 },
  // 100 points for the face and 3 for the edge on each side: twice the 50 of the button before it.
  face: { minHeight: 100, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 14 },
  faceNarrow: { gap: 10, paddingHorizontal: 12 },
  goNarrow: { width: 32, height: 32, borderRadius: 16 },
  flame: { width: 50, height: 50, borderRadius: 25, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_fireGlass, borderWidth: 1, borderColor: colors.custom_fireLine },
  flameNarrow: { width: 42, height: 42, borderRadius: 21 },
  words: { flex: 1, minWidth: 0, gap: 3 },
  label: { letterSpacing: -0.4 },
  go: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_chipBloodInk },
});
