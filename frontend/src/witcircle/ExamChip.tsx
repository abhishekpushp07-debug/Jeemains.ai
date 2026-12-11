// Witcircle part 2: Home's exam chip ("JEE · 12"), beside the Account button. One tap opens "Meri taiyari"
// (app/choose.tsx?edit=1). Shown only while the owner has "choose" on; never in the browser arena.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { Icon, Press, T } from "@/src/components/ui";
import { ARENA } from "@/src/arenaMode";
import { radius, space, wc } from "@/src/theme";
import { useExam, useWcSwitches } from "./exam";
import { useStudentType } from "./type";
import { chipWords } from "./words";

export function HomeHeaderEnd({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const sw = useWcSwitches();
  const exam = useExam();
  const t = useStudentType();
  const label = chipWords(exam, t);
  return (
    <View style={st.row}>
      {sw.choose && !ARENA ? (
        <Press testID="home-exam-chip" onPress={() => router.push({ pathname: "/choose", params: { edit: "1" } })} hitSlop={6}
          accessibilityLabel={`Meri taiyari: ${label}. Badlo`} style={[st.chip, { backgroundColor: exam === "NEET" ? wc.neet : wc.jee, borderColor: exam === "NEET" ? wc.neetGlow : wc.jeeGlow }]}>
          <T testID="home-exam-chip-label" w="heavy" size={13} color={wc.text}>{label}</T>
          <Icon name="chevron-down" size={16} color={wc.text} />
        </Press>
      ) : null}
      {children}
    </View>
  );
}

const st = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: space.sm },
  chip: { height: 36, paddingLeft: space.md, paddingRight: space.sm, borderRadius: radius.pill, borderWidth: 1, flexDirection: "row", alignItems: "center", gap: 2 },
});
