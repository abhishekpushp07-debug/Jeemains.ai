// Phase 34d Design Lab: one real Wit Card in a variant's own look, and one chapter row/tile body shared by the list
// variants (A, B, D). Names and lines wrap, never cut.
import { useRouter } from "expo-router";
import React from "react";
import { StyleSheet, useWindowDimensions, View } from "react-native";

import { PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ProgressRing } from "@/src/kit/motion2";
import { type Hue, palettes, ThemeContext, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import type { Chapter } from "@/src/witcards/data";
import { WitCardView } from "@/src/witcards/WitCardView";
import { type LabData, metaLine, subtopicLine } from "./data";

/** The variant's Wit Card: the deck's first real card. `pearl`: drawn in the light pearl theme (a light card on a deep field). */
export function LabCard({ data, hue, pearl, frame }: { data: LabData; hue: Hue; pearl?: boolean; frame?: (card: React.ReactNode) => React.ReactNode }) {
  const { width } = useWindowDimensions();
  const c = data.card?.cards[0];
  if (!c) return null;
  const w = Math.min(width - 32, 560);
  const card = <WitCardView card={c} glyphs={data.card?.glyphs ?? {}} width={w} starred={false} onStar={() => {}} index={1} total={data.card?.cards.length ?? 1} hue={hue} subtopic={undefined} />;
  const inner = pearl ? <ThemeContext.Provider value={{ scheme: "light", colors: palettes.light }}>{card}</ThemeContext.Provider> : card;
  return <View testID="lab-card" style={styles.cardWrap}>{frame ? frame(inner) : inner}</View>;
}

/** The body of a chapter row: name, its first subtopics, the counts; progress ring, favourite star and chevron. */
export function RowBody({ c, data, hue, ink, soft, faint }: { c: Chapter; data: LabData; hue: Hue; ink?: string; soft?: string; faint?: string }) {
  const { colors } = useTheme();
  const cards = data.counts[c.id] ?? 0;
  return (
    <>
      <View style={styles.text}>
        <T variant="headline" style={ink ? { color: ink } : undefined}>{c.name}</T>
        {c.subtopics.length ? <T variant="caption" style={{ color: soft ?? colors.textSecondary }}>{subtopicLine(c)}</T> : null}
        <T variant="caption" style={{ color: faint ?? colors.textTertiary }}>{metaLine(c, cards)}</T>
      </View>
      <View style={styles.icons}>
        {cards ? <ProgressRing value={(data.done[c.id] ?? 0) / cards} size={26} color={hue.stroke} /> : null}
        {data.favs.includes(c.id) ? <Icon name="star" size={16} color={ink ?? colors.textLarge} strokeWidth={2} filled /> : null}
        <Icon name="chevronRight" size={16} color={soft ?? colors.textSecondary} />
      </View>
    </>
  );
}

/** Rows open the real chapter page. */
export function useOpen() {
  const router = useRouter();
  return (c: Chapter) => router.push(`/chapter/${c.id}`);
}

export function Tap({ c, style, children, testID }: { c: Chapter; style: object | object[]; children: React.ReactNode; testID: string }) {
  const open = useOpen();
  return <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={c.name} onPress={() => open(c)} style={style}>{children}</PressScale>;
}

const styles = StyleSheet.create({
  cardWrap: { alignItems: "center" },
  text: { flex: 1, minWidth: 0, gap: 3 },
  icons: { flexDirection: "row", alignItems: "center", gap: 10 },
});
