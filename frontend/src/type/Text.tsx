// Typography (pocket h): one face (Geist), three weights, tabular numbers on every text.
// Light theme: crisp solid text, never a shadow or halo (REQ-650). Dark keeps a faint halo under large red titles.
import { StyleSheet, Text as RNText, TextProps } from "react-native";

import { type, TypeVariant, useTheme } from "@/src/theme";

type Tone = "primary" | "secondary" | "tertiary" | "accent";

export function T({ variant = "body", tone = "primary", style, ...rest }: TextProps & { variant?: TypeVariant; tone?: Tone }) {
  const { colors, scheme } = useTheme();
  const large = tone === "primary" && LARGE.has(variant);
  const color = large ? colors.textLarge : tone === "primary" ? colors.text : tone === "secondary" ? colors.textSecondary : tone === "tertiary" ? colors.textTertiary : colors.onBrandTertiary;
  return <RNText allowFontScaling={false} {...rest} style={[styles.base, type[variant], { color }, large && scheme === "dark" && { textShadowColor: colors.textHalo, textShadowRadius: 12, textShadowOffset: { width: 0, height: 0 } }, style]} />;
}

// WCAG large text: display 30 / title 24 (semibold) and section 19 (bold). Compact overrides keep them large.
const LARGE = new Set<TypeVariant>(["display", "title", "section"]);

const styles = StyleSheet.create({ base: { fontVariant: ["tabular-nums"], includeFontPadding: false } });
