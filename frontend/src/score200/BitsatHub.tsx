// BITSAT's own page (/exam/bitsat), in its Score 200 card's colours (the owner, 2 Dec 2026): dark navy like WingFire's
// and Bloodline's pages, the Bijli Core striking in the hero, BITSAT's numbers, then the website's sections and
// "Results & history" as dark glass rows. The boxes, their order and where they open are every hub's
// (src/components/ExamHub.tsx hubItems); only the look is BITSAT's. The test ids are the hub's, so nothing that
// reads the hub has to change.
import React, { useCallback, useEffect } from "react";
import { RefreshControl, ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { setStatusBarStyle } from "expo-status-bar";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import Svg, { Circle, Defs, LinearGradient as SvgGradient, Path, Stop } from "react-native-svg";
import { useAuth } from "@/src/auth";
import { warmExamCatalogue } from "@/src/api/catalogueWarm";
import { cachedExamName, useExam } from "@/src/api/examCatalog";
import { HubItem, hubItems } from "@/src/components/ExamHub";
import { Glyph } from "@/src/components/Glyph";
import { ErrorBox, Press, Skeleton, T } from "@/src/components/ui";
import { ScreenMotion } from "@/src/motion";
import { useListFocus } from "@/src/useListFocus";
import { colors, space } from "@/src/theme";
import { StrikeMark } from "./BitsatCard";

const SLUG = "bitsat";
// Tall enough that the standing arrow's tail stays above the words at the hero's foot.
const HERO = 316;

/** The hero's art behind the mark: faint energy rings round the core, and the cyan silk fold across the lower right. */
function Field({ w, h, cx, cy }: { w: number; h: number; cx: number; cy: number }) {
  return <Svg width={w} height={h} style={StyleSheet.absoluteFill} pointerEvents="none">
    <Defs><SvgGradient id="btHubFold" x1="0" y1="1" x2="1" y2="0">
      <Stop offset="0" stopColor={colors.custom_btMid} stopOpacity={0} /><Stop offset="0.55" stopColor={colors.custom_btBright} stopOpacity={0.6} />
      <Stop offset="1" stopColor={colors.custom_btAccent} stopOpacity={0.8} />
    </SvgGradient></Defs>
    {[66, 100, 138].map((r, i) => <Circle key={r} cx={cx} cy={cy} r={r} fill="none" stroke={colors.custom_btBright} strokeOpacity={0.24 - i * 0.07} strokeWidth={1} />)}
    <Path d={`M ${w * 0.3} ${h} C ${w * 0.52} ${h * 0.62} ${w * 0.72} ${h * 1.04} ${w} ${h * 0.5} L ${w} ${h} Z`} fill="url(#btHubFold)" opacity={0.42} />
    <Path d={`M ${w * 0.56} ${h} C ${w * 0.7} ${h * 0.82} ${w * 0.84} ${h * 0.94} ${w} ${h * 0.76} L ${w} ${h} Z`} fill={colors.custom_btDeep} opacity={0.6} />
  </Svg>;
}

function Stat({ label, value, testID }: { label: string; value: string; testID: string }) {
  return <View style={styles.stat}>
    <T testID={testID} w="heavy" size={18} color={colors.custom_s2Ink} numberOfLines={1} adjustsFontSizeToFit>{value}</T>
    <T w="bold" size={9.5} color={colors.custom_s2Faint} style={styles.caps}>{label}</T>
  </View>;
}

/** A box as a dark glass row: its icon on a cyan badge, its name and line, how many tests it has, and the way in.
 *  `first` = the first practice box, lit like the next mock on a track's page. */
function Row({ item, first, onPress }: { item: HubItem; first?: boolean; onPress: () => void }) {
  return <Press testID={`exam-destination-${item.id}`} onPress={onPress} accessibilityLabel={`${item.title}${item.count ? `, ${item.count} tests` : ""}`} scaleTo={0.985}
    style={[styles.row, first && styles.rowFirst]}>
    <LinearGradient colors={[colors.custom_btBright, colors.custom_btDeep]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.badge}>
      <Glyph name={item.icon} size={22} color={colors.custom_s2Ink} stroke={1.6} />
    </LinearGradient>
    <View style={styles.copy}>
      <T testID={`exam-${item.id}-title`} w="bold" size={16} color={colors.custom_s2Ink} numberOfLines={2}>{item.title}</T>
      <T testID={`exam-${item.id}-description`} size={12.5} color={colors.custom_s2Faint} numberOfLines={2}>{item.body}</T>
    </View>
    <View style={styles.right}>
      {item.count ? <T testID={`exam-${item.id}-count`} w="bold" size={10} color={colors.custom_btAccent} style={styles.caps}>{item.count} TESTS</T> : null}
      <Glyph name="chevron-right" size={18} color={colors.custom_btAccent} stroke={1.9} />
    </View>
  </Press>;
}

export function BitsatHub() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const width = useWindowDimensions().width;
  const { user } = useAuth();
  const { exam, sections, error, loading, refreshing, reload, revalidate } = useExam(SLUG);
  useListFocus(revalidate);
  useEffect(() => { if (user?.id) warmExamCatalogue(user.id, SLUG); }, [user?.id]);
  useFocusEffect(useCallback(() => { setStatusBarStyle("light"); return () => setStatusBarStyle("dark"); }, []));
  const { practice, progress } = hubItems(SLUG, exam, sections);
  const name = exam?.name || cachedExamName(user?.id, SLUG) || "BITSAT";
  const tests = sections.reduce((n, s) => n + (s.live_count || 0), 0);
  const subjects = exam?.subjects?.length || 0;
  const go = (to: string) => router.push(to as any);
  const back = () => (router.canGoBack() ? router.back() : router.replace("/" as any));
  const h = HERO + insets.top, cx = width - 72, cy = insets.top + 72;
  return <ScreenMotion>
    <View testID={`exam-hub-${SLUG}`} style={styles.screen}>
      <ScrollView testID="bitsat-hub-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingBottom: insets.bottom + space.xxl }}
        refreshControl={<RefreshControl testID="exam-hub-refresh" tintColor={colors.custom_s2Ink} refreshing={refreshing} onRefresh={reload} />}>
        <LinearGradient testID={`exam-hub-theme-${SLUG}`} colors={[colors.custom_btDeep, colors.custom_btNight]} start={{ x: 1, y: 0 }} end={{ x: 0, y: 1 }} style={[styles.hero, { height: h }]}>
          <Field w={width} h={h} cx={cx} cy={cy} />
          <View pointerEvents="none" style={StyleSheet.absoluteFill}><StrikeMark cx={cx} cy={cy} id="bitsat-hub" /></View>
          <Press testID={`exam-hub-back-${SLUG}`} onPress={back} accessibilityLabel="Back" style={[styles.round, { position: "absolute", top: insets.top + space.sm, left: space.lg }]}>
            <Glyph name="chevron-left" size={22} color={colors.custom_s2Ink} stroke={1.8} />
          </Press>
          <View testID={`exam-hub-heading-${SLUG}`} style={styles.heroCopy}>
            <T w="bold" size={10.5} color={colors.custom_s2Muted} style={styles.caps}>{name.toUpperCase()} · ALL-IN-ONE</T>
            <T testID="exam-hub-title" w="regular" size={54} color={colors.custom_s2Ink} style={styles.title} numberOfLines={1} adjustsFontSizeToFit>{name}.</T>
            <T testID="exam-hub-tag" w="heavy" size={21} color={colors.custom_btAccent}>Beyond JEE</T>
            <T testID="exam-hub-description" size={13} w="semibold" color={colors.custom_s2Muted} numberOfLines={2}>Full syllabus test series / PYQs / Chapter-wise</T>
          </View>
        </LinearGradient>

        <View style={styles.body}>
          {exam ? <View testID="bitsat-hub-stats" style={styles.stats}>
            <Stat testID="bitsat-hub-stat-tests" label="TESTS" value={tests ? String(tests) : "—"} />
            <Stat testID="bitsat-hub-stat-subjects" label="SUBJECTS" value={subjects ? String(subjects) : "—"} />
            <Stat testID="bitsat-hub-stat-sections" label={practice.length === 1 ? "SECTION" : "SECTIONS"} value={String(practice.length)} />
          </View> : null}
          <ErrorBox testID="exam-hub-error" error={error} retry={reload} />
          {!exam ? (loading ? <View testID="bitsat-hub-loading" style={styles.list}>{[0, 1, 2].map(i => <Skeleton key={i} h={84} />)}</View>
            : <View testID="bitsat-hub-missing" style={styles.box}>
              <T w="bold" size={15} color={colors.custom_s2Ink}>This exam is not available right now.</T>
              <T size={13} color={colors.custom_s2Muted} style={{ lineHeight: 19 }}>It may have been hidden on the website. Check Home for the current exams.</T>
            </View>) : <>
            <T w="bold" size={11} color={colors.custom_s2Faint} style={styles.caps}>PRACTICE</T>
            <View testID="exam-sections" style={styles.list}>
              {practice.map((item, i) => <Row key={item.id} item={item} first={i === 0} onPress={() => go(item.to)} />)}
              {practice.length ? null : <View testID="exam-sections-empty" style={styles.box}>
                <T w="bold" size={15} color={colors.custom_s2Ink}>No papers here yet.</T>
                <T size={13} color={colors.custom_s2Muted} style={{ lineHeight: 19 }}>Sections appear here as soon as they are published on the website.</T>
              </View>}
            </View>
            <T w="bold" size={11} color={colors.custom_s2Faint} style={styles.caps}>YOUR PROGRESS</T>
            <View style={styles.list}><Row item={progress} onPress={() => go(progress.to)} /></View>
          </>}
          <T testID="exam-hub-rules-note" size={12} color={colors.custom_s2Faint} style={{ lineHeight: 18 }}>Each paper follows its own timing and marking rules. Your progress stays saved when you leave.</T>
        </View>
      </ScrollView>
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.custom_btNight },
  hero: { overflow: "hidden", justifyContent: "flex-end" },
  heroCopy: { paddingHorizontal: space.lg, paddingBottom: space.xl, gap: 2 },
  title: { letterSpacing: -1.6, lineHeight: 64 },
  caps: { letterSpacing: 2 },
  round: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine, alignItems: "center", justifyContent: "center" },
  body: { paddingHorizontal: space.lg, paddingTop: space.lg, gap: space.lg },
  stats: { flexDirection: "row", gap: 10 },
  stat: { flex: 1, minWidth: 0, gap: 2, paddingVertical: 12, paddingHorizontal: 12, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  list: { gap: 10 },
  row: { flexDirection: "row", alignItems: "center", gap: 14, minHeight: 84, paddingHorizontal: 14, paddingVertical: 14, borderRadius: 18, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  rowFirst: { borderColor: colors.custom_btLine, backgroundColor: colors.custom_s2GlassLine },
  badge: { width: 46, height: 46, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  copy: { flex: 1, minWidth: 0, gap: 2 },
  right: { alignItems: "flex-end", gap: 4 },
  box: { gap: 6, padding: 16, borderRadius: 18, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
});
