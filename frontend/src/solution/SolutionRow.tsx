import React from "react";
import { StyleSheet, View } from "react-native";
import { Icon, IconName, Press, T } from "@/src/components/ui";
import { colors, radius, space } from "@/src/theme";
import { ButtonLook } from "./state";
import { SolutionSpinner } from "./SolutionSheet";

// The website's sentence on a question whose solution was seen (pack v7 §2.7, answer_locked).
export const LOCKED = "Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya. Sirf “Mark for review” badal sakte hain.";
const ICON: Record<ButtonLook["kind"], IconName> = { on: "lightbulb-on-outline", dim: "lightbulb-on-outline", offline: "wifi-off", later: "clock-check-outline", none: "lightbulb-off-outline", band: "lightbulb-off-outline" };
const BAND = "Solution band. Aapne is paper mein Solution band rakha hai.";

/** Its own thin row just above the question card: the Solution button, the website's line after a refusal, and the
 *  pink band of a question whose answer is final. Nothing when the website offers no Solution. */
export function SolutionRow({ look, busy, note, locked, onPress }: { look: ButtonLook | null; busy: boolean; note: string; locked: boolean; onPress: () => void }) {
  if (!look && !locked) return null;
  const on = look?.kind === "on";
  const ink = on || look?.kind === "dim" ? colors.custom_hcBlood : look?.kind === "band" ? colors.custom_softText : colors.muted; // "Solution band": grey, still easy to read
  return <View testID="player-solution-row" style={{ gap: space.sm }}>
    {look ? <View style={styles.row}>
      <Press testID="player-solution-button" onPress={onPress} disabled={!on || busy} accessibilityLabel={on ? "Is sawaal ka solution kholo" : look.kind === "band" ? BAND : look.label}
        accessibilityState={{ disabled: !on || busy, busy }} style={[styles.button, on ? styles.on : styles.off, look.kind === "dim" && styles.dim]}>
        {busy ? <SolutionSpinner /> : <Icon name={ICON[look.kind]} size={16} color={ink} />}
        <T testID="player-solution-label" w="heavy" size={12.5} numberOfLines={1} color={ink}>{look.label}</T>
      </Press>
    </View> : null}
    {note ? <T testID="player-solution-note" size={12.5} w="semibold" color={colors.error} accessibilityLiveRegion="polite">{note}</T> : null}
    {locked ? <View testID="player-solution-locked" style={styles.band}>
      <Icon name="lock-outline" size={15} color={colors.custom_hcSoft} />
      <T size={12.5} w="semibold" color={colors.custom_hcSoft} style={styles.grow}>{LOCKED}</T>
    </View> : null}
  </View>;
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", justifyContent: "flex-end" },
  button: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 44, maxWidth: "100%", paddingHorizontal: 14, borderRadius: radius.pill, borderWidth: 1 },
  on: { backgroundColor: colors.custom_hcPink, borderColor: colors.custom_hcRose },
  off: { backgroundColor: colors.custom_cardRaised, borderColor: colors.custom_cardLine },
  dim: { opacity: 0.45 },
  band: { flexDirection: "row", alignItems: "flex-start", gap: 8, padding: space.sm, paddingHorizontal: space.md, borderRadius: 12, backgroundColor: colors.custom_hcPink },
  grow: { flex: 1, minWidth: 0 },
});
