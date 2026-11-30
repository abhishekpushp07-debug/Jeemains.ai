// BITSAT under Score 200: the same practice the BITSAT tile always opened (the website's own sections for BITSAT, in its
// order, or Mock tests and Chapter-wise practice when it sends none) and its Results & history, in the exam page's rows.
// Gone with BITSAT when the owner hides it on the website; its full page stays at /exam/bitsat.
import React from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { IconName, Press, Skeleton, T } from "@/src/components/ui";
import { IconCircle, SectionLabel } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { catalogueKind, sectionParam, useExam } from "@/src/api/examCatalog";

type Row = { id: string; title: string; body: string; icon: IconName; to: string };
const SLUG = "bitsat";

export function BitsatBlock() {
  const router = useRouter();
  const { exam, sections, loading } = useExam(SLUG);
  if (!exam) return loading ? <Skeleton h={170} /> : null;
  if (exam.shown === false) return null;
  const rows: Row[] = exam.sections?.length ? sections.map(s => {
    const section = sectionParam(s);
    return { id: s.slug, title: s.name, icon: s.layout === "chapters" ? "book-open-page-variant-outline" : "file-document-multiple-outline",
      body: s.description?.trim() || (s.layout === "chapters" ? "Choose a subject, pick a chapter and build understanding." : "Papers published in this section on the website."),
      to: `/catalogue?slug=${SLUG}&kind=${catalogueKind(s)}${section ? `&section=${encodeURIComponent(section)}` : ""}` };
  }) : [
    { id: "mocks", title: "Mock tests", body: "Full-length exam practice with each paper’s own rules.", icon: "file-document-multiple-outline", to: `/catalogue?slug=${SLUG}&kind=mocks` },
    { id: "chapters", title: "Chapter-wise practice", body: "One subject. One chapter. A stronger foundation.", icon: "book-open-page-variant-outline", to: `/catalogue?slug=${SLUG}&kind=chapters` },
  ];
  rows.push({ id: "history", title: "Results & history", body: "Every attempt, saved answers and released solutions.", icon: "chart-box-outline", to: `/catalogue?slug=${SLUG}&kind=history` });
  return <View testID="s200-bitsat" style={{ gap: space.md }}>
    <SectionLabel title={exam.name || "BITSAT"} action="All" onAction={() => router.push(`/exam/${SLUG}` as any)} actionTestID="s200-bitsat-all" />
    <View style={styles.group}>
      {rows.map((r, i) => <Press key={r.id} testID={`s200-bitsat-${r.id}`} onPress={() => router.push(r.to as any)} accessibilityLabel={`BITSAT ${r.title}`} scaleTo={0.99}
        style={[styles.row, i ? styles.divider : undefined]}>
        <IconCircle icon={r.icon} color={i === 0 ? colors.onSurfaceInverse : colors.onSurface} bg={i === 0 ? colors.onSurface : undefined} line={i === 0 ? colors.onSurface : undefined} size={48} />
        <View style={styles.copy}>
          <T size={16} w="bold">{r.title}</T>
          <T size={12.5} color={colors.muted}>{r.body}</T>
        </View>
        <Glyph name="chevron-right" size={18} color={colors.custom_dim} />
      </Press>)}
    </View>
  </View>;
}

const styles = StyleSheet.create({
  group: { borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card, overflow: "hidden" },
  divider: { borderTopWidth: 1, borderTopColor: colors.custom_barLine },
  row: { paddingHorizontal: space.lg, paddingVertical: space.lg, flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 84 },
  copy: { flex: 1, gap: 3 },
});
