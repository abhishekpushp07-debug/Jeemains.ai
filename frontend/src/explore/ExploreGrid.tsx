// The 2×2 glass grid on Home (Revision 2, pocket r2-d): one glass medallion per tile, the name and one quiet line.
import { useRouter } from "expo-router";
import { StyleSheet, View } from "react-native";

import { gridFor } from "@/src/explore/explore";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlassMedallion } from "@/src/objects/GlassObjects";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function ExploreGrid({ exam, compact }: { exam: Exam; compact: boolean }) {
  const router = useRouter();
  const { colors } = useTheme();
  const tiles = gridFor(exam);
  const rows = [tiles.slice(0, 2), tiles.slice(2, 4)];
  return (
    <View testID="home-explore-grid" style={[styles.grid, { gap: compact ? 10 : 12 }]}>
      {rows.map((row, r) => (
        <View key={r} style={[styles.row, { gap: compact ? 10 : 12 }]}>
          {row.map((t) => (
            <View key={t.id} style={styles.cell}>
            <PressScale testID={`home-tile-${t.id}`} accessibilityRole="button" accessibilityLabel={`${t.title}. ${t.line}`} onPress={() => router.push(t.href)}>
              <GlassCard blush radius={22} style={[styles.tile, compact && styles.tileCompact]}>
                <View style={styles.top}>
                  <GlassMedallion blush size={compact ? 42 : 48} icon={t.icon} />
                  <Icon name="chevronRight" size={16} color={colors.iconMuted} />
                </View>
                <View style={styles.words}>
                  <T testID={`home-tile-${t.id}-title`} variant="section" numberOfLines={1} style={compact ? styles.titleCompact : undefined}>{t.title}</T>
                  <T testID={`home-tile-${t.id}-line`} variant="caption" tone="secondary" numberOfLines={1} style={compact ? styles.lineCompact : styles.line}>{t.line}</T>
                </View>
              </GlassCard>
            </PressScale>
            </View>
          ))}
        </View>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  grid: {},
  row: { flexDirection: "row" },
  cell: { flex: 1 },
  tile: { height: 136, padding: 16, justifyContent: "space-between" },
  tileCompact: { height: 122, padding: 14 },
  top: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between" },
  words: { gap: 3 },
  titleCompact: { fontSize: 19, lineHeight: 24, letterSpacing: -0.5 },
  line: { fontFamily: "Geist-400", fontSize: 12.5 },
  lineCompact: { fontFamily: "Geist-400", fontSize: 12 },
});
