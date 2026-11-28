// JEE Main · 2027 Jan Attempt (from 1 March the Apr Attempt): every shift of the session, day by day, each with its own
// paper as it arrives (memory based first, NTA official later). A paper opens as every paper does: its page, the get-ready,
// the timer, the result. Signed-in students only. Everything shown is told by our server (backend/shift_papers.py).
import React, { useCallback, useMemo, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { useCached } from "@/src/useCached";
import { useListFocus } from "@/src/useListFocus";
import { warmAttempt } from "@/src/api/paperOpening";
import { ErrorBox, Notice, Skeleton, T } from "@/src/components/ui";
import { ScreenHeader } from "@/src/components/design";
import { ScreenMotion } from "@/src/motion";
import { PillRow } from "@/src/misfire/parts";
import { colors, space } from "@/src/theme";
import { Shift, ShiftSession, getSession } from "@/src/shift/api";
import { ShiftCard } from "@/src/shift/ShiftCard";
import { Countdown, DayHead } from "@/src/shift/parts";

export default function ShiftScreen() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const uid = user?.id || "";
  const [pick, setPick] = useState("");
  const load = useMemo(() => getSession(uid, pick), [uid, pick]);
  const res = useCached<ShiftSession>(uid ? `u.${uid}.shift.${pick || "now"}` : null, load);
  useListFocus(res.revalidate);
  const d = res.data;
  const shifts = d ? d.days.reduce((n, day) => n + day.shifts.length, 0) : 0;
  // The countdown's end, seen while the screen is open: the hero shows the server's line, and the session is read again.
  const [endedFor, setEndedFor] = useState(0);
  const { revalidate } = res;
  const onEnd = useCallback((to: number) => { setEndedFor(to); revalidate(); }, [revalidate]);
  const before = d ? endedFor !== d.starts_at && Date.now() / 1000 < d.starts_at : false;
  const unknown = !!d && !d.mine_ok && d.ready > 0;

  const open = (s: Shift) => router.push(`/set/${encodeURIComponent(s.paper!.set_id)}` as any);
  const resume = (s: Shift) => { void warmAttempt(s.mine!.attempt_id); router.push(`/attempt/${encodeURIComponent(s.mine!.attempt_id)}` as any); };
  const result = (s: Shift) => router.push(`/result/${encodeURIComponent(s.mine!.result_id)}` as any);
  const matched = (s: Shift) => router.push(`/matched/${s.id}` as any);

  return <ScreenMotion>
    <View testID="shift-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="shift-header" title={d?.name || ""} eyebrow={d?.chip || undefined} backTestID="shift-back"
        onBack={() => (router.canGoBack() ? router.back() : router.replace("/(tabs)"))} />
      <ScrollView testID="shift-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + space.xxl }]}
        refreshControl={<RefreshControl testID="shift-refresh" refreshing={res.refreshing} onRefresh={res.reload} />}>
        <ErrorBox testID="shift-error" error={res.error} retry={res.reload} />
        {!d ? (res.error ? null : <View testID="shift-loading" style={styles.gap}><Skeleton h={190} /><Skeleton h={120} /><Skeleton h={120} /></View>) : <>
          <LinearGradient testID="shift-hero" colors={[colors.custom_card, colors.custom_goldSoft]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={styles.hero}>
            {d.chip ? <View style={styles.chip}><T testID="shift-chip" w="heavy" size={10} color={colors.brandText} style={styles.caps}>{d.chip}</T></View> : null}
            <T testID="shift-title" w="heavy" size={24} color={colors.custom_royalMaroon}>{d.title}</T>
            {before ? <>
              <T testID="shift-countdown-label" size={12.5} w="semibold" color={colors.custom_softText}>Pehla shift shuru hone mein</T>
              <Countdown to={d.starts_at} testID="shift-countdown" onEnd={onEnd} />
            </> : <T testID="shift-line" size={14} w="bold" color={colors.custom_softText}>{d.line}</T>}
            <T testID="shift-summary" size={11} w="bold" color={colors.custom_eyebrow} style={styles.caps}>{`${d.days.length} DIN · ${shifts} SHIFTS`}</T>
          </LinearGradient>
          {d.notice ? <Notice testID="shift-notice" tone="info" icon="information-outline">{d.notice}</Notice> : null}
          {d.pills.length ? <PillRow prefix="shift-session" value={d.id} onChange={setPick} items={d.pills.map(p => ({ key: p.id, label: p.name }))} /> : null}
          {unknown ? <T testID="shift-mine-unknown" size={12} color={colors.custom_eyebrow}>Tumhare attempts abhi nahi dikh paaye. Paper khologe toh wahan sahi status milega.</T> : null}
          {d.days.map(day => <View key={day.day} testID={`shift-day-${day.day}`} style={[styles.day, day.today && styles.today]}>
            <DayHead day={day.day} label={day.label} weekday={day.weekday} today={day.today} />
            <View style={[styles.rail, day.today && styles.railToday]}>
              {day.shifts.map(s => <ShiftCard key={s.id} s={s} rankChip={d.rank_chip} onOpen={open} onResume={resume} onResult={result} onMatched={matched} />)}
            </View>
          </View>)}
        </>}
      </ScrollView>
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  body: { paddingHorizontal: space.lg, gap: space.lg },
  gap: { gap: space.md },
  hero: { gap: space.md, padding: 18, borderRadius: 24, borderWidth: 1, borderColor: colors.custom_cardLineStrong },
  chip: { alignSelf: "flex-start", paddingHorizontal: 10, height: 22, borderRadius: 11, justifyContent: "center", backgroundColor: colors.brandTertiary },
  caps: { letterSpacing: 1.4 },
  day: { gap: space.sm },
  today: { marginHorizontal: -space.sm, padding: space.sm, borderRadius: 22, backgroundColor: colors.brandTertiary },
  rail: { marginLeft: 5, paddingLeft: 14, borderLeftWidth: 2, borderLeftColor: colors.custom_cardLine, gap: space.sm },
  railToday: { borderLeftColor: colors.brandPrimary },
});
