// Phase 104 (REQ-10401..10407, 10420, 10421): the old Stories formula content under the name "Formula".
// - FormulaRow: the subject screen's row (Class 11, Class 12) above the Important tab. Its box is reserved at once and the
//   rings mount after the screen's first paint (Q-10402); it collapses if the ring list can't be had (REQ-10405).
// - FormulaList: the Home ⭐ Formula screen: every ring of the exam, grouped by subject, with the glass error card + Retry.
// Ring ids are exactly what /api/stories/rings returns (ringsOf); the look is Home's ring: the gradient band, the pearl
// droplet face, the subject's owner bubble and the glass gloss; seen = calm grey and still, the same rule as Home.
import { LinearGradient } from "expo-linear-gradient";
import { router, useIsFocused } from "expo-router";
import { memo, useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import Svg, { Defs, LinearGradient as SvgGradient, Path, Stop } from "react-native-svg";

import { GlassCard, PressScale, tapFeedback } from "@/src/glass/Glass";
import type { StorySubject } from "@/src/home/homeConfig";
import { Icon, type IconName } from "@/src/icons/Icon";
import { afterPaint } from "@/src/kit/afterPaint";
import { GlassError } from "@/src/kit/WaterKit";
import { StoryRing } from "@/src/objects/StoryRing";
import { storyRing, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { BubbleFace } from "@/src/witcards/SubjectArt";
import type { BubbleId } from "@/src/witcards/subjectArt";
import { isDone, reloadRings, ringsFailed, ringsKnown, ringsOf, type RingInfo, useFormulaRings, useStoriesTick, warmStory } from "./api";

export const RING_BUBBLE: Record<StorySubject, BubbleId> = { Physics: "physics", Chemistry: "chemistry", Maths: "maths", Botany: "botany", Zoology: "zoology" };
const ICON: Record<StorySubject, IconName> = { Physics: "atom", Chemistry: "flask", Maths: "pi", Botany: "leaf", Zoology: "paw" };

/** The icon-kit star (Icon "star" geometry), filled gold → pink: the Formula bubble's placeholder and offline face. */
export function FormulaStar({ size = 22 }: { size?: number }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24">
      <Defs>
        <SvgGradient id="formula-star" x1="0" y1="0" x2="1" y2="1">
          <Stop offset="0" stopColor="#F7C948" />
          <Stop offset="1" stopColor="#F2589B" />
        </SvgGradient>
      </Defs>
      <Path d="M12 2.8l2.84 5.76 6.36.92-4.6 4.49 1.08 6.33L12 17.31l-5.68 2.99 1.08-6.33-4.6-4.49 6.36-.92z" fill="url(#formula-star)" stroke="#E9A23B" strokeWidth={0.8} strokeLinejoin="round" />
    </Svg>
  );
}

/** Phase 63a-WOW: the ring as a glass droplet: a specular cap over the top of the disc and a bright highlight dot. */
export function RingGloss({ size }: { size: number }) {
  const d = size * 0.78, o = (size - d) / 2;
  return (
    <View pointerEvents="none" style={[styles.gloss, { left: o, top: o, width: d, height: d * 0.5, borderTopLeftRadius: d / 2, borderTopRightRadius: d / 2 }]}>
      <LinearGradient colors={["rgba(255,255,255,0.38)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
      <View style={[styles.glint, { left: d * 0.2, top: d * 0.1 }]} />
    </View>
  );
}

/** One Formula ring: the subject's bubble in Home's ring, labelled "Class 11" / "Class 12"; a tap opens the story viewer. */
const FormulaRing = memo(function FormulaRing({ r, size, width, running, color, seen }: { r: RingInfo; size: number; width: number; running: boolean; color?: string; seen: boolean }) {
  const light = useTheme().scheme === "light";
  return (
    <PressScale testID={`formula-ring-${r.id}`} accessibilityRole="button" accessibilityLabel={`${r.subject} formula, Class ${r.cls}${seen ? ", seen" : ", nayi"}`}
      onPressIn={() => warmStory(r.id, light ? "light" : "navy")} onPress={() => { tapFeedback(); afterPaint(() => router.push(`/stories/${r.id}`)); }} style={[styles.item, { width }]}>
      <View testID={`formula-ring-${r.id}-${seen ? "seen" : "new"}`}>
        <StoryRing size={size} running={running} seen={seen} pearl={storyRing.tint[r.subject]}>
          <BubbleFace testID={`formula-ring-${r.id}-bubble`} id={RING_BUBBLE[r.subject]}
            placeholder={<View style={styles.face}><Icon name={ICON[r.subject]} size={18} strokeWidth={2.2} color={light ? storyRing.iconLight[r.subject] : storyRing.icon[r.subject]} /><T variant="caption" style={styles.cls}>{r.cls}</T></View>} />
        </StoryRing>
        <RingGloss size={size} />
      </View>
      <T testID={`formula-label-${r.id}`} variant="caption" numberOfLines={1} tone={color ? undefined : "secondary"} style={[styles.label, color ? { color } : null]}>{`Class ${r.cls}`}</T>
    </PressScale>
  );
});

/** After the screen's own content has painted: `ready` (the caller's data is in), then a frame, then the browser's idle
 *  time (at most 400 ms later), so the Formula rings never share a frame with the chapter list (Q-10402). */
function useAfterPaint(ready = true) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (!ready || on) return;
    const g = globalThis as { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number; cancelIdleCallback?: (h: number) => void };
    let h: number | undefined, t: ReturnType<typeof setTimeout> | undefined;
    const f = requestAnimationFrame(() => { if (g.requestIdleCallback) h = g.requestIdleCallback(() => setOn(true), { timeout: 400 }); else t = setTimeout(() => setOn(true), 60); });
    return () => { cancelAnimationFrame(f); if (h !== undefined) g.cancelIdleCallback?.(h); if (t) clearTimeout(t); };
  }, [ready, on]);
  return on;
}

const ROW_RING = 52;
/** The subject screen's Formula row (REQ-10401/10402/10404/10405). `subject` null = a subject with no rings (English, LR,
 *  the Biology chooser): nothing at all. `ink` is the water sheet's text colours; `ready` = the screen's chapters are in. */
export function FormulaRow({ exam, subject, ink, ready }: { exam: "JEE" | "NEET"; subject: StorySubject | null; ink: { on: string; soft: string }; ready: boolean }) {
  const on = useAfterPaint(ready);
  useStoriesTick();
  const running = useIsFocused();
  const rings = subject ? ringsOf(exam, subject) : [];
  useFormulaRings(rings.map((r) => r.id).join(","), on && !!subject, useTheme().scheme === "light" ? "light" : "navy");
  if (!subject) return null;
  if (ringsFailed() || (on && ringsKnown() && !rings.length && !ringsLoadingHint(exam))) return null; // REQ-10405: hidden; the screen keeps working
  return (
    <View testID="subject-formula" style={styles.row}>
      <View style={styles.head}>
        <T testID="subject-formula-title" variant="headline" accessibilityRole="header" style={{ color: ink.on }}>Formula</T>
        <T variant="caption" numberOfLines={2} style={{ color: ink.soft }}>Quick formula stories</T>
      </View>
      {on ? rings.map((r) => <FormulaRing key={r.id} r={r} size={ROW_RING} width={ROW_RING + 18} running={running} color={ink.soft} seen={isDone(r.id)} />) : null}
    </View>
  );
}
/** The phone's copy can predate phase 104 (no exam field); while the fresh list is coming, the row keeps its place. */
const ringsLoadingHint = (exam: "JEE" | "NEET") => !ringsOf(exam).length && !ringsOf(exam === "JEE" ? "NEET" : "JEE").length && !ringsFailed();

const ORDER: Record<"JEE" | "NEET", StorySubject[]> = { JEE: ["Physics", "Chemistry", "Maths"], NEET: ["Physics", "Chemistry", "Botany", "Zoology"] };
/** The Home ⭐ Formula screen's list (REQ-10407, 10421): each subject a glass card with its Class 11 and Class 12 rings. */
export function FormulaList({ exam }: { exam: "JEE" | "NEET" }) {
  useStoriesTick();
  const running = useIsFocused();
  const [busy, setBusy] = useState(false);
  const rings = ringsOf(exam);
  useFormulaRings(rings.map((r) => r.id).join(","), true, useTheme().scheme === "light" ? "light" : "navy");
  if (!rings.length) {
    if (ringsFailed() && !busy) {
      return <GlassError testID="formula-error" textTestID="formula-error-text" text="Formula abhi load nahi hua. Net check karke dobara try karo."
        retry={{ label: "Retry", testID: "formula-retry", onPress: () => { setBusy(true); void reloadRings().finally(() => setBusy(false)); } }} />;
    }
    return <View testID="formula-loading" style={styles.loading}><T variant="callout" tone="secondary">Loading formula stories…</T></View>;
  }
  return (
    <View testID="formula-list" style={styles.list}>
      {ORDER[exam].map((s) => {
        const mine = rings.filter((r) => r.subject === s);
        if (!mine.length) return null;
        const done = mine.filter((r) => isDone(r.id)).length;
        return (
          <GlassCard key={s} testID={`formula-group-${s.toLowerCase()}`} radius={22} style={styles.card}>
            <View style={styles.cardHead}>
              <T variant="section" accessibilityRole="header">{s}</T>
              <T testID={`formula-group-${s.toLowerCase()}-seen`} variant="caption" tone="secondary">{`${done} of ${mine.length} seen`}</T>
            </View>
            <View style={styles.rings}>
              {mine.map((r) => <FormulaRing key={r.id} r={r} size={64} width={92} running={running} seen={isDone(r.id)} />)}
            </View>
          </GlassCard>
        );
      })}
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: ROW_RING + 30 },
  head: { flex: 1, gap: 2 },
  item: { alignItems: "center", gap: 6 },
  face: { alignItems: "center", gap: 1 },
  cls: { fontSize: 12, lineHeight: 15 },
  label: { textAlign: "center", fontSize: 12, lineHeight: 16 },
  gloss: { position: "absolute", overflow: "hidden" },
  glint: { position: "absolute", width: 9, height: 5, borderRadius: 4, backgroundColor: "rgba(255,255,255,0.9)", transform: [{ rotate: "-32deg" }] },
  list: { gap: 14 },
  card: { padding: 16, gap: 12 },
  cardHead: { flexDirection: "row", alignItems: "baseline", justifyContent: "space-between" },
  rings: { flexDirection: "row", gap: 8 },
  loading: { paddingVertical: 24, alignItems: "center" },
});
