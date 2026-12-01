// Home: "Aage ke AITS · TEST", right under the All India card (or its bar), only on the owner's test account (the
// website answers every other account 404, and then nothing is drawn). Small and quiet next to the series card, with a
// TEST chip so it is never taken for the real day.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { Press, T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { actionOf, PassView } from "./data";

const pad = (n: number) => String(n).padStart(2, "0");

export function TestPassStrip({ pass }: { pass: PassView | null }) {
  const router = useRouter();
  if (!pass?.open) return null;
  const running = pass.days.find(d => actionOf(d).kind === "resume");
  const ready = pass.days.filter(d => d.state === "upcoming" && d.ready).length;
  const line = running ? `Day ${pad(running.day)} ka TEST chal raha hai · Resume` : ready ? `${ready} aane wale din ka TEST copy` : "Aane wale din ka paper abhi nahi laga";
  return (
    <Press testID="home-testpass-strip" onPress={() => router.push("/test-pass" as any)} scaleTo={0.985} style={styles.strip}
      accessibilityLabel={`Aage ke AITS, TEST. ${line}. Open`}>
      <View style={styles.chip}><T w="heavy" size={10.5} color={colors.warning} style={styles.caps}>TEST</T></View>
      <View style={styles.words}>
        <T w="heavy" size={14} color={colors.onSurface} numberOfLines={1}>Aage ke AITS</T>
        <T testID="home-testpass-line" size={12} color={colors.muted} numberOfLines={1}>{line}</T>
      </View>
      <Glyph name="chevron-right" size={18} color={colors.muted} stroke={2} />
    </Press>
  );
}

const styles = StyleSheet.create({
  strip: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 56, paddingVertical: 10, paddingLeft: 12, paddingRight: 12, borderRadius: 16,
    backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine },
  chip: { paddingHorizontal: 8, height: 24, borderRadius: 999, justifyContent: "center", backgroundColor: colors.custom_warningSoft, borderWidth: 1, borderColor: colors.warning },
  caps: { letterSpacing: 1.5 },
  words: { flex: 1, minWidth: 0, gap: 1 },
});
