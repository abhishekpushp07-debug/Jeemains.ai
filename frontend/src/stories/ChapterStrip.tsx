// Phase 138 (REQ-13807, 13808): the viewer's top rows under the name. "Chapter" | "Cards" tabs (Chapter opens the
// chooser sheet; Cards is the deck in front) and one horizontal strip of the subject's chapters, the current one
// highlighted and scrolled into view. Static glass chips (tint, rim, border); no blur, no decorative motion.
import { type ComponentRef, memo, useEffect, useRef } from "react";
import { Pressable, ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";

import type { Syllabus, MatchSubjectId } from "@/src/match/ui/setup/subjects";
import { SUBJECT } from "@/src/match/ui/setup/subjects";
import { radius, space, useTheme } from "@/src/theme";
import { subjectHueKey, useHues } from "@/src/tint/tint";
import { T } from "@/src/type/Text";
import { type Exam, type Place, useExamRings, useSubjectChapters } from "./chooser";

/** The height the two rows take (tabs 44 + 2×2 padding + 2 border + gap 8 + strip 36 + 8, rounded): the slide sits below it. */
export const TOP_ROWS = 100;

export function ViewerTabs({ sheet, onChapter, onCards }: { sheet: boolean; onChapter: () => void; onCards: () => void }) {
  const { colors } = useTheme();
  const tab = (id: "chapter" | "cards", label: string, on: boolean, press: () => void) => (
    <Pressable testID={`story-tab-${id}`} accessibilityRole="tab" accessibilityState={{ selected: on }} aria-selected={on} onPress={press}
      style={[styles.tab, on ? { backgroundColor: colors.onSurface } : null]}>
      <T variant="label" style={{ color: on ? colors.surface : colors.onSurface }}>{label}</T>
    </Pressable>
  );
  return (
    <View testID="story-tabs" accessibilityRole="tablist" style={[styles.tabs, { borderColor: colors.rimBright, backgroundColor: colors.glassTop }]}>
      {tab("chapter", "Chapter", sheet, onChapter)}
      {tab("cards", "Cards", !sheet, onCards)}
    </View>
  );
}

export const ChapterStrip = memo(function ChapterStrip({ exam, subject, syl, current, onPlace }: {
  exam: Exam; subject: MatchSubjectId; syl: Syllabus | null | undefined; current?: string; onPlace: (p: Place) => void;
}) {
  const { colors } = useTheme();
  const accent = useHues()[subjectHueKey(SUBJECT[subject].group ?? SUBJECT[subject].syllabus)].stroke;
  useExamRings(exam);
  const { strip, byKey } = useSubjectChapters(exam, subject, syl, current);
  const ref = useRef<ComponentRef<typeof ScrollView>>(null);
  const ws = useRef<Record<string, number>>({}); // chip widths; x is summed from them (web's onLayout misses a chip that only moved)
  const { width } = useWindowDimensions();
  const vw = useRef(0);
  const centre = (id?: string) => {
    const i = id ? strip.findIndex((r) => r.id === id) : -1;
    if (i < 0 || ws.current[id!] === undefined) return;
    let x = space.md;
    for (let j = 0; j < i; j++) x += (ws.current[strip[j].id] ?? 0) + space.sm;
    ref.current?.scrollTo({ x: Math.max(0, x - ((vw.current || width) - ws.current[id!]) / 2), animated: false });
  };
  useEffect(() => { // the current chapter in view (centred when it can be), after this frame's layout
    const go = () => centre(current);
    const f = requestAnimationFrame(go), t = setTimeout(go, 250); // and once more after late layout (fonts, the ring's slides arriving)
    return () => { cancelAnimationFrame(f); clearTimeout(t); };
  }, [current, subject, strip.length, width]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <ScrollView ref={ref} testID="story-strip" horizontal showsHorizontalScrollIndicator={false} style={styles.strip} contentContainerStyle={styles.stripIn}
      onLayout={(e) => { vw.current = e.nativeEvent.layout.width; centre(current); }}
      onContentSizeChange={() => centre(current)}>
      {strip.map((r) => {
        const on = r.id === current;
        return (
          <Pressable key={r.id} testID={`story-strip-${r.id}`} hitSlop={{ top: 4, bottom: 4 }} accessibilityRole="button" accessibilityState={{ selected: on }} accessibilityLabel={r.name}
            onLayout={(e) => { ws.current[r.id] = e.nativeEvent.layout.width; if (on) centre(r.id); }}
            onPress={() => { const c = byKey.get(r.id); if (c && !on) onPlace({ ring: c.ring, at: c.at }); }}
            style={[styles.chip, { borderColor: on ? accent : colors.rimBright, backgroundColor: on ? colors.surfaceSecondary : colors.glassTop }]}>
            <T variant="caption" numberOfLines={1} style={{ color: colors.onSurface, maxWidth: 200 }}>{r.name}</T>
          </Pressable>
        );
      })}
    </ScrollView>
  );
});

const styles = StyleSheet.create({
  tabs: { alignSelf: "flex-start", marginLeft: space.md, flexDirection: "row", borderRadius: radius.pill, borderWidth: 1, padding: 2, gap: 2 },
  tab: { height: 44, minWidth: 88, borderRadius: radius.pill, alignItems: "center", justifyContent: "center", paddingHorizontal: space.md },
  strip: { flexGrow: 0, height: 36 },
  stripIn: { gap: space.sm, paddingHorizontal: space.md, alignItems: "center", height: 36 },
  chip: { flexShrink: 0, height: 36, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center", paddingHorizontal: 14 },
});
