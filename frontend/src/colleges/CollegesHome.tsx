// Phase 32 (REQ-820/824): Colleges home. Search over the cached index, one clean filter row (Type ▾, State ▾, Exam ▾,
// Clear), the Mera Dream card, a "Top by NIRF" rail and the full virtualised list of every college.
// Pocket 2: magazine look — covers instead of grey boxes, photo cards, staggered motion2 entrances.
// Phase 39b (REQ-952/953): it follows the app's exam: NEET lists the medical colleges (medical type filters, NIRF Medical
// on the Top rail, no Exam filter); while that list is empty, the 36c empty art says they are on the way.
import { loadMedical } from "./medical/lazy";
import { LinearGradient } from "@/src/kit/Gradient";
import { router } from "expo-router";
import { memo, useCallback, useEffect, useMemo, useState } from "react";
import { FlatList, Platform, Pressable, ScrollView, StyleSheet, TextInput, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { GlassCard, PressScale, RoundButton, tapFeedback } from "@/src/glass/Glass";
import { LiquidMaterial } from "@/src/glass/liquid";
import { Icon } from "@/src/icons/Icon";
import { useMoves } from "@/src/kit/motion2";
import { Screen } from "@/src/layout/Screen";
import { fonts, radius, space, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { RingFrame } from "@/src/objects/StoryRing";
import { EmptyState, GlassError, GlassSheet, GlassSkeleton } from "@/src/kit/WaterKit";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { EXAM_LABEL, IndexRow, prefetchCollege, search, setBrowseList, streamOf, useDream, useIndex } from "./api";
import { Chip, COLLEGE_PHOTOS, Cover, Eyebrow, Rise, Tag } from "./parts";
import { afterPaint } from "@/src/kit/afterPaint";

const TYPES = ["IIT", "NIT", "IIIT", "GFTI", "State Govt", "Private", "Deemed", "BITS", "Central University", "Institute of National Importance"];
const MED_TYPES = ["AIIMS", "JIPMER", "Govt Medical", "Central University", "ESIC", "AFMC", "Deemed", "Private", "Institute of National Importance"];
const EXAMS = ["jee", "adv", "wb", "comedk", "bitsat"];
type Sheet = "type" | "state" | "exam" | null;
const slug = (s: string) => s.replace(/\s/g, "-").toLowerCase();
export const place = (c: { city: string; state: string }) => [c.city, c.state].filter(Boolean).join(" · ");

export function CollegesHome() {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  const med = streamOf(usePrefs().exam ?? "JEE") === "medical";
  const { rows, error, retry } = useIndex(med ? "medical" : "engineering");
  const [q, setQ] = useState("");
  const [type, setType] = useState<string | null>(null);
  const [exam, setExam] = useState<string | null>(null);
  const [state, setState] = useState<string | null>(null);
  const [sheet, setSheet] = useState<Sheet>(null);
  useEffect(() => { setType(null); setExam(null); }, [med]); // the other stream's type / exam filters do not apply
  // Phase 51 (Q-502): on web each route is its own chunk, so a first college open waited for the college route's chunk
  // before asking for the college (one more round trip). Fetch those two small route chunks once the list is idle.
  useEffect(() => {
    if (Platform.OS !== "web") return;
    const t = setTimeout(() => { void import("@/app/colleges/[id]"); void import("@/app/colleges/story/[id]"); }, 1200);
    return () => clearTimeout(t);
  }, []);
  // Phase 51 (iteration_68): the medical list is open, so the medical page parts will be needed: load their chunk now
  useEffect(() => { if (med) { const t = setTimeout(() => { void loadMedical(); }, 600); return () => clearTimeout(t); } }, [med]);
  const shown = useMemo(() => (rows ? search(rows, q, type, state, med ? null : exam) : []), [rows, q, type, state, exam, med]);
  setBrowseList(shown.map((c) => c.id)); // the end card's "next college" follows this list
  const states = useMemo(() => [...new Set((rows ?? []).map((r) => r.state).filter(Boolean))].sort(), [rows]);
  // Phase 42c (REQ-1028): the Top rail (colleges with our NIRF rank, as before) follows the 200-list's order; colleges
  // not in the list come after, by NIRF rank
  // Phase 53 (iteration_73): the medical rail also takes the list's live colleges without an NIRF rank (#51-75), in list order
  const top = useMemo(() => (rows ?? []).filter((r) => (typeof r.nirf === "number" || (med && !!r.list_pos && r.has_content)) && !(med && r.id.startsWith("test-")))
    .sort((a, b) => (a.list_pos ?? 1000 + Number(a.nirf)) - (b.list_pos ?? 1000 + Number(b.nirf))), [rows, med]);
  const filtered = !!(q || type || exam || state);
  const renderRow = useCallback(({ item, index }: { item: IndexRow; index: number }) => <Row c={item} i={index} />, []);
  const anyFilter = !!(type || exam || state);
  const options: { value: string | null; label: string }[] = sheet === "type" ? [{ value: null, label: "Sab types" }, ...(med ? MED_TYPES : TYPES).map((t) => ({ value: t, label: t }))]
    : sheet === "exam" ? [{ value: null, label: "Sab exams" }, ...EXAMS.map((e) => ({ value: e, label: EXAM_LABEL[e] }))]
      : [{ value: null, label: "Sab states" }, ...states.map((s) => ({ value: s, label: s }))];
  const current = sheet === "type" ? type : sheet === "exam" ? exam : state;
  const choose = (v: string | null) => { tapFeedback(); (sheet === "type" ? setType : sheet === "exam" ? setExam : setState)(v); setSheet(null); };

  const renderTop = useCallback(({ item }: { item: IndexRow }) => <TopCard c={item} />, []);
  const head = <View style={{ gap: space.xl, paddingBottom: space.md }}>
    {!filtered ? <Rise i={0}><DreamCard /></Rise> : null}
    {!filtered && top.length ? <Rise i={1} style={{ gap: space.md }}>
      <Eyebrow text={med ? "TOP NEET COLLEGES" : "TOP BY NIRF 2025"} />
      {/* Phase 102 part 2 (P1): the rail is virtualised - it held all ~99 NIRF cards at once, ~600 ms of work (and ~350
          layout reads) on every open at 6x CPU. Same cards, same order, same gap; the off-screen ones mount as you swipe. */}
      <FlatList testID="colleges-top-rail" horizontal data={top} keyExtractor={(c) => c.id} renderItem={renderTop} getItemLayout={topLayout}
        initialNumToRender={3} maxToRenderPerBatch={4} windowSize={5} showsHorizontalScrollIndicator={false}
        style={{ marginHorizontal: -space.lg }} contentContainerStyle={{ gap: space.md, paddingHorizontal: space.lg }} />
    </Rise> : null}
    <Rise i={2}><Eyebrow testID="colleges-count" text={rows ? `${filtered ? `${shown.length} / ` : ""}${med ? rows.filter((r) => r.has_content && !r.id.startsWith("test-")).length : rows.length} COLLEGES` : " "} /></Rise>
  </View>;

  return <Screen testID="colleges-screen">
    <View style={[styles.header, { paddingTop: insets.top + space.sm }]}>
      <View style={styles.titleRow}>
        <RoundButton icon="chevronLeft" testID="colleges-back" accessibilityLabel="Back" onPress={() => (router.canGoBack() ? router.back() : router.replace("/home"))} />
        <View style={{ flex: 1 }}>
          <T variant="eyebrow" tone="secondary" testID="colleges-stream">{med ? "NEET · MEDICAL" : "JEE · ENGINEERING"}</T>
          <T variant="display" testID="colleges-title" style={styles.title}>Colleges</T>
        </View>
      </View>
      <View style={[styles.search, { borderColor: colors.border }]}>
        <LiquidMaterial radius={radius.lg} shadow={false} fill={colors.glassTop} />
        <TextInput allowFontScaling={false} testID="colleges-search" value={q} onChangeText={setQ} placeholder="College, short name ya shehar" placeholderTextColor={colors.textSecondary}
          style={[styles.input, { color: colors.inputText ?? colors.text }]} autoCorrect={false} returnKeyType="search" clearButtonMode="while-editing" accessibilityLabel="College dhoondo" />
      </View>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} keyboardShouldPersistTaps="handled" style={styles.chips} contentContainerStyle={styles.chipRow} testID="colleges-filters">
        <Chip testID="colleges-filter-type" label={type ?? "Type"} caret on={!!type} onPress={() => setSheet("type")} />
        <Chip testID="colleges-filter-state" label={state ?? "State"} caret on={!!state} onPress={() => setSheet("state")} />
        {med ? null : <Chip testID="colleges-filter-exam" label={exam ? EXAM_LABEL[exam] : "Exam"} caret on={!!exam} onPress={() => setSheet("exam")} />}
        {anyFilter ? <Chip testID="colleges-filter-clear" label="Clear" icon="close" on={false} onPress={() => { setType(null); setState(null); setExam(null); }} /> : null}
      </ScrollView>
    </View>
    {/* Phase 36c: the glass error panel (same words, same Retry) and a glass skeleton of the list while it loads */}
    {error && !rows ? <View style={styles.state}><GlassError textTestID="colleges-error" text={error} retry={{ label: "Retry", testID: "colleges-retry", onPress: retry }} /></View> : null}
    {!rows && !error ? <View style={styles.state}><GlassSkeleton shape="colleges" testID="colleges-loading" /></View> : null}
    {rows ? <FlatList testID="colleges-list" data={shown} keyExtractor={(c) => c.id} renderItem={renderRow} ListHeaderComponent={head}
      initialNumToRender={4} maxToRenderPerBatch={LIST_BATCH} updateCellsBatchingPeriod={LIST_PERIOD} windowSize={LIST_WINDOW} scrollEventThrottle={16} removeClippedSubviews={Platform.OS !== "web"} keyboardShouldPersistTaps="handled" keyboardDismissMode="on-drag"
      contentContainerStyle={{ paddingHorizontal: space.lg, paddingTop: space.md, paddingBottom: insets.bottom + space.xl, gap: space.sm }}
      ListEmptyComponent={med && !rows.length ? <EmptyState kind="search" testID="colleges-medical-soon-art"><T tone="secondary" testID="colleges-medical-soon" style={{ textAlign: "center" }}>Medical colleges jald aa rahe hain</T></EmptyState>
        : <EmptyState kind="search" testID="colleges-empty-art"><T tone="secondary" testID="colleges-empty" style={{ textAlign: "center" }}>Koi college nahi mila. Naam chhota likho ya filter hatao.</T></EmptyState>} /> : null}
    {/* Phase 36c: the shared glass sheet */}
    <GlassSheet open={!!sheet} onClose={() => setSheet(null)} testID="colleges-sheet" scrimTestID="colleges-sheet-scrim">
        <T variant="title">{sheet === "type" ? "Type" : sheet === "exam" ? "Exam" : "State"}</T>
        <ScrollView style={{ maxHeight: 420 }}>
          {options.map((o) => <Pressable key={o.value ?? "all"} testID={`colleges-${sheet}-${slug(o.value ?? "all")}`} style={[styles.option, { borderBottomColor: colors.hairline }]} onPress={() => choose(o.value)}
            accessibilityRole="button" accessibilityState={{ selected: o.value === current }}>
            <T variant="body" style={{ flex: 1, fontFamily: o.value === current ? fonts.semibold : fonts.regular }}>{o.label}</T>
            {o.value === current ? <Icon name="check" size={16} color={colors.brandPrimary} /> : null}
          </Pressable>)}
        </ScrollView>
    </GlassSheet>
  </Screen>;
}

function DreamCard() {
  const { dream } = useDream();
  const { colors } = useTheme();
  const c = dream.college;
  if (!c) return <GlassCard testID="colleges-dream-empty" style={styles.dreamEmpty}>
    <LinearGradient colors={[colors.brandPrimary, "transparent"]} start={{ x: 1, y: 0 }} end={{ x: 0.2, y: 1 }} style={[StyleSheet.absoluteFill, { opacity: 0.16 }]} />
    <View style={[styles.medal, { borderColor: colors.rimBright, backgroundColor: colors.glassTop }]}><Icon name="target" size={22} color={colors.brandPrimary} /></View>
    <View style={{ gap: space.xs }}>
      <T variant="eyebrow" tone="secondary">MERA DREAM</T>
      <T variant="title">Apna Dream college chuno</T>
      <T variant="callout" tone="secondary">{"Kisi college ko kholo aur \u201cDream banao\u201d dabao. Wo yahan aur Home par dikhega."}</T>
    </View>
  </GlassCard>;
  return <PressScale testID="colleges-dream" onPress={() => afterPaint(() => router.push(`/colleges/${c.id}`))} style={styles.dream} accessibilityRole="button" accessibilityLabel={`Mera Dream: ${c.short}`}>
    {/* Phase 36b: the Dream card wears the one story ring as its frame */}
    <RingFrame testID="colleges-dream-ring" r={radius.xl} fill={colors.surface} slot={{ i: 0, n: 4 }} style={StyleSheet.absoluteFill} inner={styles.dreamInner}>
    {COLLEGE_PHOTOS ? <>
      <Cover c={c} size="full" mono={56} style={StyleSheet.absoluteFill} />
      <LinearGradient colors={["rgba(6,10,28,0.05)", "rgba(6,10,28,0.15)", "rgba(6,10,28,0.78)"]} style={StyleSheet.absoluteFill} />
    </> : null}
    {/* Phase 108: name first, on the ring's glass (no photo) */}
    <View style={styles.dreamText}>
      <View style={styles.dreamTag}><Icon name="target" size={12} color={COLLEGE_PHOTOS ? "#FFFFFF" : colors.brandPrimary} /><T variant="eyebrow" style={COLLEGE_PHOTOS ? styles.onPhoto : { color: colors.brandPrimary }}>MERA DREAM</T></View>
      <T style={[styles.dreamName, COLLEGE_PHOTOS ? styles.onPhoto : { color: colors.text }]} numberOfLines={2}>{c.short}</T>
      <T variant="callout" style={COLLEGE_PHOTOS ? styles.onPhotoSoft : { color: colors.textSecondary }}>{c.type} · {place(c)}</T>
    </View>
    <View style={[styles.open, !COLLEGE_PHOTOS && { backgroundColor: colors.glassTop, borderColor: colors.border, borderWidth: 1 }]}><T variant="label" style={COLLEGE_PHOTOS ? styles.onPhoto : { color: colors.text }}>Open</T><Icon name="chevronRight" size={14} color={COLLEGE_PHOTOS ? "#FFFFFF" : colors.text} /></View>
    </RingFrame>
  </PressScale>;
}

/** One list row, kept light for the 379-row fling: a plain Pressable (press = scale, or dim under Reduce Motion), memoised. */
const Row = memo(function Row({ c, i }: { c: IndexRow; i: number }) {
  const { colors } = useTheme();
  const moves = useMoves();
  const body = <Pressable testID={`colleges-row-${c.id}`} onPressIn={() => prefetchCollege(c.id)} onPress={() => { tapFeedback(); afterPaint(() => router.push(`/colleges/${c.id}`)); }} accessibilityRole="button"
    accessibilityLabel={`${c.short}, ${place(c)}`} style={({ pressed }) => [styles.row, { backgroundColor: colors.glassTop, borderColor: colors.border }, pressed && (moves ? styles.pressed : styles.dim)]}>
    {COLLEGE_PHOTOS ? <Cover c={c} style={styles.thumb} testID={`colleges-row-${c.id}-cover`} /> : null}
    <View style={{ flex: 1, gap: 4 }}>
      <T variant="headline" style={styles.rowName}>{c.short}</T>
      <T variant="caption" tone="secondary">{place(c)}</T>
      <View style={styles.tags}><Tag label={c.type} />{c.exams.map((e) => <Tag key={e} label={EXAM_LABEL[e] ?? e.toUpperCase()} />)}</View>
      {!c.has_content ? <T variant="caption" tone="tertiary">Poori jaankari jald aa rahi hai · cut offs ready</T> : null}
    </View>
  </Pressable>;
  return i < 4 ? <Rise i={i + 3}>{body}</Rise> : body; // only the first screenful enters; rows met while scrolling just appear
});

// Phase 105 (Q-10507): the web list rendered 8 rows per 30 ms batch inside 5 screens either side, so a fast fling outran it
// (1-3 blank flashes of ~233 ms per 8 flings at 4x CPU). With the main thread no longer busy at idle (LiquidOrb on CSS),
// the web window holds 10 screens either side and fills 10 rows per 16 ms batch. Native keeps its values (removeClippedSubviews).
// Measured: 3 → 2 flashes, longest still 233 ms, and Colleges scroll fell 40.9 → 37.3 fps at 4x: reverted to the old values
// (kept as named constants); the real fix is cell recycling (FlashList), see phase105/perf_after.md.
const LIST_WINDOW = 11, LIST_BATCH = 8, LIST_PERIOD = 30;
const TOP_W = 228; // styles.topCard width
// the tallest a card can be (photo 156 + gap 8 + a 2-line name 48 + 2 + one caption line 16): the eager rail stretched every
// card to its tallest one (230 on JEE and NEET, measured), the virtualised rail keeps that height whatever is on screen
const TOP_H = COLLEGE_PHOTOS ? 156 + space.sm + 2 * 24 + 2 + 16 : 112 + space.sm + 18; // Phase 109 (REQ-10911): no photo, no dead space under the card
const topLayout = (_: unknown, index: number) => ({ length: TOP_W, offset: space.lg + index * (TOP_W + space.md), index });
const TopCard = memo(function TopCard({ c }: { c: IndexRow }) {
  return <PressScale key={c.id} testID={`colleges-top-${c.id}`} onPressIn={() => prefetchCollege(c.id)} onPress={() => afterPaint(() => router.push(`/colleges/${c.id}`))} style={styles.topCard} accessibilityRole="button" accessibilityLabel={typeof c.nirf === "number" ? `${c.short}, NIRF ${c.nirf_year ?? ""} ${c.nirf}` : `${c.short}, list #${c.list_pos}`}>
          {COLLEGE_PHOTOS ? <View style={styles.topPhoto}>
            <Cover c={c} mono={36} style={StyleSheet.absoluteFill} />
            <LinearGradient colors={["rgba(6,10,28,0)", "rgba(6,10,28,0.55)"]} style={styles.topScrim} />
            <View style={styles.nirf} testID={`colleges-top-${c.id}-nirf`}><T variant="eyebrow" style={styles.onPhoto}>{typeof c.nirf === "number" ? (c.nirf_year ? `NIRF '${String(c.nirf_year).slice(2)}` : "NIRF") : "LIST"}</T><T style={styles.nirfNum}>#{String(typeof c.nirf === "number" ? c.nirf : c.list_pos)}</T></View>
          </View> : <TopFace c={c} />}
          <View style={styles.topText}>
            {COLLEGE_PHOTOS ? <T variant="headline" numberOfLines={2}>{c.short}</T> : null}
            <T variant="caption" tone="secondary" numberOfLines={1}>{place(c)}</T>
          </View>
        </PressScale>;
});

/** Phase 108: the Top card without a photo - a glass panel, rank up top, the name large at the bottom, the type chip */
function TopFace({ c }: { c: IndexRow }) {
  const { colors } = useTheme();
  return <View testID={`colleges-top-${c.id}-face`} style={[styles.topPhoto, styles.topFace, { backgroundColor: colors.glassTop, borderColor: colors.border }]}>
    <T style={[styles.topName, { color: colors.text }]} numberOfLines={2}>{c.short}</T>
    <View style={styles.topFaceRow}>
      <View testID={`colleges-top-${c.id}-nirf`} style={styles.topRank}><T variant="eyebrow" tone="secondary">{typeof c.nirf === "number" ? (c.nirf_year ? `NIRF '${String(c.nirf_year).slice(2)}` : "NIRF") : "LIST"}</T><T style={[styles.nirfNum, { color: colors.text }]}>#{String(typeof c.nirf === "number" ? c.nirf : c.list_pos)}</T></View>
      <Tag label={c.type} />
    </View>
  </View>;
}

const styles = StyleSheet.create({
  topFace: { height: 112, borderWidth: 1, padding: space.md, justifyContent: "space-between" },
  topFaceRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: space.sm },
  topRank: { flexDirection: "row", alignItems: "baseline", gap: 6 },
  topName: { fontFamily: fonts.bold, fontSize: 24, lineHeight: 28, letterSpacing: -0.6 },
  header: { paddingHorizontal: space.lg, gap: space.md },
  titleRow: { flexDirection: "row", alignItems: "center", gap: space.md },
  title: { fontFamily: fonts.bold, fontSize: 34, lineHeight: 41, letterSpacing: -1.1 }, // 36c: room for the face (no clipped glyphs)
  search: { height: 48, borderRadius: radius.lg, borderWidth: 1, flexDirection: "row", alignItems: "center", paddingHorizontal: space.md },
  input: { flex: 1, height: 46, fontFamily: fonts.medium, fontSize: 15, position: "relative" }, // web: above the glass layers (iteration_94)
  chips: { flexGrow: 0, marginHorizontal: -space.lg },
  chipRow: { gap: space.sm, paddingHorizontal: space.lg, alignItems: "center", height: 56 },
  center: { alignItems: "center", gap: space.md, padding: space.xl },
  state: { paddingHorizontal: space.lg, paddingTop: space.md },
  dreamEmpty: { padding: space.xl, gap: space.lg, overflow: "hidden" },
  medal: { width: 52, height: 52, borderRadius: 26, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  dream: { height: 220, borderRadius: radius.xl, overflow: "hidden", justifyContent: "flex-end" },
  dreamText: { padding: space.lg, gap: 4 },
  dreamInner: { justifyContent: "flex-end" },
  dreamTag: { flexDirection: "row", alignItems: "center", gap: 6 },
  dreamName: { fontFamily: fonts.bold, fontSize: 30, lineHeight: 34, letterSpacing: -0.9 },
  onPhoto: { color: "#FFFFFF" }, // on the photo scrim, white in both themes
  onPhotoSoft: { color: "rgba(255,255,255,0.86)" },
  open: { position: "absolute", top: space.md, right: space.md, paddingLeft: 14, paddingRight: 10, height: 32, borderRadius: radius.pill, flexDirection: "row", alignItems: "center", gap: 4,
    backgroundColor: "rgba(10,14,36,0.42)", borderWidth: StyleSheet.hairlineWidth, borderColor: "rgba(255,255,255,0.45)" }, // dark glass on the photo, both themes
  topCard: { width: 228, minHeight: TOP_H, gap: space.sm },
  topPhoto: { width: 228, height: 156, borderRadius: radius.xl, overflow: "hidden" },
  topScrim: { position: "absolute", left: 0, right: 0, bottom: 0, height: 70 },
  nirf: { position: "absolute", top: space.md, left: space.md, paddingHorizontal: 10, paddingVertical: 6, borderRadius: radius.md, flexDirection: "row", alignItems: "baseline", gap: 6,
    backgroundColor: "rgba(10,14,36,0.5)", borderWidth: StyleSheet.hairlineWidth, borderColor: "rgba(255,255,255,0.45)" },
  nirfNum: { fontFamily: fonts.semibold, fontSize: 18, lineHeight: 22, letterSpacing: -0.4, color: "#FFFFFF" },
  topText: { gap: 2, paddingHorizontal: 2 },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, padding: space.md, borderRadius: radius.lg, borderWidth: 1, minHeight: 96 },
  thumb: { width: 60, height: 60, borderRadius: radius.md },
  rowName: { fontSize: 15, lineHeight: 20, letterSpacing: -0.2 }, // never clamped: every name in full (3 lines at most at 340, but for 2 four-line names)
  tags: { flexDirection: "row", flexWrap: "wrap", gap: 6 },
  pressed: { transform: [{ scale: 0.98 }] },
  dim: { opacity: 0.75 },
  option: { minHeight: 48, flexDirection: "row", alignItems: "center", borderBottomWidth: StyleSheet.hairlineWidth },
});
