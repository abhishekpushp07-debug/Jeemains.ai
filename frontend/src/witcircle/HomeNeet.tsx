// Witcircle part 6: NEET's Home (app/(tabs)/index.tsx shows it when the app is painted NEET). The Quiz, All India
// Rapid and Rank, with Friends in the Stories row; NEET's tests, PYQs and mocks are honestly "jald aa raha hai" until
// neetlive.ai exists (plan/plan.md v4, phase 3). The class decides the line under the greeting.
import React from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { nameOf, useAuth } from "@/src/auth";
import { Press, T } from "@/src/components/ui";
import { DCard, SectionLabel } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { BrandMark } from "@/src/components/BrandMark";
import { StoriesRail } from "@/src/stories/StoriesRail";
import { colors, radius, space } from "@/src/theme";
import { usesNativeTabs } from "@/src/navigation";
import { HomeHeaderEnd } from "./ExamChip";
import { ConfirmType } from "./ConfirmType";
import { useStudentType } from "./type";
import { MAKERS } from "./shown";
import { CLASS_WORDS, targetYear } from "./words";

type Tile = { id: string; icon: React.ComponentProps<typeof Glyph>["name"]; title: string; line: string; to: string };
const TILES: Tile[] = [
  { id: "quiz", icon: "lightning-bolt-outline", title: "NEET Quiz", line: "Physics · Chemistry · Botany · Zoology, 20 s a card", to: "/(tabs)/rapid" },
  { id: "rapid", icon: "trophy-outline", title: "All India Rapid", line: "Roz 45 cards, poore India ke saath", to: "/(tabs)/rapid" },
  { id: "rank", icon: "chart-line", title: "NEET Rank", line: "NTA aur MCC ke official numbers", to: "/(tabs)/rank" },
];

export function HomeNeet() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const t = useStudentType();
  const first = user ? nameOf(user).split(/\s+/)[0] : "";
  const goal = t?.exam === "NEET" ? `${CLASS_WORDS[t.cls]} · NEET ${targetYear(t.cls)} ki taiyari.` : "NEET ki taiyari, ek focused step roz.";
  return (
    <ScrollView testID="home-screen" style={st.root}
      contentContainerStyle={{ paddingTop: insets.top + space.sm, paddingBottom: (usesNativeTabs ? insets.bottom : 0) + space.xxl, paddingHorizontal: space.lg, gap: space.xxl }}>
      <View style={{ gap: space.lg }}>
        <View testID="home-header" style={st.header}>
          <BrandMark testID="home-brand" height={44} />
          <HomeHeaderEnd>
            <Press testID="home-account-button" onPress={() => router.push("/account")} accessibilityLabel="Account" style={st.account}>
              <Glyph name="account-outline" size={22} color={colors.onSurface} stroke={1.5} />
            </Press>
          </HomeHeaderEnd>
        </View>
        <View style={{ gap: 2 }}>
          <T testID="home-greeting" w="heavy" size={26}>{first ? `hello, ${first.toLowerCase()}.` : "hello."}</T>
          <T testID="home-neet-goal" size={14} color={colors.muted}>{goal}</T>
        </View>
        <StoriesRail />
        <ConfirmType />
      </View>
      <View style={{ gap: space.md }}>
        <SectionLabel title="Aaj ka kaam" />
        {TILES.map(tile => (
          <Press key={tile.id} testID={`home-neet-${tile.id}`} onPress={() => router.push(tile.to as any)} accessibilityLabel={tile.title} scaleTo={0.98}>
            <DCard style={st.tile}>
              <View style={st.icon}><Glyph name={tile.icon} size={24} color={colors.onBrandPrimary} stroke={1.7} /></View>
              <View style={{ flex: 1, gap: 2 }}>
                <T w="heavy" size={17}>{tile.title}</T>
                <T size={13} color={colors.muted}>{tile.line}</T>
              </View>
              <Glyph name="chevron-right" size={20} color={colors.muted} />
            </DCard>
          </Press>
        ))}
      </View>
      <DCard testID="home-neet-tests-soon" style={st.soon}>
        <T w="bold" size={12} color={colors.brandText} style={st.eyebrow}>JALD AA RAHA HAI</T>
        <T w="heavy" size={17}>NEET tests, PYQs aur mocks</T>
        <T size={13} color={colors.muted}>{`${MAKERS} inhe bana rahe hain, jaldi aa rahe hain. Tab tak Quiz aur All India Rapid se roz practice karo.`}</T>
      </DCard>
    </ScrollView>
  );
}

const st = StyleSheet.create({
  root: { flex: 1, backgroundColor: colors.surface },
  header: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  account: { width: 44, height: 44, borderRadius: radius.pill, alignItems: "center", justifyContent: "center", backgroundColor: colors.surfaceSecondary },
  tile: { flexDirection: "row", alignItems: "center", gap: space.md, padding: space.lg },
  icon: { width: 48, height: 48, borderRadius: 16, alignItems: "center", justifyContent: "center", backgroundColor: colors.brandPrimary },
  soon: { gap: space.xs, padding: space.lg, borderStyle: "dashed" },
  eyebrow: { letterSpacing: 1.2 },
});
