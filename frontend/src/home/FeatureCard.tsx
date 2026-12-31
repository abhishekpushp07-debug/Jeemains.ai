// Feature cards on Home (pockets r + s): a glass card with words on the left and its art on the right.
// Phase 141 (REQ-14102/14106): one clean glass card in both themes - the Rank cards' coloured glass skins (teal, blood red,
// tangerine) are gone; subject / tool colours never fill a surface. `skin` is accepted and ignored.
import { StyleSheet, View } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Props = { eyebrow: string; title: string; subtitle: string; art: React.ReactNode; onPress: () => void; testID: string; compact: boolean; skin?: string };

export function FeatureCard({ eyebrow, title, subtitle, art, onPress, testID, compact }: Props) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={`${title}. ${subtitle}`} onPress={onPress}>
      <GlassCard style={[styles.card, compact && styles.cardCompact]}>
        <View style={styles.words}>
          <T variant="eyebrow" tone="tertiary" style={styles.eyebrow}>{eyebrow.toUpperCase()}</T>
          <T testID={`${testID}-title`} variant="title" style={compact ? styles.titleCompact : undefined}>{title}</T>
          <T testID={`${testID}-subtitle`} variant="callout" tone="secondary" numberOfLines={2}>{subtitle}</T>
          <View style={[styles.go, compact && styles.goCompact, { borderColor: colors.hairline }]}>
            <Icon name="arrowUpRight" size={16} color={colors.onSurface} />
          </View>
        </View>
        <View style={styles.art}>{art}</View>
      </GlassCard>
    </PressScale>
  );
}

/** Phase 141: a feature card's art - a soft circle with a monochrome line icon (was a glossy 3D glass object). */
export function IconCircle({ icon, size }: { icon: React.ComponentProps<typeof Icon>["name"]; size: number }) {
  const { colors } = useTheme();
  return (
    <View style={[styles.circle, { width: size, height: size, borderRadius: size / 2, borderColor: colors.hairline, backgroundColor: colors.track }]}>
      <Icon name={icon} size={Math.round(size * 0.36)} strokeWidth={1.5} color={colors.onSurface} />
    </View>
  );
}

const styles = StyleSheet.create({
  card: { flexDirection: "row", alignItems: "center", paddingVertical: 22, paddingLeft: 22, paddingRight: 18, minHeight: 156, gap: 12 },
  cardCompact: { paddingVertical: 16, paddingLeft: 18, paddingRight: 14, minHeight: 132 },
  words: { flex: 1, gap: 6 },
  eyebrow: { letterSpacing: 1.6 },
  titleCompact: { fontSize: 22, lineHeight: 28, fontFamily: "Geist-700" },
  go: { marginTop: 8, width: 36, height: 36, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  goCompact: { marginTop: 4, width: 34, height: 34, borderRadius: 17 },
  art: { alignItems: "center", justifyContent: "center" },
  circle: { borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
