import React, { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Modal, PanResponder, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { AssetImage } from "@/src/components/AssetImage";
import { MathText } from "@/src/components/MathText";
import { ErrorBox, Icon, Notice, Press, Skeleton, T } from "@/src/components/ui";
import { Pill } from "@/src/components/design";
import { imagePaths } from "@/src/assets/paperAssets";
import { fmtClock } from "@/src/navigation";
import { colors, radius, space } from "@/src/theme";
import { SolutionOpen } from "./state";
import { pictureCount, SheetContent } from "./useSolution";

export const LOCKED_LINE = "Is sawaal ka jawab ab pakka hai. Sirf “Mark for review” badal sakte hain.";

/** The solution of one question during the paper: the whole screen, as the result shows it (pack v7 §2.3). */
export function SolutionSheet({ attemptId, number, open, timed, content, error, onRetry, onClose, serverNow }: {
  attemptId: string; number: number | string; open: SolutionOpen; timed: boolean; content?: SheetContent; error: string;
  onRetry: () => void; onClose: () => void; serverNow: () => number;
}) {
  const insets = useSafeAreaInsets();
  const [, setBeat] = useState(0);
  useEffect(() => {
    if (!timed) return;
    const t = setInterval(() => setBeat(b => b + 1), 1000);
    return () => clearInterval(t);
  }, [timed]);
  const closing = useRef(onClose);
  useEffect(() => { closing.current = onClose; });
  // Pulled down from the top: the same as "Band karo".
  const pull = useRef(PanResponder.create({
    onMoveShouldSetPanResponder: (_, g) => g.dy > 12 && Math.abs(g.dy) > Math.abs(g.dx),
    onPanResponderRelease: (_, g) => { if (g.dy > 80) closing.current(); },
  })).current;
  const left = Math.max(0, Math.ceil(open.until - serverNow()));
  return (
    <Modal visible animationType="slide" onRequestClose={onClose} statusBarTranslucent>
      <View testID="solution-sheet" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
        <View {...pull.panHandlers} style={styles.head}>
          <View style={styles.handle} />
          <View style={styles.titleRow}>
            <T testID="solution-sheet-title" w="heavy" size={13} color={colors.brandText} style={styles.title}>SOLUTION · Question {number}</T>
            <Press testID="solution-sheet-x" onPress={onClose} accessibilityLabel="Solution band karo, wapas paper par" style={styles.x}>
              <Icon name="close" size={20} color={colors.onSurface} />
            </Press>
          </View>
          {timed ? <View style={styles.chips}>
            <View testID="solution-sheet-countdown" accessibilityLabel={`Is sawaal ke liye bacha ${fmtClock(left)}`} style={styles.pink}>
              <Icon name="timer-sand" size={14} color={colors.custom_hcBlood} />
              <T w="heavy" size={12} color={colors.custom_hcBlood} style={styles.num}>Is sawaal ke liye bacha {fmtClock(left)}</T>
            </View>
            <View testID="solution-sheet-paper-clock" style={styles.grey}>
              <Icon name="pause-circle-outline" size={14} color={colors.custom_softText} />
              <T w="bold" size={12} color={colors.custom_softText} style={styles.num}>Paper ki ghadi ruki hai · {fmtClock(Math.ceil(open.paper_left))}</T>
            </View>
          </View> : null}
          <View testID="solution-sheet-locked" style={styles.lock}>
            <Icon name="lock-outline" size={15} color={colors.custom_hcSoft} />
            <T size={12.5} w="semibold" color={colors.custom_hcSoft} style={styles.grow}>{LOCKED_LINE}</T>
          </View>
          {open.ends_paper ? <Notice tone="warning" testID="solution-sheet-ends-paper">Solution ka kul samay kam bacha hai: is solution ka samay khatam hote hi paper bhi khatam ho jayega.</Notice> : null}
        </View>
        <ScrollView testID="solution-sheet-body" contentContainerStyle={styles.body}>
          {content ? <Body attemptId={attemptId} c={content} /> : error ? <ErrorBox error={error} retry={onRetry} testID="solution-sheet-error" />
            : <View testID="solution-sheet-loading" style={{ gap: space.md }}><Skeleton h={48} /><Skeleton h={220} /></View>}
        </ScrollView>
        <View style={[styles.dock, { paddingBottom: insets.bottom + space.sm }]}>
          <Pill testID="solution-sheet-close" kind="brand" size="lg" icon="arrow-left" label="Band karo · wapas paper par" onPress={onClose} />
        </View>
      </View>
    </Modal>
  );
}

// The result's solution part, in the same order: the key, the written solution (or "key only"), every picture, AI.
function Body({ attemptId, c }: { attemptId: string; c: SheetContent }) {
  const labels = c.source_option_labels || {};
  const answer = c.answer == null ? "" : String(c.answer);
  const n = pictureCount(c);
  const paths = imagePaths(attemptId, { id: c.question_id, solution_asset_count: n }, "solution");
  const written = typeof c.solution === "string" && c.solution.trim() ? c.solution : "";
  const keyOnly = c.solution_kind === "answer_key_only" || (!written && !n);
  const ai = typeof c.ai_solution === "string" && c.ai_solution.trim() ? c.ai_solution : "";
  return <View style={{ gap: space.md }}>
    {answer ? <View testID="solution-sheet-key" style={styles.key}>
      <Icon name="check-circle" size={18} color={colors.success} />
      <T w="heavy" size={15} color={colors.success}>Sahi jawab {labels[answer] || answer}</T>
    </View> : null}
    {written ? <MathText testID="solution-sheet-text" size={15} text={written} />
      : keyOnly ? <T testID="solution-sheet-key-only" size={13} color={colors.custom_onReading}>The source provides this key only</T> : null}
    {paths.map((path, i) => <AssetImage key={path} testID={`solution-sheet-image-${i}`} path={path} label={`Solution picture ${i + 1}`} />)}
    {ai ? <View style={{ gap: 6 }}>
      <T w="heavy" size={11} color={colors.custom_eyebrow} style={styles.title}>STEP-BY-STEP SOLUTION</T>
      <MathText testID="solution-sheet-ai" size={14} text={ai} />
    </View> : null}
  </View>;
}

/** Shown while the Solution button's press is on its way. */
export function SolutionSpinner() { return <ActivityIndicator size="small" color={colors.custom_hcBlood} />; }

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.custom_card },
  head: { paddingHorizontal: space.lg, gap: space.sm, paddingBottom: space.sm, borderBottomWidth: 1, borderBottomColor: colors.custom_cardLine },
  handle: { alignSelf: "center", width: 40, height: 4, borderRadius: 2, backgroundColor: colors.custom_qFreshLine },
  titleRow: { flexDirection: "row", alignItems: "center", gap: space.sm },
  title: { flex: 1, letterSpacing: 1.6 },
  x: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_cardRaised, alignItems: "center", justifyContent: "center" },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: space.sm },
  pink: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 32, paddingHorizontal: 12, borderRadius: radius.pill, backgroundColor: colors.custom_hcPink, borderWidth: 1, borderColor: colors.custom_hcRose },
  grey: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 32, paddingHorizontal: 12, borderRadius: radius.pill, backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  num: { fontVariant: ["tabular-nums"] },
  lock: { flexDirection: "row", alignItems: "flex-start", gap: 8, padding: space.sm, borderRadius: 12, backgroundColor: colors.custom_hcPink },
  grow: { flex: 1, minWidth: 0 },
  body: { padding: space.lg, gap: space.md, paddingBottom: space.xl },
  key: { flexDirection: "row", alignItems: "center", gap: 8, padding: space.md, borderRadius: 14, backgroundColor: colors.custom_successSoft },
  dock: { paddingHorizontal: space.lg, paddingTop: space.sm, borderTopWidth: 1, borderTopColor: colors.custom_cardLine, backgroundColor: colors.custom_card },
});
