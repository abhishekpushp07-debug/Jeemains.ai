// Misfire's "Naya mock banao" (the Mock and the Offline Misfire tabs): twice as deep as a normal button, so it is the
// first thing the thumb finds. A glossy face of baby sky blue and teal (the two keep changing places) with a ray of light
// that crosses from one corner to the opposite one, and aqua, teal, white, light peach and gold running round its edge.
// Its words are a deep navy so they read on the light face, and a deep shade under it lifts it off the dark-red card it
// sits on. Same size, words and screen as the button before it; on a phone set to less motion it rests.
import React from "react";
import { StyleSheet, View, useWindowDimensions } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { colors, mockEdge } from "@/src/theme";

const SKY = [colors.custom_mockSky, colors.custom_mockTeal] as const;

export function MakeMockButton({ testID, onPress }: { testID: string; onPress: () => void }) {
  const { width } = useWindowDimensions();
  const narrow = width < 360, tiny = width < 340; // the smallest phones: the round pieces give way so the name is never cut
  return <Press testID={testID} onPress={onPress} accessibilityLabel="Naya mock banao" scaleTo={0.97} style={styles.wrap}>
    <Shine radius={24} ring={3} tones={SKY} edge={mockEdge} gloss={colors.custom_seriesPastelGloss} glint={colors.custom_seriesPastelGlint}
      band={64} part={40} corner face={[styles.face, narrow && styles.faceNarrow, tiny && styles.faceTiny]}>
      <View style={[styles.flame, narrow && styles.flameNarrow, tiny && styles.flameTiny]}><Icon name="fire" size={tiny ? 20 : narrow ? 22 : 26} color={colors.custom_mockInk} /></View>
      <View style={styles.words}>
        <T testID={`${testID}-label`} w="heavy" size={tiny ? 16 : narrow ? 17 : 20} color={colors.custom_mockInk} numberOfLines={1} style={styles.label}>Naya mock banao</T>
        <T w="semibold" size={12.5} color={colors.custom_mockSoft} numberOfLines={2}>Subject, chapter aur ginti chuno</T>
      </View>
      <View style={[styles.go, narrow && styles.goNarrow, tiny && styles.goTiny]}><Icon name="arrow-right" size={tiny ? 15 : narrow ? 17 : 19} color={colors.custom_mockSky} /></View>
    </Shine>
  </Press>;
}

const styles = StyleSheet.create({
  // The solid teal behind the edge lets Android draw the shade too.
  wrap: { borderRadius: 24, backgroundColor: colors.custom_mockDeep, shadowColor: colors.custom_mockInk, shadowOpacity: 0.55, shadowRadius: 14, shadowOffset: { width: 0, height: 8 }, elevation: 10 },
  // 100 points for the face and 3 for the edge on each side: twice the 50 of the button before it.
  face: { minHeight: 100, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, paddingVertical: 14 },
  faceNarrow: { gap: 10, paddingHorizontal: 12 },
  faceTiny: { gap: 8, paddingHorizontal: 10 },
  goNarrow: { width: 32, height: 32, borderRadius: 16 },
  goTiny: { width: 28, height: 28, borderRadius: 14 },
  flame: { width: 50, height: 50, borderRadius: 25, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_mockGlass, borderWidth: 1, borderColor: colors.custom_mockLine },
  flameNarrow: { width: 42, height: 42, borderRadius: 21 },
  flameTiny: { width: 36, height: 36, borderRadius: 18 },
  words: { flex: 1, minWidth: 0, gap: 3 },
  label: { letterSpacing: -0.4 },
  go: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_mockInk },
});
