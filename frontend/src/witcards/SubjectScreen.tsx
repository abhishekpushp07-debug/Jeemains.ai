// Subject page (Phase 4, pockets m–n): Class 11 / Class 12 tabs (remembers the last one), the chapter list with
// subtopic and card counts or "Soon", Biology grouped Botany / Zoology, and a Favourites button.
import { useLocalSearchParams, useRouter } from "expo-router";
import { memo, useEffect, useMemo, useState } from "react";
import { LinearGradient } from "expo-linear-gradient";
import { Pressable, StyleSheet, View } from "react-native";
import Animated, { cancelAnimation, Easing, interpolate, useAnimatedStyle, useReducedMotion, useSharedValue, withRepeat, withSequence, withTiming } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { isSubjectId, SUBJECTS } from "@/src/explore/explore";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ProgressRing } from "@/src/kit/motion2";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { fonts, lab, useTheme, water } from "@/src/theme";
import { Marker, subjectHueKey, useHues } from "@/src/tint/tint";
import { SheetButton, useWater, useWaterHue, WaterBar, WaterSheet, WaterSwitch } from "@/src/tint/water";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";
import { BLOOD, BloodGloss } from "@/src/witcards/Balloon";
import { Chapter, loadCounts, loadSyllabus, subjectChapters, useMarks } from "@/src/witcards/data";
import { Loading, Page } from "@/src/witcards/Page";
import { GlassError } from "@/src/kit/WaterKit";

type Cls = "Class 11" | "Class 12";
export default function SubjectPage() {
  const { subject } = useLocalSearchParams<{ subject: string }>();
  const router = useRouter();
  const { exam } = usePrefs();
  const sid = isSubjectId(subject) ? subject : "physics";
  // iteration 93: Biology exists only in the NEET syllabus - a cold load must not paint the JEE syllabus (empty Class 11 grid)
  // while prefs are still settling, and a stale syllabus reply must never overwrite the current exam's
  const ex = sid === "biology" ? "NEET" : exam ?? "JEE";
  const name = SUBJECTS[sid].name;
  const [cls, setCls] = useState<Cls>("Class 11");
  const [syl, setSyl] = useState<Awaited<ReturnType<typeof loadSyllabus>> | undefined>(undefined);
  const [counts, setCounts] = useState<Record<string, number>>({});
  const tabKey = `witcards.tab.${sid}`;

  useEffect(() => { void storage.getItem<string>(tabKey, "Class 11").then((v) => setCls(v === "Class 12" ? "Class 12" : "Class 11")); }, [tabKey]);
  useEffect(() => {
    let live = true;
    setSyl(undefined);
    void loadSyllabus(ex).then((v) => { if (live) setSyl(v); });
    void loadCounts(ex).then((c) => { if (live) setCounts(c ?? {}); });
    return () => { live = false; };
  }, [ex]);
  const blocks = useMemo(() => subjectChapters(syl ?? null, name, cls), [syl, name, cls]);
  const seenBy = useSeenByChapter(counts);
  const { fav_chapters } = useMarks();
  // Phase 27b (Q-201): a class switch mounts the first rows in the tap frame and the rest on the next frame, so the
  // glide never shares one long frame with the whole new list. Rows are memoised, so marks/counts only touch their row.
  const [limit, setLimit] = useState(FIRST_ROWS);
  useEffect(() => {
    const f = requestAnimationFrame(() => setLimit(Infinity));
    return () => cancelAnimationFrame(f);
  }, [cls]);
  const pick = (v: Cls) => { if (v === cls) return; setLimit(FIRST_ROWS); setCls(v); void storage.setItem(tabKey, v); };
  let left = limit;
  let num = 0; // the class's running chapter number (01, 02…)
  const h = useHues();
  const insets = useSafeAreaInsets();
  const { ink } = useWater();

  // Phase 34e (Lab D, Water Glass): the water-glass sheet carries the head, the Class switch and the class's progress.
  const total = blocks.reduce((a, b) => {
    for (const c of b.chapters) { a.chapters += 1; a.cards += counts[c.id] ?? 0; a.seen += seenBy[c.id] ?? 0; }
    return a;
  }, { chapters: 0, cards: 0, seen: 0 });
  const sheet = (
    <WaterSheet testID="subject-sheet" style={[styles.sheet, { marginTop: insets.top + 8 }]}>
      <View style={styles.top}>
        <SheetButton testID={`subject-${sid}-back`} label="Back" icon="chevronLeft" onPress={() => (router.canGoBack() ? router.back() : router.replace("/home"))} />
        <View style={{ flex: 1 }}>
          <T variant="eyebrow" style={{ color: ink.soft, letterSpacing: 1.6 }}>{`${ex} · WIT CARDS`}</T>
          <T testID={`subject-${sid}-title`} variant="title" accessibilityRole="header" style={{ color: ink.on }}>{name}</T>
        </View>
        <SheetButton testID="subject-favourites-button" icon="star" label="Favourites" onPress={() => router.push(`/favourites/${sid}`)} />
      </View>
      {/* Phase 59 (REQ-1244): the Important section: the cards saved with the balloon, opened in the same viewer */}
      <ImportantTab onPress={() => router.push(`/cards/important?subject=${sid}`)} />
      <WaterSwitch testID="subject-class-tabs" value={cls} onChange={pick} ids={["subject-tab-11", "subject-tab-12"]} />
      {syl && total.chapters ? ( // not while the exam / syllabus is still settling (no "0 chapters" flash)
        <View style={{ gap: 8 }}>
          <T testID="subject-totals" variant="caption" style={{ color: ink.soft }}>{`${total.chapters} chapters · ${total.cards} Wit Cards · ${total.seen} seen`}</T>
          <WaterBar testID="subject-progress" value={total.cards ? total.seen / total.cards : 0} />
        </View>
      ) : null}
    </WaterSheet>
  );

  return (
    <Page testID={`subject-${sid}`} title={name} head={sheet}>
      {syl === undefined ? <Loading testID="subject-loading" /> : syl === null ? (
        <GlassError textTestID="subject-offline" text="Internet nahi mil raha. Net check karke dobara try karo." />
      ) : blocks.map((b) => {
        const rows = b.chapters.slice(0, Math.max(0, left));
        const first = num;
        num += b.chapters.length;
        left -= rows.length;
        return (
          <View key={b.group ?? "all"} style={{ gap: 12 }}>
            {b.group ? (
              <View style={styles.groupRow}>
                <View style={[styles.groupDot, { backgroundColor: h[subjectHueKey(b.group)].stroke }]} />
                <T testID={`subject-group-${b.group.toLowerCase()}`} variant="eyebrow" tone="tertiary" style={h[subjectHueKey(b.group)].ink !== "#FFFFFF" ? { color: h[subjectHueKey(b.group)].ink } : undefined}>{b.group.toUpperCase()}</T>
              </View>
            ) : null}
            {rows.map((c, i) => <ChapterRow key={c.id} n={first + i + 1} chapter={c} cards={counts[c.id] ?? 0} done={seenBy[c.id] ?? 0} fav={fav_chapters.includes(c.id)} />)}
          </View>
        );
      })}
    </Page>
  );
}

const FIRST_ROWS = 6;

// Phase 62-UI (REQ-1289..1291): the Important tab in glossy blood red. A soft light ray lies on the first diagonal
// (top-left -> bottom-right) and swings on the tab's centre to the second (top-right -> bottom-left) and back, clipped to
// the rounded tab: 2.4 s each way, a short rest, eased, on the UI thread; still while Reduce Motion is on.
const RAY_MS = 2400, RAY_REST = 600, RAY_H = 18;
const RAY_FADE = ["rgba(255,255,255,0)", "rgba(255,255,255,0.08)", "rgba(255,255,255,0.34)", "rgba(255,255,255,0.08)", "rgba(255,255,255,0)"] as const;
function ImportantTab({ onPress }: { onPress: () => void }) {
  const still = useReducedMotion();
  const [box, setBox] = useState({ w: 0, h: 0 });
  const p = useSharedValue(0);
  const tilt = box.w ? (Math.atan2(box.h, box.w) * 180) / Math.PI : 0; // the diagonal's angle (length x breadth)
  useEffect(() => {
    if (still) { cancelAnimation(p); p.set(0); return; }
    const e = { duration: RAY_MS, easing: Easing.inOut(Easing.cubic) };
    p.set(withRepeat(withSequence(withTiming(1, e), withTiming(1, { duration: RAY_REST }), withTiming(0, e), withTiming(0, { duration: RAY_REST })), -1));
    return () => cancelAnimation(p);
  }, [still, p]);
  const ray = useAnimatedStyle(() => ({ transform: [{ rotate: `${interpolate(p.get(), [0, 1], [tilt, -tilt])}deg` }] }), [tilt]);
  const len = Math.hypot(box.w, box.h) + 24;
  return (
    <Pressable testID="subject-important-open" accessibilityRole="button" accessibilityLabel="Open Important cards" onPress={onPress}
      style={({ pressed }) => [styles.important, { opacity: pressed ? 0.88 : 1, transform: [{ scale: pressed ? 0.985 : 1 }] }]}>
      <View style={styles.importantClip} onLayout={(e) => { const { width: w, height: h } = e.nativeEvent.layout; setBox((b) => (b.w === w && b.h === h ? b : { w, h })); }}>
        <BloodGloss />
        {box.w ? <Animated.View testID="important-tab-ray" pointerEvents="none" style={[styles.ray, { width: len, left: (box.w - len) / 2, top: (box.h - RAY_H) / 2 }, ray]}>
          <LinearGradient colors={RAY_FADE} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        </Animated.View> : null}
        {/* Phase 63b: red liquid glass: a bright specular arc along the top and a soft lower caustic */}
        {/* Phase 63e: a deep red gel: a bright white specular top highlight */}
        <LinearGradient pointerEvents="none" colors={["rgba(255,255,255,0.42)", "rgba(255,255,255,0.06)", "rgba(255,255,255,0)"]} locations={[0, 0.7, 1]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.importantGel} />
        <View pointerEvents="none" style={styles.importantArc} />
        <View pointerEvents="none" style={styles.importantCaustic} />
        <View><Icon name="star" size={18} color="#FFFFFF" /></View>
        <View style={{ flex: 1 }}>
          <T variant="headline" style={{ color: "#FFFFFF" }}>Important</T>
          <T testID="subject-important-hint" variant="caption" numberOfLines={1} style={{ color: "rgba(255,255,255,0.88)" }}>Saved cards, one swipe at a time</T>
        </View>
        <View><Icon name="chevronRight" size={18} color="rgba(255,255,255,0.88)" /></View>
      </View>
    </Pressable>
  );
}

// Phase 34e refinements: a fine magazine numeral, one light subtopic line (the first) with a "+N" pill, and on the right the
// card-count pill in a faint exam water tint (a pearl "Soon" pill when there are none) over the ring once started.
const ChapterRow = memo(function ChapterRow({ n, chapter, cards, done, fav }: { n: number; chapter: Chapter; cards: number; done: number; fav: boolean }) {
  const { colors, scheme } = useTheme();
  const router = useRouter();
  const hue = useHues()[subjectHueKey(chapter.group ?? chapter.subject)];
  const wHue = useWaterHue();
  const look = scheme === "light" ? "light" : "dark";
  const pearl = look === "light" ? lab.pearl.light : water.chip.dark.base; // navy: a faint frost, so the text keeps its contrast
  const names = chapter.subtopics[0]?.name ?? ""; // one light line: the first subtopic, the rest as a "+N" pill
  const more = Math.max(0, chapter.subtopics.length - 1);
  return (
    <PressScale testID={`chapter-row-${chapter.id}`} accessibilityRole="button" accessibilityLabel={chapter.name} onPress={() => router.push(`/chapter/${chapter.id}`)}>
      <GlassCard style={styles.row}>
        <Marker color={hue.stroke} top={18} bottom={18} left={7} />
        <T testID={`chapter-row-${chapter.id}-num`} style={[styles.num, { color: colors.textTertiary }]}>{String(n).padStart(2, "0")}</T>
        <View style={{ flex: 1, gap: 5 }}>
          <T variant="headline">{chapter.name}</T>
          {chapter.subtopics.length ? (
            <View style={styles.subRow}>
              <T testID={`chapter-row-${chapter.id}-subtopics`} variant="caption" tone="secondary" numberOfLines={1} style={styles.subText}>{names}</T>
              {more > 0 ? <View style={[styles.more, { backgroundColor: pearl, borderColor: colors.hairline }]}><T variant="caption" tone="secondary" style={styles.pillText}>{`+${more}`}</T></View> : null}
            </View>
          ) : null}
        </View>
        {/* Icons sit in a View: on web a bare svg would paint under the glass blur layer and look smudged. */}
        <View style={styles.side}>
          <View testID={`chapter-row-${chapter.id}-meta`} accessibilityLabel={metaLine(chapter, cards)}
            style={[styles.pill, cards ? { backgroundColor: wHue.wash, borderColor: wHue.stroke + "55" } : { backgroundColor: pearl, borderColor: lab.pearlRim[look] }]}>
            <T variant="caption" style={[styles.pillText, { color: cards ? wHue.ink : colors.textSecondary }]}>{cards ? `${cards} cards` : "Soon"}</T>
          </View>
          {(cards && done > 0) || fav ? (
            <View style={styles.icons}>
              {cards && done > 0 ? <ProgressRing value={done / cards} size={22} testID={`chapter-row-${chapter.id}-ring`} color={hue.stroke} /> : null}
              {fav ? <Icon testID={`chapter-row-${chapter.id}-star`} name="star" size={16} color={colors.textLarge} strokeWidth={2} filled /> : null}
            </View>
          ) : null}
        </View>
        <Icon name="chevronRight" size={14} color={colors.textSecondary} />
      </GlassCard>
    </PressScale>
  );
});

/** A chapter's first two subtopics and how many more; its counts (Phase 34e, from the lab's rows). */
export function subtopicLine(c: Chapter) {
  const names = c.subtopics.slice(0, 2).map((t) => t.name);
  const more = c.subtopics.length - names.length;
  return names.join(" · ") + (more > 0 ? ` · +${more}` : "");
}
export const metaLine = (c: Chapter, cards: number) => `${c.subtopics.length} subtopics · ${cards ? `${cards} Wit Cards` : "Soon"}`;

/** Seen cards per chapter (Phase 27b rings): each chapter's cached card ids (saved when its deck was opened) met with the
 * seen marks; 0 until the deck has been opened once on this phone. One read for the whole screen, after first paint. */
export function useSeenByChapter(counts: Record<string, number>) {
  const { seen } = useMarks();
  const [ids, setIds] = useState<Record<string, string[]>>({});
  const withCards = Object.keys(counts).filter((k) => counts[k] > 0).sort().join(",");
  useEffect(() => {
    if (!withCards) return;
    let alive = true;
    void Promise.all(withCards.split(",").map((id) => storage.getItem(`witcards.chapter.${id}`, "").then((raw) => {
      try { return [id, typeof raw === "string" && raw ? (JSON.parse(raw) as { cards: { id: string }[] }).cards.map((c) => c.id) : []] as const; } catch { return [id, []] as const; }
    }))).then((rows) => { if (alive) setIds(Object.fromEntries(rows)); });
    return () => { alive = false; };
  }, [withCards]);
  return useMemo(() => {
    const set = new Set(seen);
    return Object.fromEntries(Object.entries(ids).map(([k, v]) => [k, v.filter((x) => set.has(x)).length]));
  }, [ids, seen]);
}

const styles = StyleSheet.create({
  important: { borderRadius: 16, backgroundColor: BLOOD.base, shadowColor: BLOOD.light, shadowOpacity: 0.55, shadowRadius: 16, shadowOffset: { width: 0, height: 4 }, elevation: 6 }, // a soft red glow
  importantGel: { position: "absolute", left: 8, right: 8, top: 2, height: "44%", borderTopLeftRadius: 14, borderTopRightRadius: 14, borderBottomLeftRadius: 20, borderBottomRightRadius: 20 },
  importantClip: { minHeight: 56, flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 14, borderRadius: 16, borderWidth: 1, borderColor: BLOOD.deep, overflow: "hidden" },
  ray: { position: "absolute", height: RAY_H },
  importantArc: { position: "absolute", left: 6, right: 6, top: 1, height: "70%", borderTopLeftRadius: 16, borderTopRightRadius: 16, borderTopWidth: 2, borderColor: "transparent", borderTopColor: "rgba(255,255,255,0.7)" },
  importantCaustic: { position: "absolute", left: 18, right: 18, bottom: 1, height: 2, borderRadius: 1, backgroundColor: "rgba(255,170,175,0.45)" },
  sheet: { marginHorizontal: 12, marginBottom: 16 },
  top: { flexDirection: "row", alignItems: "center", gap: 12 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, paddingHorizontal: 16, paddingVertical: 14 },
  groupRow: { marginTop: 8, justifyContent: "center" },
  groupDot: { position: "absolute", left: -11, width: 6, height: 6, borderRadius: 3 }, // in the margin: the label keeps its place
  icons: { flexDirection: "row", alignItems: "center", gap: 8 },
  num: { fontFamily: fonts.regular, fontSize: 24, lineHeight: 28, letterSpacing: -0.5, width: 30, fontVariant: ["tabular-nums"] },
  subRow: { flexDirection: "row", alignItems: "center", gap: 6 },
  subText: { flexShrink: 1, fontFamily: fonts.regular },
  more: { flexShrink: 0, borderRadius: 999, borderWidth: StyleSheet.hairlineWidth, paddingHorizontal: 6, minHeight: 18, justifyContent: "center" },
  side: { alignItems: "flex-end", gap: 6 },
  pill: { borderRadius: 999, borderWidth: 1, paddingHorizontal: 9, minHeight: 22, justifyContent: "center" },
  pillText: { fontSize: 11, lineHeight: 14 },
});
