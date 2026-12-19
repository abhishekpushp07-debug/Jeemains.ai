// Phase 60 (REQ-1259, JRN-718): a chapter's "Figure credits": every free figure with its author, licence and a link to
// the figure's own source page (owned web images too: 'Image: <site>' + link); AI figures are counted (no licence needed, labels drawn by the app).
import { useLocalSearchParams } from "expo-router";
import { useEffect, useMemo, useState } from "react";
import { Linking, Pressable, StyleSheet, View } from "react-native";

import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { type CardFigure, loadChapterCards, type WitCard } from "@/src/witcards/data";
import { Loading, Page } from "@/src/witcards/Page";

type Row = { fig: CardFigure; cards: number };

export default function FigureCredits() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { colors } = useTheme();
  const [cards, setCards] = useState<WitCard[] | null>(null);
  useEffect(() => { void loadChapterCards(id ?? "").then((r) => setCards(r?.cards ?? [])); }, [id]);
  const { free, owned, ai } = useMemo(() => {
    const by = new Map<string, Row>();
    (cards ?? []).forEach((c) => { if (c.figure?.key) { const r = by.get(c.figure.key); if (r) r.cards += 1; else by.set(c.figure.key, { fig: c.figure, cards: 1 }); } });
    const rows = [...by.values()];
    return { free: rows.filter((r) => r.fig.kind === "free"), owned: rows.filter((r) => r.fig.kind === "owned"), ai: rows.filter((r) => r.fig.kind === "ai") };
  }, [cards]);
  return (
    <Page testID="credits-page" title="Figure credits" subtitle={cards ? `${free.length} free · ${owned.length ? `${owned.length} used with credit · ` : ""}${ai.length} AI figures` : undefined}>
      {cards === null ? <Loading testID="credits-loading" /> : null}
      {[...free, ...owned].map(({ fig, cards: n }, i) => (
        <GlassCard key={fig.key} testID={`credit-${i}`} style={styles.row}>
          <T variant="headline" numberOfLines={2} style={{ color: colors.text }}>{fig.kind === "owned" ? `Image: ${fig.source ?? "web"}` : fig.credit || "Unknown author"}</T>
          <T testID={`credit-${i}-licence`} variant="callout" style={{ color: colors.textSecondary }}>{`${fig.kind === "owned" ? "used with credit" : `${fig.source ?? ""} · ${fig.licence ?? ""}`} · ${n} card${n > 1 ? "s" : ""}`}</T>
          {fig.source_url ? <Pressable testID={`credit-${i}-link`} accessibilityRole="link" accessibilityLabel={`Open the source of figure ${i + 1}`}
            onPress={() => void Linking.openURL(fig.source_url!)} style={({ pressed }) => [styles.link, { opacity: pressed ? 0.6 : 1 }]}>
            <Icon name="globe" size={16} color={colors.textSecondary} />
            <T variant="caption" numberOfLines={1} style={[styles.flex, { color: colors.textSecondary }]}>{fig.source_url}</T>
          </Pressable> : null}
        </GlassCard>
      ))}
      {ai.length ? <View testID="credits-ai" style={styles.note}>
        <T variant="callout" style={{ color: colors.textSecondary }}>{`${ai.length} figures are AI-made pictures with no text in them; their labels are drawn by the app.`}</T>
      </View> : null}
    </Page>
  );
}

const styles = StyleSheet.create({
  row: { padding: 16, gap: 6 },
  link: { minHeight: 44, flexDirection: "row", alignItems: "center", gap: 8 },
  flex: { flex: 1 },
  note: { paddingVertical: 8 },
});
