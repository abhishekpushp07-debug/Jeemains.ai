// The Rank tab (REQ-520–523), inverted against Home: header, Meri details, the 6-tile grid, the open tool in place, notes.
// Only RANK WORLD works now; the other tiles show "Jald aa raha hai". Home's cards open /rank?tool=world|cutoff|target.
import { useLocalSearchParams } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { DetailsBar } from "@/src/rank/DetailsBar";
import { RankWorld } from "@/src/rank/RankWorld";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Tool = "world" | "cutoff" | "target" | "college" | "compare" | "dream";
const TILES: { id: Tool; title: string; sub: string; icon: IconName }[] = [
  { id: "world", title: "RANK WORLD", sub: "marks se rank", icon: "target" },
  { id: "cutoff", title: "CUT OFF", sub: "college / branch", icon: "bolt" },
  { id: "target", title: "TARGET MARKS", sub: "college ke liye", icon: "star" },
  { id: "college", title: "COLLEGE WORLD", sub: "colleges + cutoffs", icon: "home" },
  { id: "compare", title: "COLLEGE COMPARE", sub: "side by side", icon: "repeat" },
  { id: "dream", title: "DREAM COLLEGE", sub: "kitne marks door", icon: "sparkle" },
];
let lastTool: Tool | null = null; // the open tool survives tab switches

export default function Rank() {
  const { colors } = useTheme();
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { exam } = usePrefs();
  const { tool } = useLocalSearchParams<{ tool?: string }>();
  const [open, setOpen] = useState<Tool | null>(lastTool);
  const scroll = useRef<React.ComponentRef<typeof ScrollView>>(null);
  const toolY = useRef(0);
  const pick = (t: Tool) => { lastTool = t; setOpen(t); setTimeout(() => scroll.current?.scrollTo({ y: Math.max(0, toolY.current - 12), animated: true }), 60); };
  useEffect(() => { if (tool === "world" || tool === "cutoff" || tool === "target") pick(tool); }, [tool]);
  const neet = exam === "NEET";
  return (
    <Screen testID="rank-screen" opaque tab>
      <ScrollView ref={scroll} keyboardShouldPersistTaps="handled" contentContainerStyle={[styles.body, { paddingTop: insets.top + 12, paddingBottom: pad }]}>
        <View style={styles.head}>
          <T variant="eyebrow" style={{ color: colors.gold }}>Wit Cards · Rank</T>
          <T testID="rank-title" variant="display">Rank & college world</T>
          {neet ? null : <T variant="caption" tone="secondary">JEE Main 2026 ka data · NTA ke 15,38,468 candidates</T>}
        </View>
        {neet ? (
          <GlassCard testID="rank-neet-soon" style={styles.soon}>
            <Icon name="sparkle" size={28} color={colors.gold} />
            <T variant="headline" style={styles.center}>NEET Rank World jald aa raha hai — MCC aur har state ke saath</T>
          </GlassCard>
        ) : (
          <>
            <DetailsBar />
            <View testID="rank-grid" style={styles.grid}>
              {TILES.map((t) => (
                <View key={t.id} style={styles.cell}>
                  <PressScale testID={`rank-tile-${t.id}`} accessibilityRole="button" accessibilityState={{ selected: open === t.id }} onPress={() => pick(t.id)}>
                    <GlassCard style={[styles.tile, { borderColor: open === t.id ? colors.gold : colors.hairline }]}>
                      <Icon name={t.icon} size={22} color={open === t.id ? colors.gold : colors.textSecondary} />
                      <T variant="label" numberOfLines={2} style={{ color: open === t.id ? colors.gold : colors.text }}>{t.title}</T>
                      <T variant="caption" tone="tertiary" numberOfLines={1}>{t.sub}</T>
                    </GlassCard>
                  </PressScale>
                </View>
              ))}
            </View>
            <View onLayout={(e) => { toolY.current = e.nativeEvent.layout.y; }}>
              {open === "world" ? <RankWorld onColleges={() => pick("college")} /> : open ? (
                <GlassCard testID={`rank-soon-${open}`} style={styles.soon}>
                  <Icon name="sparkle" size={26} color={colors.gold} />
                  <T variant="headline">{TILES.find((t) => t.id === open)?.title}</T>
                  <T variant="callout" tone="secondary">Jald aa raha hai</T>
                </GlassCard>
              ) : null}
            </View>
          </>
        )}
        <View testID="rank-footer" style={styles.footer}>
          <T variant="caption" tone="tertiary">2026 ke data par estimate. Asli cutoff har saal badalta hai.</T>
          {neet ? null : <T variant="caption" tone="tertiary">Data: NTA JEE Main 2026 result (20 Apr 2026).</T>}
        </View>
      </ScrollView>
    </Screen>
  );
}

const styles = StyleSheet.create({
  body: { paddingHorizontal: 16, gap: 12, maxWidth: 640, width: "100%", alignSelf: "center" },
  head: { gap: 4 },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  cell: { width: "48.5%" },
  tile: { padding: 14, gap: 4, borderWidth: 1, minHeight: 96 },
  soon: { padding: 24, gap: 8, alignItems: "center" },
  center: { textAlign: "center" },
  footer: { gap: 4, paddingTop: 8 },
});
