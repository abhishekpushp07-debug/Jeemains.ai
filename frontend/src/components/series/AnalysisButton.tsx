// The "Analysis" button on the series day cards: a small pill of ruby glass (see-through ruby face, a high white gloss, a
// glint that crosses from corner to corner and a white-and-rose rim that runs round it). Opens the day's analysis.
// maxHeight is a last guard: whatever its parent does, the button stays a button (AITS on a big Android phone, 9 Dec 2026);
// it leaves room for the label and note at the largest phone font size (1.6x).
import React from "react";
import { StyleSheet, View } from "react-native";
import { Icon, Press, T } from "@/src/components/ui";
import { Shine } from "@/src/analysis/Shine";
import { colors, space } from "@/src/theme";

const GLASS = [colors.custom_glassRuby, colors.custom_glassRubyDeep] as const;
const RIM = [colors.custom_glassRubyRim, colors.custom_glassRubyRose, colors.custom_glassRubyRim, colors.custom_chipBlood] as const;

/** `big` = the today card's button, which carries the marks themselves. */
export function AnalysisButton({ onPress, testID, label = "Analysis dekho", note, big }: { onPress: () => void; testID: string; label?: string; note?: string; big?: boolean }) {
  return <Press testID={testID} onPress={onPress} accessibilityRole="button" accessibilityLabel={note ? `${label}. ${note}` : label} scaleTo={0.97} style={[styles.wrap, big && styles.wrapBig]}>
    <Shine radius={22} ring={1.5} tones={GLASS} edge={RIM} gloss={colors.custom_glassRubyGloss} glint={colors.custom_chipBloodGlint}
      band={46} part={40} corner face={[styles.face, big && styles.big]}>
      <Icon name="chart-donut" size={big ? 20 : 16} color={colors.custom_chipBloodInk} />
      <View style={{ flexShrink: 1 }}>
        <T w="heavy" size={big ? 16 : 13} color={colors.custom_chipBloodInk} numberOfLines={1}>{label}</T>
        {note ? <T w={big ? "bold" : undefined} size={big ? 11.5 : 10.5} color={colors.custom_chipBloodSoft} numberOfLines={1}>{note}</T> : null}
      </View>
    </Shine>
  </Press>;
}

const styles = StyleSheet.create({
  wrap: { borderRadius: 22, alignSelf: "flex-start", maxHeight: 72 },
  wrapBig: { maxHeight: 84 },
  face: { flexDirection: "row", alignItems: "center", gap: space.sm, minHeight: 44, paddingHorizontal: 16, paddingVertical: 8 },
  big: { minHeight: 50, paddingHorizontal: 18, gap: space.md },
});
