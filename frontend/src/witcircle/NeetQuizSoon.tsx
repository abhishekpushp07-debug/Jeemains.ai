// Witcircle part 4: the Quiz lobby's card while the owner has not opened any NEET chapter yet (each chapter opens only
// once the owner approves it, backend/wc_neet.py). It stands where All India Rapid's card stands, so nothing can be
// started that the server would refuse.
import React from "react";
import { StyleSheet, View } from "react-native";
import { T } from "@/src/components/ui";
import { Glyph } from "@/src/components/Glyph";
import { arena } from "@/src/theme";

export function NeetQuizSoon() {
  return (
    <View testID="rf-neet-soon" style={st.card} accessibilityRole="summary">
      <View style={st.badge}><Glyph name="clock-outline" size={26} color={arena.aqua} stroke={1.6} /></View>
      <T w="heavy" size={11.5} color={arena.aqua} style={st.kicker}>NEET QUIZ · JALD</T>
      <T w="heavy" size={20} color={arena.text} style={st.center}>Chapters khul rahe hain</T>
      <T size={13.5} color={arena.muted} style={st.center}>
        Physics, Chemistry, Botany aur Zoology ke chapters ek-ek karke check ho rahe hain. Jo khulega, yahin khelne ko milega.
      </T>
    </View>
  );
}

const st = StyleSheet.create({
  card: { marginHorizontal: 16, marginTop: 8, padding: 20, borderRadius: 22, backgroundColor: arena.panel, borderWidth: 1, borderColor: arena.rim, alignItems: "center", gap: 8 },
  badge: { width: 52, height: 52, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: arena.panelHi },
  kicker: { letterSpacing: 1.2 },
  center: { textAlign: "center" },
});
