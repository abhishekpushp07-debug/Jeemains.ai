import React, { useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import { storage } from "@/src/utils/storage";
import { Icon, IconName, Press, T } from "@/src/components/ui";
import { colors, radius, space } from "@/src/theme";
import { ButtonLook } from "./state";
import { SolutionSpinner } from "./SolutionSheet";

// The website's sentence on a question whose solution was seen (pack v7 §2.7, answer_locked).
export const LOCKED = "Is sawaal ka solution dekh liya hai, isliye jawab pakka ho gaya. Sirf “Mark for review” badal sakte hain.";
const ICON: Record<ButtonLook["kind"], IconName> = { on: "lightbulb-on-outline", dim: "lightbulb-on-outline", offline: "wifi-off", later: "clock-check-outline", none: "lightbulb-off-outline" };

/** Its own thin row just above the question card: the Solution button, the website's line after a refusal, and the
 *  pink band of a question whose answer is final. Nothing when the website offers no Solution. */
export function SolutionRow({ look, busy, note, locked, onPress }: { look: ButtonLook | null; busy: boolean; note: string; locked: boolean; onPress: () => void }) {
  if (!look && !locked) return null;
  const on = look?.kind === "on";
  return <View testID="player-solution-row" style={{ gap: space.sm }}>
    {look ? <View style={styles.row}>
      <Press testID="player-solution-button" onPress={onPress} disabled={!on || busy} accessibilityLabel={on ? "Is sawaal ka solution kholo" : look.label}
        accessibilityState={{ disabled: !on || busy, busy }} style={[styles.button, on ? styles.on : styles.off, look.kind === "dim" && styles.dim]}>
        {busy ? <SolutionSpinner /> : <Icon name={ICON[look.kind]} size={16} color={on || look.kind === "dim" ? colors.custom_hcBlood : colors.muted} />}
        <T testID="player-solution-label" w="heavy" size={12.5} numberOfLines={1} color={on || look.kind === "dim" ? colors.custom_hcBlood : colors.muted}>{look.label}</T>
      </Press>
    </View> : null}
    {note ? <T testID="player-solution-note" size={12.5} w="semibold" color={colors.error} accessibilityLiveRegion="polite">{note}</T> : null}
    {locked ? <View testID="player-solution-locked" style={styles.band}>
      <Icon name="lock-outline" size={15} color={colors.custom_hcSoft} />
      <T size={12.5} w="semibold" color={colors.custom_hcSoft} style={styles.grow}>{LOCKED}</T>
    </View> : null}
  </View>;
}

/** The website's rule lines, in their own small card (Get Ready, or once above the first question). */
export function SolutionRules({ lines, onClose, testID }: { lines: string[]; onClose?: () => void; testID: string }) {
  return <View testID={testID} style={styles.card}>
    <View style={styles.cardHead}>
      <Icon name="lightbulb-on-outline" size={17} color={colors.custom_hcBlood} />
      <T w="heavy" size={11} color={colors.custom_hcBlood} style={styles.kicker}>IS PAPER MEIN SOLUTION BUTTON</T>
      {onClose ? <Press testID={`${testID}-close`} onPress={onClose} accessibilityLabel="Niyam band karo" style={styles.close}>
        <Icon name="close" size={18} color={colors.custom_hcSoft} />
      </Press> : null}
    </View>
    {lines.map((line, i) => <View key={i} style={styles.line}>
      <T w="heavy" size={12} color={colors.custom_hcBlood}>{i + 1}.</T>
      <T testID={`${testID}-line-${i}`} size={13} color={colors.custom_hcSoft} style={styles.grow}>{line}</T>
    </View>)}
  </View>;
}

/** The rule card above the first question, once in an attempt, for a paper that opened without Get Ready (where the
 *  card is shown instead). Returns [shown, close]. */
export function useRulesOnce(attemptId: string, offered: boolean, getReady: boolean) {
  const [show, setShow] = useState(false);
  const asked = useRef(false);
  useEffect(() => {
    if (!offered || asked.current) return;
    asked.current = true;
    const key = `jl_solution_rules_${attemptId}`;
    void storage.getItem<boolean>(key, false).then(seen => {
      if (seen) return;
      if (!getReady) setShow(true);
      void storage.setItem(key, true);
    });
  }, [attemptId, offered, getReady]);
  return [show, () => setShow(false)] as const;
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", justifyContent: "flex-end" },
  button: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 44, maxWidth: "100%", paddingHorizontal: 14, borderRadius: radius.pill, borderWidth: 1 },
  on: { backgroundColor: colors.custom_hcPink, borderColor: colors.custom_hcRose },
  off: { backgroundColor: colors.custom_cardRaised, borderColor: colors.custom_cardLine },
  dim: { opacity: 0.45 },
  band: { flexDirection: "row", alignItems: "flex-start", gap: 8, padding: space.sm, paddingHorizontal: space.md, borderRadius: 12, backgroundColor: colors.custom_hcPink },
  grow: { flex: 1, minWidth: 0 },
  card: { gap: space.sm, padding: space.md, borderRadius: 16, backgroundColor: colors.custom_hcPink, borderWidth: 1, borderColor: colors.custom_hcRose },
  cardHead: { flexDirection: "row", alignItems: "center", gap: 8, minHeight: 28 },
  kicker: { flex: 1, letterSpacing: 1.4 },
  close: { width: 44, height: 44, marginVertical: -8, marginRight: -8, alignItems: "center", justifyContent: "center" },
  line: { flexDirection: "row", gap: 6 },
});
