// Witcircle v6 Part 2: "Report this card" (NEET and JEE), under a card's explanation once it is answered and in the
// review lists after a round (sprint review, the daily's Misfires, a match's missed cards; never mid-clock). One report
// per student per card (backend wc_cards.py); a NEET card that enough signed-in students report is held until it is
// checked (a guest's report is kept for review only). Without a Quiz pass nothing is shown.
import React, { useState } from "react";
import { StyleSheet, View } from "react-native";
import { rf } from "@/src/api/client";
import { Icon, Press, Sheet, T } from "@/src/rapid/ui";
import { rapidColors as colors, radius, space } from "@/src/theme";
import { WC_EXAM } from "@/src/witcircle/shown";

const REASONS: [string, string][] = [
  ["wrong_answer", "Answer galat lag raha hai"],
  ["wrong_explanation", "Explanation galat lag raha hai"],
  ["unclear", "Sawaal samajh nahi aaya"],
  ["typo", "Typing ya formula ki galti"],
];

export function ReportCard({ cardId, uid, testID = "rf-report", onOpen }: { cardId: string; uid: string; testID?: string; onOpen?: (open: boolean) => void }) {
  const [open, setOpen] = useState(false);
  const [state, setState] = useState<"idle" | "busy" | "sent" | "error">("idle");
  if (!uid) return null;
  const show = (v: boolean) => { setOpen(v); onOpen?.(v); }; // a live round waits while the sheet is open
  const send = async (reason: string) => {
    setState("busy");
    try {
      await rf("/cards/report", uid, { method: "POST", body: { card_id: cardId, reason } });
      setState("sent");
      show(false);
    } catch {
      setState("error");
    }
  };
  if (state === "sent") return <T testID={`${testID}-sent`} size={12} color={colors.muted} style={styles.line}>Shukriya! Hum yeh card check karenge.</T>;
  return (
    <View>
      <Press testID={testID} onPress={() => { setState("idle"); show(true); }} accessibilityLabel="Is card mein galti batao" style={styles.link}>
        <Icon name="flag-outline" size={16} color={colors.muted} />
        <T size={12} w="bold" color={colors.muted}>Galti batao</T>
      </Press>
      <Sheet visible={open} onClose={() => show(false)} testID={`${testID}-sheet`}>
        <View style={{ gap: space.sm }}>
          <T w="heavy" size={18}>Is card mein kya galat hai?</T>
          <T size={13} color={colors.muted}>{WC_EXAM === "NEET" ? "Hum har report padhte hain. Kai students ek hi card batayein to woh card check hone tak band ho jata hai." : "Hum har report padhte hain aur galti mile to card theek karte hain."}</T>
          {REASONS.map(([key, words]) => (
            <Press key={key} testID={`${testID}-${key}`} disabled={state === "busy"} onPress={() => void send(key)} accessibilityLabel={words} style={styles.reason}>
              <T w="bold" size={15} style={{ flex: 1 }}>{words}</T>
              <Icon name="chevron-right" size={20} color={colors.muted} />
            </Press>
          ))}
          {state === "error" ? <T testID={`${testID}-error`} size={13} color={colors.error}>Report nahi gaya. Thodi der baad dobara try karo.</T> : null}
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
