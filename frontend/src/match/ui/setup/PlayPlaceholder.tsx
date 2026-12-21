// Phase 94a (REQ-9410): the play screen's placeholder. It shows what setup sent (exam, subjects, chapters, level) and the
// lab's empty board; the real game arrives in Phase 94b. Read-only use of the lab board (src/match/ui/Board).
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useMemo, useState } from "react";
import { ScrollView, StyleSheet, useWindowDimensions, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { Screen } from "@/src/layout/Screen";
import { clampLevel } from "@/src/match/state/levels";
import { TILE } from "@/src/match/tilefit";
import { Board } from "@/src/match/ui/Board";
import { useMotion } from "@/src/motion/MotionProvider";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { loadSyllabus } from "@/src/witcards/data";
import { EXAM_SUBJECTS, type MatchSubjectId, SUBJECT, tierOf } from "./subjects";

export function PlayPlaceholder() {
  const p = useLocalSearchParams<{ exam?: string; subjects?: string; chapter_ids?: string; level?: string }>();
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { width } = useWindowDimensions();
  const { colors } = useTheme();
  const { reduceMotion } = useMotion();
  const exam = p.exam === "NEET" ? "NEET" : "JEE";
  const subjects = (p.subjects ?? "").split(",").filter((s): s is MatchSubjectId => (EXAM_SUBJECTS[exam] as string[]).includes(s));
  const ids = useMemo(() => (p.chapter_ids ?? "").split(",").filter(Boolean), [p.chapter_ids]);
  const level = clampLevel(Number(p.level ?? 1));
  const [names, setNames] = useState<Record<string, string>>({});
  useEffect(() => { // the chapters' names from the cached syllabus (ids are shown until it answers)
    let live = true;
    void loadSyllabus(exam).then((s) => {
      if (!live || !s) return;
      const m: Record<string, string> = {};
      JSON.stringify(s, (_k, v) => { if (v && typeof v === "object" && typeof v.id === "string" && typeof v.name === "string" && Array.isArray(v.subtopics)) m[v.id] = v.name; return v; });
      setNames(m);
    });
    return () => { live = false; };
  }, [exam]);
  const boardW = Math.min(width, 480) - 2 * TILE.margin;
  const n = TILE.cols, boardH = 2 * TILE.boardPad + n * ((boardW - 2 * TILE.boardPad - (n - 1) * TILE.gap) / n) * TILE.ratio + (n - 1) * TILE.gap;
  return (
    <Screen opaque testID="match-play-screen">
      <ScrollView contentContainerStyle={[styles.body, { paddingTop: insets.top + 10, paddingBottom: insets.bottom + 24 }]} showsVerticalScrollIndicator={false}>
        <View style={styles.head}>
          <RoundButton testID="match-play-back" accessibilityLabel="Back to setup" icon="chevronLeft" size={40} onPress={() => (router.canGoBack() ? router.back() : router.replace("/match"))} />
          <View style={{ flex: 1 }}>
            <T variant="eyebrow" style={{ color: colors.textTertiary }}>{`${exam} · MATCH · PREVIEW`}</T>
            <T variant="title" accessibilityRole="header">Ready to play</T>
          </View>
        </View>
        <GlassCard radius={22} style={styles.card}>
          <Line testID="match-play-exam" k="Exam" v={exam} />
          <Line testID="match-play-subjects" k="Subjects" v={subjects.map((s) => SUBJECT[s].name).join(", ") || "-"} />
          <Line testID="match-play-level" k="Level" v={`${level} · ${tierOf(level).name}`} />
          <Line testID="match-play-chapters" k={`Chapters (${ids.length})`} v={ids.map((id) => names[id] ?? id).join(" · ") || "-"} />
        </GlassCard>
        <Board w={boardW} h={boardH} tiles={[]} splashes={[]} reduce={reduceMotion} onSwipe={() => {}} setScroll={() => {}} surface={colors.surfaceSecondary} />
        <T testID="match-play-note" variant="caption" tone="secondary" style={styles.note}>Board placeholder: the game itself arrives in the next pocket.</T>
      </ScrollView>
    </Screen>
  );
}

function Line({ testID, k, v }: { testID: string; k: string; v: string }) {
  return (
    <View testID={testID} style={styles.line}>
      <T variant="eyebrow" tone="tertiary">{k.toUpperCase()}</T>
      <T variant="label" tone="primary">{v}</T>
    </View>
  );
}

const styles = StyleSheet.create({
  body: { gap: 16, paddingHorizontal: 16, width: "100%", maxWidth: 600, alignSelf: "center" },
  head: { flexDirection: "row", alignItems: "center", gap: 12 },
  card: { padding: 18, gap: 12 },
  line: { gap: 3 },
  note: { textAlign: "center" },
});
