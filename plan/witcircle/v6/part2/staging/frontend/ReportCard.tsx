// Witcircle v6 Part 2: "Report this card" (NEET and JEE), under a card's explanation once it is answered and in the
// end-of-round review. One report per student per card (backend wc_cards.py); a NEET card that enough students
// report is held until it is checked. A guest without a Quiz pass is not asked (nothing to report as).
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { rf } from "@/src/api/client";
import { Icon, Press, Sheet, T } from "@/src/rapid/ui";
import { rapidColors as colors, radius, space } from "@/src/theme";

const REASONS: [string, string][] = [
  ["wrong_answer", "Answer galat lag raha hai"],
  ["wrong_explanation", "Explanation galat lag raha hai"],
  ["unclear", "Sawaal samajh nahi aaya"],
  ["typo", "Typing ya formula ki galti"],
];

export function ReportCard({ cardId, uid, testID = "rf-report" }: { cardId: string; uid: string; testID?: string }) {
  const [open, setOpen] = useState(false);
  const [state, setState] = useState<"idle" | "busy" | "sent" | "error">("idle");
  if (!uid) return null;
  const send = async (reason: string) => {
    setState("busy");
    try {
      await rf("/cards/report", uid, { method: "POST", body: { card_id: cardId, reason } });
      setState("sent");
      setOpen(false);
    } catch {
      setState("error");
    }
  };
  if (state === "sent") return <T testID={`${testID}-sent`} size={12} color={colors.muted} style={styles.line}>Shukriya! Hum yeh card check karenge.</T>;
  return (
    <View>
      <Press testID={testID} onPress={() => { setState("idle"); setOpen(true); }} accessibilityLabel="Is card mein galti batao" style={styles.link}>
        <Icon name="flag-outline" size={16} color={colors.muted} />
        <T size={12} w="bold" color={colors.muted}>Galti batao</T>
      </Press>
      <Sheet visible={open} onClose={() => setOpen(false)} testID={`${testID}-sheet`}>
        <View style={{ gap: space.sm }}>
          <T w="heavy" size={18}>Is card mein kya galat hai?</T>
          <T size={13} color={colors.muted}>Hum har report padhte hain. Kai students ek hi card batayein to woh card check hone tak band ho jata hai.</T>
          {REASONS.map(([key, words]) => (
            <Press key={key} testID={`${testID}-${key}`} disabled={state === "busy"} onPress={() => void send(key)} accessibilityLabel={words} style={styles.reason}>
              <T w="bold" size={15} style={{ flex: 1 }}>{words}</T>
              <Icon name="chevron-right" size={20} color={colors.muted} />
            </Press>
          ))}
          {state === "error" ? <T testID={`${testID}-error`} size={13} color={colors.error}>Report nahi gaya. Internet check karke dobara try karo.</T> : null}
        </View>
      </Sheet>
    </View>
  );
}

const styles = StyleSheet.create({
  link: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 44, alignSelf: "flex-start", paddingRight: space.md },
  line: { minHeight: 44, textAlignVertical: "center", paddingTop: space.sm },
  reason: { flexDirection: "row", alignItems: "center", minHeight: 52, paddingHorizontal: space.md, borderRadius: radius.md, borderWidth: 1, borderColor: colors.border, backgroundColor: colors.surfaceSecondary },
});
