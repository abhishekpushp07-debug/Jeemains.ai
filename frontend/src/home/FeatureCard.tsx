// Feature cards on Home (pockets r + s): a glass card with words on the left and a glass object on the right.
import { Platform, StyleSheet, View, type ViewStyle } from "react-native";

import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { orangeInk, radius, rankSkin, ThemeContext, useTheme, whiteInk } from "@/src/theme";
import { T } from "@/src/type/Text";

type Skin = keyof typeof rankSkin;
const WHITE = { scheme: "dark" as const, colors: whiteInk };
const ORANGE = { scheme: "light" as const, colors: orangeInk };

/** `skin` (Phase 36a, the Rank cards): coloured glass under the same layout and words; blood-red draws them in white,
 *  the tangerine card (36a2, the same glossy orange in light and navy) in its deep ink. */
export function FeatureCard({ skin, ...rest }: Props & { skin?: Skin }) {
  const ink = skin === "blood" ? WHITE : skin === "orange" ? ORANGE : null; // both keep their own colour in navy too
  return ink ? <ThemeContext.Provider value={ink}><Card {...rest} skin={skin} /></ThemeContext.Provider> : <Card {...rest} skin={skin} />;
}

type Props = { eyebrow: string; title: string; subtitle: string; art: React.ReactNode; onPress: () => void; testID: string; compact: boolean };
const css = (layers: string) => (Platform.OS === "web" ? { backgroundImage: layers } : { experimental_backgroundImage: layers }) as ViewStyle;

function SkinLayer({ skin }: { skin: Skin }) {
  const { scheme } = useTheme();
  const k = rankSkin[skin][skin === "blood" || skin === "orange" || scheme === "light" ? "light" : "dark"];
  const gloss = skin === "orange" ? "radial-gradient(60% 46% at 18% 0%, rgba(255,255,255,0.45) 0%, rgba(255,255,255,0) 100%), " : ""; // its glossy top-left light
  return (
    <View testID={`rank-skin-${skin}`} pointerEvents="none" style={[StyleSheet.absoluteFill, styles.skin, { borderColor: k.rim, boxShadow: `inset 0 0 26px -8px ${k.glow}, inset 0 1px 0 rgba(255,255,255,0.55)` },
      css(`${gloss}linear-gradient(125deg, rgba(255,255,255,0) 30%, rgba(255,255,255,0.18) 40%, rgba(255,255,255,0) 50%), linear-gradient(160deg, ${k.from} 0%, ${k.to} 100%)`)]} />
  );
}

function Card({ eyebrow, title, subtitle, art, onPress, testID, compact, skin }: Props & { skin?: Skin }) {
  const { colors } = useTheme();
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={`${title}. ${subtitle}`} onPress={onPress}>
      <GlassCard style={[styles.card, compact && styles.cardCompact]}>
        {skin ? <SkinLayer skin={skin} /> : null}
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
  skin: { borderRadius: radius.xl, borderWidth: 1, overflow: "hidden" },
});
