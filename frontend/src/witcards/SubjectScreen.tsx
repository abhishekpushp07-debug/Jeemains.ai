// Subject page (Phase 4, pockets m–n): Class 11 / Class 12 tabs (remembers the last one), the chapter list with
// subtopic and card counts or "Soon", Biology grouped Botany / Zoology, and a Favourites button.
import { useLocalSearchParams, useRouter } from "expo-router";
import { memo, startTransition, useEffect, useMemo, useState } from "react";
import { LinearGradient } from "@/src/kit/Gradient";
import { Platform, Pressable, StyleSheet, View } from "react-native";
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
import { Chapter, loadCounts, loadSyllabus, peekCounts, peekSyllabus, subjectChapters, useMarks } from "@/src/witcards/data";
import { Loading, Page } from "@/src/witcards/Page";
import { SubjectArt } from "@/src/witcards/SubjectArt";
import { GlassError } from "@/src/kit/WaterKit";
import { FormulaRow } from "@/src/stories/FormulaRings";
import type { StorySubject } from "@/src/home/homeConfig";

type Cls = "Class 11" | "Class 12";
export default function SubjectPage() {
  const { subject, group } = useLocalSearchParams<{ subject: string; group?: string }>();
  const router = useRouter();
  const { exam } = usePrefs();
  const sid = isSubjectId(subject) ? subject : "physics";
  // iteration 93: Biology exists only in the NEET syllabus - a cold load must not paint the JEE syllabus (empty Class 11 grid)
  // while prefs are still settling, and a stale syllabus reply must never overwrite the current exam's
  const ex = sid === "biology" ? "NEET" : exam ?? "JEE";
  const name = SUBJECTS[sid].name;
  const [cls, setCls] = useState<Cls>("Class 11");
  // Phase 106 part 2: a subject opened again this session paints its chapters in the first frame (session copy)
  const [syl, setSyl] = useState<Awaited<ReturnType<typeof loadSyllabus>> | undefined>(() => peekSyllabus(ex));
  const [counts, setCounts] = useState<Record<string, number>>(() => peekCounts(ex) ?? {});
  const tabKey = `witcards.tab.${sid}`;

  useEffect(() => { void storage.getItem<string>(tabKey, "Class 11").then((v) => setCls(v === "Class 12" ? "Class 12" : "Class 11")); }, [tabKey]);
  const [tick, setTick] = useState(0); // Phase 109 (REQ-10902): Retry on the error card
  useEffect(() => {
    let live = true;
    setSyl(peekSyllabus(ex));
    void loadSyllabus(ex).then((v) => { if (live) setSyl(v); });
    void loadCounts(ex).then((c) => { if (live) setCounts(c ?? {}); });
    return () => { live = false; };
  }, [ex, tick]);
  // Pocket L1: Home's Botany / Zoology tiles open Biology focused on that group (?group=botany|zoology). Anything else,
  // or no group, keeps the whole subject exactly as before.
  const focus = sid === "biology" && (group === "botany" || group === "zoology") ? group : undefined;
  const all = useMemo(() => subjectChapters(syl ?? null, name, cls), [syl, name, cls]);
  const blocks = useMemo(() => {
    const only = focus ? all.filter((b) => b.group?.toLowerCase() === focus) : [];
    return only.length ? only : all;
  }, [all, focus]);
  // Pocket L2: Biology with no (or an unknown) group is a chooser step: Botany or Zoology, by their logos
  const choosing = sid === "biology" && !focus;
  const artId = sid === "biology" ? focus : sid; // the chooser has no logo (no Biology art anywhere in the UI)
  const title = choosing ? "Choose a subject" : focus === "botany" ? "Botany" : focus === "zoology" ? "Zoology" : name;
  const other = focus === "botany" ? "zoology" : "botany";
  const seenBy = useSeenByChapter(counts);
  const { fav_chapters } = useMarks();
  // Phase 27b (Q-201): a class switch mounts the first rows in the tap frame and the rest on the next frame, so the
  // glide never shares one long frame with the whole new list. Rows are memoised, so marks/counts only touch their row.
  const [limit, setLimit] = useState(FIRST_ROWS);
  useEffect(() => {
    const f = requestAnimationFrame(() => startTransition(() => setLimit(Infinity))); // Phase 106 part 2: in time slices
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
        <SheetButton testID={`subject-${sid}-back`} label="Back" icon="chevronLeft" onPress={() => (router.canGoBack() ? router.back() : router.replace(focus ? "/subject/biology" : "/home"))} />
        {artId ? <SubjectArt testID={`subject-${sid}-logo`} id={artId} width={48} height={48} radius={12}
          placeholder={<View style={[StyleSheet.absoluteFill, { backgroundColor: ink.soft, opacity: 0.14 }]} />} /> : null}
        <View style={{ flex: 1 }}>
          <T variant="eyebrow" style={{ color: ink.soft, letterSpacing: 1.6 }}>{`${ex} · WIT CARDS`}</T>
          <T testID={`subject-${sid}-title`} variant="title" accessibilityRole="header" style={{ color: ink.on }}>{title}</T>
          {focus ? (
            <PressScale testID="subject-switch-group" accessibilityRole="button" accessibilityLabel={`Switch to ${other === "botany" ? "Botany" : "Zoology"}`}
              onPress={() => router.replace(`/subject/biology?group=${other}`)} style={[styles.switch, { borderColor: ink.soft }]}>
              <Icon name="repeat" size={13} color={ink.on} />
              <T variant="caption" style={[styles.switchText, { color: ink.on }]}>{`Switch to ${other === "botany" ? "Botany" : "Zoology"}`}</T>
            </PressScale>
          ) : null}
        </View>
        <SheetButton testID="subject-favourites-button" icon="star" label="Favourites" onPress={() => router.push(`/favourites/${sid}`)} />
      </View>
      {/* Phase 104 (REQ-10401..10405): the subject's formula story rings, after first paint; none for the Biology chooser */}
      <FormulaRow exam={ex === "NEET" ? "NEET" : "JEE"} subject={choosing ? null : FORMULA_SUBJECT[artId ?? ""] ?? null} ink={ink} ready={syl !== undefined} />
      {/* Phase 59 (REQ-1244): the Important section: the cards saved with the balloon, opened in the same viewer */}
      <ImportantTab onPress={() => router.push(`/cards/important?subject=${sid}`)} />
      {choosing ? null : <WaterSwitch testID="subject-class-tabs" value={cls} onChange={pick} ids={["subject-tab-11", "subject-tab-12"]} />}
      {!choosing && syl && total.chapters ? ( // not while the exam / syllabus is still settling (no "0 chapters" flash)
        <View style={{ gap: 8 }}>
          <T testID="subject-totals" variant="caption" style={{ color: ink.soft }}>{`${total.chapters} chapters · ${total.cards} Wit Cards · ${total.seen} seen`}</T>
          <WaterBar testID="subject-progress" value={total.cards ? total.seen / total.cards : 0} />
        </View>
      ) : null}
    </WaterSheet>
  );

  return (
    <Page testID={`subject-${sid}`} title={title} head={sheet}>
      {choosing ? <GroupChooser onPick={(g) => router.push(`/subject/biology?group=${g}`)} /> : syl === undefined ? <Loading testID="subject-loading" /> : syl === null ? (
        <GlassError textTestID="subject-offline" text="Internet nahi mil raha. Net check karke Retry dabao." retry={{ label: "Retry", testID: "subject-retry", onPress: () => setTick((t) => t + 1) }} />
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
const FORMULA_SUBJECT: Record<string, StorySubject> = { physics: "Physics", chemistry: "Chemistry", mathematics: "Maths", botany: "Botany", zoology: "Zoology" };

/** Pocket L2: the Botany / Zoology step: two big square logo tiles side by side (the whole glass tile, the L1 fit). The
 *  still placeholder (icon + name) shows until a logo is in, and stays offline. */
function GroupChooser({ onPick }: { onPick: (g: "botany" | "zoology") => void }) {
  const { colors } = useTheme();
  return (
    <View testID="biology-chooser" style={styles.chooser}>
      {(["botany", "zoology"] as const).map((g) => (
        <View key={g} style={styles.choice}>
        <PressScale testID={`biology-choose-${g}`} accessibilityRole="button" accessibilityLabel={`${g === "botany" ? "Botany" : "Zoology"}. Open`}
          onPress={() => onPick(g)}>
          <GlassCard radius={22} style={styles.choiceCard}>
            <SubjectArt testID={`biology-choose-${g}-art`} id={g} radius={22}
              placeholder={<View style={[StyleSheet.absoluteFill, styles.choicePh]}>
                <Icon name={g === "botany" ? "leaf" : "paw"} size={28} color={colors.iconMuted} />
                <T variant="section">{g === "botany" ? "Botany" : "Zoology"}</T>
              </View>} />
          </GlassCard>
        </PressScale>
        </View>
      ))}
    </View>
  );
}

// Phase 62-UI (REQ-1289..1291): the Important tab in glossy blood red. A soft light ray lies on the first diagonal
// (top-left -> bottom-right) and swings on the tab's centre to the second (top-right -> bottom-left) and back, clipped to
// the rounded tab: 2.4 s each way, a short rest, eased, on the UI thread; still while Reduce Motion is on.
const RAY_MS = 2400, RAY_REST = 600, RAY_H = 18;
const RAY_FADE = ["rgba(255,255,255,0)", "rgba(255,255,255,0.08)", "rgba(255,255,255,0.34)", "rgba(255,255,255,0.08)", "rgba(255,255,255,0)"] as const;
// Phase 105 (pocket 5): on the web the sweep is a CSS keyframe loop (the compositor) instead of a JS clock rewriting the
// ray's transform every frame (it kept a 6x-throttled main thread busy on the subject screen and while leaving it). Same
// path: 2.4 s in-out cubic each way with the 0.6 s rests, sampled into keyframes.
const WEB_RAY = Platform.OS === "web";
// web: a plain View carries the CSS keyframes (Reanimated's Animated.View takes animation* props for its own CSS system)
const RayView = WEB_RAY ? View : Animated.View;
const rayCache = new Map<string, object>();
function rayKeyframes(tilt: number) {
  const key = tilt.toFixed(2);
  let v = rayCache.get(key);
  if (!v) {
    const cyc = 2 * (RAY_MS + RAY_REST), io = (u: number) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);
    const f: Record<string, object> = {};
    const put = (ms: number, p: number) => { f[`${((ms / cyc) * 100).toFixed(3)}%`] = { transform: `rotate(${tilt + (-2 * tilt) * p}deg)` }; };
    for (let j = 0; j <= 16; j++) { put((RAY_MS * j) / 16, io(j / 16)); put(RAY_MS + RAY_REST + (RAY_MS * j) / 16, 1 - io(j / 16)); }
    put(cyc, 0);
    v = StyleSheet.create({ k: { animationKeyframes: [f], animationDuration: `${cyc}ms`, animationTimingFunction: "linear", animationIterationCount: "infinite" } as object }).k;
    rayCache.set(key, v);
  }
  return v;
}
function ImportantTab({ onPress }: { onPress: () => void }) {
  const still = useReducedMotion();
  const [box, setBox] = useState({ w: 0, h: 0 });
  const p = useSharedValue(0);
  const tilt = box.w ? (Math.atan2(box.h, box.w) * 180) / Math.PI : 0; // the diagonal's angle (length x breadth)
  useEffect(() => {
    if (still || WEB_RAY) { cancelAnimation(p); p.set(0); return; } // web: CSS keyframes (rayKeyframes)
    const e = { duration: RAY_MS, easing: Easing.inOut(Easing.cubic) };
    p.set(withRepeat(withSequence(withTiming(1, e), withTiming(1, { duration: RAY_REST }), withTiming(0, e), withTiming(0, { duration: RAY_REST })), -1));
    return () => cancelAnimation(p);
  }, [still, p]);
  const ray = useAnimatedStyle(() => ({ transform: [{ rotate: `${interpolate(p.get(), [0, 1], [tilt, -tilt])}deg` }] }), [tilt]);
  const webRay = WEB_RAY && box.w ? (still ? { transform: [{ rotate: `${tilt}deg` }] } : rayKeyframes(tilt)) : null;
  const len = Math.hypot(box.w, box.h) + 24;
  return (
    <Pressable testID="subject-important-open" accessibilityRole="button" accessibilityLabel="Open Important cards" onPress={onPress}
      style={({ pressed }) => [styles.important, { opacity: pressed ? 0.88 : 1, transform: [{ scale: pressed ? 0.985 : 1 }] }]}>
      <View style={styles.importantClip} onLayout={(e) => { const { width: w, height: h } = e.nativeEvent.layout; setBox((b) => (b.w === w && b.h === h ? b : { w, h })); }}>
        <BloodGloss />
        {box.w ? <RayView testID="important-tab-ray" pointerEvents="none" style={[styles.ray, { width: len, left: (box.w - len) / 2, top: (box.h - RAY_H) / 2 }, webRay ?? ray]}>
          <LinearGradient colors={RAY_FADE} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        </RayView> : null}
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
  switch: { flexDirection: "row", alignItems: "center", alignSelf: "flex-start", gap: 5, marginTop: 6, minHeight: 28, paddingHorizontal: 10, borderRadius: 14, borderWidth: 1 },
  switchText: { fontSize: 12.5, lineHeight: 16 },
  chooser: { flexDirection: "row", gap: 12, marginTop: 8 },
  choice: { flex: 1 },
  choiceCard: { aspectRatio: 1, overflow: "hidden" },
  choicePh: { alignItems: "center", justifyContent: "center", gap: 8 },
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
