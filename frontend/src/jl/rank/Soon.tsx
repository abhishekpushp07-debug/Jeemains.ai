// "Jald aa raha hai" inside a Rank tool's form, in the form's own colour, with the way back to Rank World (Phase 27;
// Phase 28 also uses it for the exams that come later inside CUT OFF and COLLEGE WORLD).
import React from "react";
import { StyleSheet, View } from "react-native";
import { T } from "@/src/jl/components/ui";
import { Glyph } from "@/src/jl/components/Glyph";
import { rankColors as colors, space } from "@/src/jl/theme";
import { ACCENTS, AccentContext, FormButton } from "./accent";

/** The exams of the reference switch; only JEE Main is open (REQ-726/737). */
export const LATER = [{ key: "bitsat", label: "BITSAT" }, { key: "comedk", label: "COMEDK" }, { key: "adv", label: "JEE Adv" }, { key: "wb", label: "WBJEE" }] as const;
export type Later = (typeof LATER)[number]["key"];

/** "Jald aa raha hai" inside a tool's form, in the form's own colour. */
export function SoonBody({ text, line, onWorld }: { text: string; line?: string; onWorld?: () => void }) {
  return <View style={styles.soon}>
    <View style={styles.soonIcon}><Glyph name="timer-sand" size={22} color={colors.onSurface} /></View>
    <T w="heavy" size={17} style={styles.center}>{text}</T>
    {line ? <T size={12.5} color={colors.custom_softText} style={styles.center}>{line}</T> : null}
    {onWorld ? <View style={styles.soonButton}><FormWorld onPress={onWorld} /></View> : null}
  </View>;
}

/** Back to Rank World, in Rank World's maroon. */
function FormWorld({ onPress }: { onPress: () => void }) {
  return <AccentContext.Provider value={ACCENTS.rank}><FormButton testID="rank-soon-world" label="Rank World kholo" onPress={onPress} /></AccentContext.Provider>;
}

const styles = StyleSheet.create({
  soon: { alignItems: "center", gap: space.sm, paddingVertical: space.md },
  soonIcon: { width: 48, height: 48, borderRadius: 24, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  soonButton: { alignSelf: "stretch", marginTop: space.sm },
  center: { textAlign: "center" },
});
