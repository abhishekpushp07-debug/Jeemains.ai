// Phase 34d: the Design Lab, a hidden page (no link anywhere) where the owner compares four looks for the subject /
// chapter selection screen and its Wit Card, on real chapters: A Deep Jewel Header, B Ink & Pearl, C Gem Grid,
// D Water Glass; JEE Physics or NEET Biology; light or Royal Navy (a preview only: the app's own Look is untouched).
// Open /design-lab, or /design-lab?v=B&exam=NEET&look=navy&cls=12.
import { LinearGradient } from "expo-linear-gradient";
import { useLocalSearchParams } from "expo-router";
import React, { useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { lab, navy, palettes, ThemeContext, useTheme, water } from "@/src/theme";
import { T } from "@/src/type/Text";
import { type Cls, type LabExam, useLabData } from "./data";
import { VariantA } from "./VariantA";
import { VariantB } from "./VariantB";
import { VariantC } from "./VariantC";
import { VariantD } from "./VariantD";

type V = "A" | "B" | "C" | "D";
const NAMES: Record<V, string> = { A: "Jewel", B: "Ink & Pearl", C: "Gem Grid", D: "Water" };
const BAR_H = 112;

export function DesignLab() {
  const q = useLocalSearchParams<{ v?: string; exam?: string; look?: string; cls?: string }>();
  const [v, setV] = useState<V>((["A", "B", "C", "D"].includes(String(q.v)) ? q.v : "A") as V);
  const [exam, setExam] = useState<LabExam>(q.exam === "NEET" ? "NEET" : "JEE");
  const [look, setLook] = useState<"light" | "navy">(q.look === "navy" ? "navy" : "light");
  const [cls, setCls] = useState<Cls>(q.cls === "12" ? "Class 12" : "Class 11");
  const theme = look === "light" ? { scheme: "light" as const, colors: palettes.light } : { scheme: "dark" as const, colors: navy };
  return (
    <ThemeContext.Provider value={theme}>
      <Lab v={v} exam={exam} cls={cls} setCls={setCls} />
      <Bar v={v} setV={setV} exam={exam} setExam={setExam} look={look} setLook={setLook} />
    </ThemeContext.Provider>
  );
}

function Lab({ v, exam, cls, setCls }: { v: V; exam: LabExam; cls: Cls; setCls: (c: Cls) => void }) {
  const { colors, scheme } = useTheme();
  const insets = useSafeAreaInsets();
  const data = useLabData(exam, cls);
  const look = scheme === "light" ? "light" : "dark";
  const bg = v === "B" ? lab.field[look][data.subject] : v === "D" ? water.page[look] : ([colors.bgTop, colors.bgMid, colors.bgBottom] as const);
  const Variant = { A: VariantA, B: VariantB, C: VariantC, D: VariantD }[v];
  return (
    <View testID="design-lab" style={[styles.root, { backgroundColor: colors.surface }]}>
      <LinearGradient colors={bg} start={{ x: 0.1, y: 0 }} end={{ x: 0.9, y: 1 }} style={StyleSheet.absoluteFill} />
      <ScrollView contentContainerStyle={{ paddingBottom: BAR_H + insets.bottom + 24 }}>
        {data.ready ? <Variant data={data} cls={cls} setCls={setCls} /> : <T testID="lab-loading" variant="callout" tone="secondary" style={{ padding: 24, paddingTop: insets.top + 24 }}>Loading…</T>}
      </ScrollView>
    </View>
  );
}

function Bar({ v, setV, exam, setExam, look, setLook }: { v: V; setV: (v: V) => void; exam: LabExam; setExam: (e: LabExam) => void; look: "light" | "navy"; setLook: (l: "light" | "navy") => void }) {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const pill = (on: boolean) => [styles.pill, { borderColor: on ? colors.text : colors.rim, backgroundColor: on ? colors.glassTop : "transparent" }];
  return (
    <View testID="lab-bar" style={[styles.bar, { paddingBottom: insets.bottom + 10, backgroundColor: colors.lensTop, borderColor: colors.rim }]}>
      <View style={styles.row}>
        {(["A", "B", "C", "D"] as const).map((k) => (
          <View key={k} style={styles.grow}><PressScale testID={`lab-variant-${k}`} onPress={() => setV(k)} accessibilityRole="button" accessibilityState={{ selected: v === k }} style={pill(v === k)}>
            <T variant="label" style={{ color: v === k ? colors.text : colors.textSecondary }}>{k}</T>
            <T variant="caption" style={{ color: colors.textTertiary, fontSize: 11 }}>{NAMES[k]}</T>
          </PressScale></View>
        ))}
      </View>
      <View style={styles.row}>
        {(["JEE", "NEET"] as const).map((e) => (
          <View key={e} style={styles.grow}><PressScale testID={`lab-exam-${e}`} onPress={() => setExam(e)} accessibilityRole="button" accessibilityState={{ selected: exam === e }} style={pill(exam === e)}>
            <T variant="label" style={{ color: exam === e ? colors.text : colors.textSecondary }}>{e === "JEE" ? "JEE Physics" : "NEET Biology"}</T>
          </PressScale></View>
        ))}
        <PressScale testID="lab-look" onPress={() => setLook(look === "light" ? "navy" : "light")} accessibilityRole="button" accessibilityLabel={look === "light" ? "Navy dekho" : "Light dekho"} style={[pill(true), styles.look]}>
          <Icon name={look === "light" ? "moon" : "sun"} size={18} color={colors.text} />
        </PressScale>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1, overflow: "hidden" },
  bar: { position: "absolute", left: 0, right: 0, bottom: 0, paddingTop: 10, paddingHorizontal: 12, gap: 8, borderTopWidth: StyleSheet.hairlineWidth, borderTopLeftRadius: 22, borderTopRightRadius: 22 },
  row: { flexDirection: "row", gap: 6 },
  grow: { flex: 1 },
  pill: { minHeight: 44, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 6 },
  look: { width: 48 },
});
