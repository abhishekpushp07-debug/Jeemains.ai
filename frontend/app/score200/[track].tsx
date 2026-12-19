// A track's own page (dark, the track's colours): the hero with its silk and mark, the note, the student's numbers, and
// the 24 mocks in order. Every mock shows what the website says for this student: Start (its page), Resume (the
// running attempt), its score (the result) or Coming soon. Nothing is decided here: papers, timing, marking and results
// are jeelive.ai's, as for every paper.
import React, { useCallback, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, View, useWindowDimensions } from "react-native";
import { useFocusEffect, useLocalSearchParams, useRouter } from "expo-router";
import { setStatusBarStyle } from "expo-status-bar";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { warmAttempt } from "@/src/api/paperOpening";
import { Glyph } from "@/src/components/Glyph";
import { ErrorBox, Press, Skeleton, T } from "@/src/components/ui";
import { ScreenMotion } from "@/src/motion";
import { useListFocus } from "@/src/useListFocus";
import { colors, space } from "@/src/theme";
import { MOCKS, MOCK_META, PER_PHASE, PHASES, TRACKS, isTrack } from "@/src/score200/tracks";
import { Mock, bestScore, doneCount, isSample, nextUp, useTrackMocks } from "@/src/score200/data";
import { MovingSilk } from "@/src/score200/art";
import { NoteTab } from "@/src/score200/NoteTab";
import { MockRow } from "@/src/score200/MockRow";
import { FreshCard } from "@/src/score200/FreshCard";
import { MAKERS } from "@/src/witcircle/shown";

const HERO = 292;
const pad = (n: number) => String(n).padStart(2, "0");

function Stat({ label, value, testID }: { label: string; value: string; testID: string }) {
  return <View style={styles.stat}>
    <T testID={testID} w="heavy" size={18} color={colors.custom_s2Ink} numberOfLines={1} adjustsFontSizeToFit>{value}</T>
    <T w="bold" size={9.5} color={colors.custom_s2Faint} style={styles.caps}>{label}</T>
  </View>;
}

export default function TrackScreen() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const width = useWindowDimensions().width;
  const { user } = useAuth();
  const { track: raw, look } = useLocalSearchParams<{ track?: string; look?: string }>();
  const id = isTrack(raw) ? raw : "wingfire";
  const track = TRACKS[id];
  const L = track.look;
  const sample = isSample(look);
  const res = useTrackMocks(id, isTrack(raw) ? user?.id || "" : "", sample); // an unknown track reads nothing
  useListFocus(res.revalidate);
  useFocusEffect(useCallback(() => { setStatusBarStyle("light"); return () => setStatusBarStyle("dark"); }, []));
  const [note, setNote] = useState("");
  const d = res.data;

  const open = (m: Omit<Mock, "n">) => {
    if (sample) { setNote("Preview: these are sample states. The real mocks open here when they are published."); return; }
    if (m.state === "start" && m.paper) router.push(`/set/${encodeURIComponent(m.paper)}` as any);
    else if (m.state === "resume" && m.attempt) { void warmAttempt(m.attempt); router.push(`/attempt/${encodeURIComponent(m.attempt)}` as any); }
    else if (m.state === "done" && m.attempt) router.push(`/result/${encodeURIComponent(m.attempt)}` as any);
  };
  const back = () => (router.canGoBack() ? router.back() : router.replace("/score200" as any));

  if (!isTrack(raw)) return <View testID="s200-track-missing" style={[styles.screen, { backgroundColor: colors.custom_blNight, paddingTop: insets.top + space.lg, paddingHorizontal: space.lg, gap: space.md }]}>
    <Press testID="s200-track-back" onPress={() => router.replace("/score200" as any)} accessibilityLabel="Back" style={styles.round}><Glyph name="chevron-left" size={22} color={colors.custom_s2Ink} stroke={1.8} /></Press>
    <T w="heavy" size={20} color={colors.custom_s2Ink}>This track is not here.</T>
  </View>;

  const best = d ? bestScore(d.mocks) : null;
  const next = d ? nextUp(d.mocks) : undefined;
  return <ScreenMotion>
    <View testID={`s200-track-${id}`} style={[styles.screen, { backgroundColor: L.night }]}>
      <ScrollView testID="s200-track-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingBottom: insets.bottom + space.xxl }}
        refreshControl={<RefreshControl testID="s200-track-refresh" tintColor={colors.custom_s2Ink} refreshing={res.refreshing} onRefresh={res.reload} />}>
        <LinearGradient testID="s200-hero" colors={[L.deep, L.night]} start={{ x: 1, y: 0 }} end={{ x: 0, y: 1 }} style={[styles.hero, { height: HERO + insets.top }]}>
          <MovingSilk w={width} h={HERO + insets.top} track={track} id={`hero-${id}`} />
          <Press testID="s200-track-back" onPress={back} accessibilityLabel="Back" style={[styles.round, { position: "absolute", top: insets.top + space.sm, left: space.lg }]}>
            <Glyph name="chevron-left" size={22} color={colors.custom_s2Ink} stroke={1.8} />
          </Press>
          <View style={styles.heroCopy}>
            <T w="bold" size={10.5} color={colors.custom_s2Muted} style={styles.caps}>SCORE 200 · JEE MAIN</T>
            <T testID="s200-track-title" w="regular" size={54} color={colors.custom_s2Ink} style={styles.title} numberOfLines={1} adjustsFontSizeToFit>{track.title}</T>
            <T testID="s200-track-tag" w="heavy" size={21} color={L.gold}>{track.tag}</T>
            <T size={13} w="semibold" color={colors.custom_s2Muted}>{`${MOCKS} mocks · ${MOCK_META} each · ${track.promise.toLowerCase()}`}</T>
          </View>
        </LinearGradient>

        <View style={styles.body}>
          <NoteTab track={track} />
          <View testID="s200-stats" style={styles.stats}>
            <Stat testID="s200-stat-done" label="DONE" value={d ? `${doneCount(d.mocks)}/${MOCKS}` : "—"} />
            <Stat testID="s200-stat-best" label="BEST" value={best ? `${best.score}/${best.max}` : "—"} />
            <Stat testID="s200-stat-target" label="TARGET" value={`${track.target}+`} />
          </View>
          <ErrorBox testID="s200-track-error" error={res.error} retry={res.reload} />
          {!d ? (res.error ? null : <View testID="s200-track-loading" style={styles.list}>{[0, 1, 2, 3].map(i => <Skeleton key={i} h={76} />)}</View>) : <>
            {!d.ready ? <View testID="s200-track-soon" style={styles.soon}>
              <View style={[styles.dot, { backgroundColor: L.gold }]} />
              <T size={13.5} w="semibold" color={colors.custom_s2Muted} style={{ flex: 1, lineHeight: 20 }}>{`The forge is hot. The mocks are being made by ${MAKERS}; each one opens here by itself the day it is published.`}</T>
            </View> : null}
            {d.fresh_open ? <FreshCard track={track} fresh={d.fresh} start={next?.n ?? 1} sample={sample} onOpen={open}
              onMade={paper => { res.revalidate(); router.push(`/set/${encodeURIComponent(paper)}` as any); }} /> : null}
            <T w="bold" size={11} color={colors.custom_s2Faint} style={styles.caps}>{`THE ${MOCKS} MOCKS · IN ORDER`}</T>
            <View testID="s200-mocks" style={styles.phases}>
              {PHASES.map((name, p) => <View key={name} testID={`s200-phase-${p + 1}`} style={styles.list}>
                <View style={styles.phaseHead}>
                  <T w="heavy" size={11} color={L.gold} style={styles.caps} numberOfLines={1}>{`PHASE ${p + 1} · ${name.toUpperCase()}`}</T>
                  <T w="bold" size={10.5} color={colors.custom_s2Faint}>{`${pad(p * PER_PHASE + 1)}–${pad((p + 1) * PER_PHASE)}`}</T>
                </View>
                {d.mocks.slice(p * PER_PHASE, (p + 1) * PER_PHASE).map(m => <MockRow key={m.n} testID={`s200-mock-${m.n}`} m={m} track={track} badge={pad(m.n)} label={`Mock ${m.n}`}
                  meta={MOCK_META} next={!!next && next.n === m.n} onPress={() => open(m)} />)}
              </View>)}
            </View>
          </>}
          <T testID="s200-track-rules" size={12} color={colors.custom_s2Faint} style={{ lineHeight: 18 }}>{"Every mock: Physics, Chemistry and Mathematics, 20 MCQs + 5 numericals each, 3 hours, marked by JEE Main's rules. Your answers stay saved when you leave."}</T>
        </View>
      </ScrollView>
      {/* Preview only: why a sample row does not open, where the student's thumb is. */}
      {note ? <Press testID="s200-track-note" onPress={() => setNote("")} accessibilityLabel={note} style={[styles.toast, { bottom: insets.bottom + space.lg, borderColor: L.line }]}>
        <T w="semibold" size={13} color={colors.custom_s2Ink} style={{ lineHeight: 19 }}>{note}</T>
      </Press> : null}
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1 },
  hero: { overflow: "hidden", justifyContent: "flex-end" },
  heroCopy: { paddingHorizontal: space.lg, paddingBottom: space.xl, gap: 2 },
  title: { letterSpacing: -1.6, lineHeight: 64 },
  caps: { letterSpacing: 2 },
  round: { width: 44, height: 44, borderRadius: 22, backgroundColor: colors.custom_s2Glass, borderWidth: 1, borderColor: colors.custom_s2GlassLine, alignItems: "center", justifyContent: "center" },
  body: { paddingHorizontal: space.lg, paddingTop: space.lg, gap: space.lg },
  stats: { flexDirection: "row", gap: 10 },
  stat: { flex: 1, minWidth: 0, gap: 2, paddingVertical: 12, paddingHorizontal: 12, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  soon: { flexDirection: "row", gap: 10, alignItems: "flex-start", padding: 14, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_s2GlassLine, backgroundColor: colors.custom_s2Glass },
  dot: { width: 8, height: 8, borderRadius: 4, marginTop: 6 },
  list: { gap: 10 },
  phases: { gap: space.xl },
  phaseHead: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 10, paddingHorizontal: 4 },
  toast: { position: "absolute", left: space.lg, right: space.lg, padding: 14, borderRadius: 16, borderWidth: 1, backgroundColor: colors.custom_blSteel },
});
