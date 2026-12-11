// Feature cards on Home (pockets r + s): a glass card with words on the left and a glass object on the right.
import { StyleSheet, View } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function FeatureCard({ eyebrow, title, subtitle, art, onPress, testID, compact }: {
  eyebrow: string; title: string; subtitle: string; art: React.ReactNode; onPress: () => void; testID: string; compact: boolean;
}) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={`${title}. ${subtitle}`} onPress={onPress}>
      <GlassCard style={[styles.card, compact && styles.cardCompact]}>
        <View style={styles.words}>
          <T variant="eyebrow" tone="tertiary">{eyebrow.toUpperCase()}</T>
          <T testID={`${testID}-title`} variant="title" style={compact ? styles.titleCompact : undefined}>{title}</T>
          <T testID={`${testID}-subtitle`} variant="callout" tone="secondary" numberOfLines={2}>{subtitle}</T>
          <View style={[styles.go, compact && styles.goCompact, { borderColor: colors.hairline, backgroundColor: colors.surfaceSecondary }]}>
            <Icon name="arrowUpRight" size={16} color={colors.onSurface} />
          </View>
        </View>
        <View style={styles.art}>{art}</View>
      </GlassCard>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", paddingVertical: 20, paddingLeft: 20, paddingRight: 14, minHeight: 156, gap: 8 },
  cardCompact: { paddingVertical: 15, paddingLeft: 18, paddingRight: 10, minHeight: 132 },
  words: { flex: 1, gap: 6 },
  titleCompact: { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" },
  go: { marginTop: 8, width: 34, height: 34, borderRadius: 17, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  goCompact: { marginTop: 4, width: 32, height: 32, borderRadius: 16 },
  art: { alignItems: "center", justifyContent: "center" },
});
