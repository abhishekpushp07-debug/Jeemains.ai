// "Aage ke AITS" (the owner's test account only; the website's /test-pass page): every All India day with what it
// offers. An upcoming day whose paper is ready opens as this account's private "TEST · …" copy, on the app's own paper
// page, timer, result and analysis. A pass the owner has taken off shows one plain line, never an error.
import React, { useCallback, useState } from "react";
import { RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useFocusEffect, useLocalSearchParams, useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useAuth } from "@/src/auth";
import { ErrorBox, Skeleton, T } from "@/src/components/ui";
import { DCard, Pill, ScreenHeader } from "@/src/components/design";
import { Glyph } from "@/src/components/Glyph";
import { colors, space } from "@/src/theme";
import { ApiError } from "@/src/api/client";
import { actionOf, dayDate, isSample, makeCopy, PASS_CLOSED, PassDay, STATE, useTestPass } from "@/src/testpass/data";

const pad = (n: number) => String(n).padStart(2, "0");

function DayRow({ d, last, busy, onMake, onOpen }: { d: PassDay; last: boolean; busy: boolean; onMake: (d: PassDay) => void; onOpen: (to: string) => void }) {
  const a = actionOf(d);
  return <View testID={`tp-day-${d.day}`} style={[styles.row, last && styles.lastRow]}>
    <View style={styles.num}><T w="heavy" size={13} color={colors.onSurface}>{pad(d.day)}</T></View>
    <View style={styles.main}>
      <T w="bold" size={14} color={colors.onSurface} numberOfLines={2}>{d.title}</T>
      <T size={12} color={colors.muted}>{dayDate(d.date)} · {STATE[d.state] || d.state}</T>
    </View>
    {a.kind === "make" ? <Pill testID={`tp-make-${d.day}`} size="sm" kind="brand" label={a.label} busy={busy} onPress={() => onMake(d)} />
      : a.to ? <Pill testID={`tp-${a.kind}-${d.day}`} size="sm" kind={a.kind === "start" ? "brand" : "outline"} label={a.label} onPress={() => onOpen(a.to!)} />
        : <View testID={`tp-${a.kind}-${d.day}`} style={styles.note}>
          {a.kind === "not_ready" ? <Glyph name="lock-outline" size={13} color={colors.muted} stroke={2} /> : null}
          <T size={12} color={colors.muted}>{a.label}</T>
        </View>}
  </View>;
}

export default function TestPassScreen() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const { look } = useLocalSearchParams<{ look?: string }>();
  const sample = isSample(look);
  const pass = useTestPass(user?.id, sample);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [closed, setClosed] = useState(false);
  // Back from the paper or its result: the day shows its new state.
  useFocusEffect(useCallback(() => { pass.revalidate(); }, [pass.revalidate])); // eslint-disable-line react-hooks/exhaustive-deps

  const open = (to: string) => { if (!sample) router.push(to as any); };
  async function make(d: PassDay) {
    if (busy) return;
    if (sample) { setError("Preview: the website makes the real TEST copy."); return; }
    setBusy(d.date);
    setError("");
    try {
      const sid = await makeCopy(d.date);
      pass.revalidate();
      router.push(`/set/${sid}` as any);
    } catch (e: any) {
      if (e instanceof ApiError && e.status === 404 && e.message === "Yeh page sirf owner ke test account ke liye hai.") setClosed(true);
      else setError(e?.message || "TEST copy nahi khul paayi. Dobara try karo.");
    } finally {
      setBusy("");
    }
  }

  const data = pass.data;
  const shut = closed || data?.open === false || (!user && !sample);
  return <View testID="tp-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
    <ScreenHeader testID="tp-header" title="Aage ke AITS" eyebrow="TEST · owner ka test account" eyebrowColor={colors.warning} backTestID="tp-back"
      onBack={() => (router.canGoBack() ? router.back() : router.replace("/(tabs)"))} />
    <ScrollView testID="tp-scroll" showsVerticalScrollIndicator={false} contentContainerStyle={[styles.body, { paddingBottom: insets.bottom + space.xxl }]}
      refreshControl={<RefreshControl refreshing={pass.refreshing} onRefresh={() => { setClosed(false); pass.reload(); }} />}>
      {shut ? <DCard testID="tp-closed" style={{ gap: space.sm }}>
        <T w="heavy" size={16} color={colors.onSurface}>{PASS_CLOSED}</T>
        <T size={13} color={colors.muted}>Bani hui TEST copies ke attempt record mein rehte hain. Asli AITS din series page par khulte hain.</T>
        <Pill testID="tp-closed-series" size="sm" kind="outline" label="All India series" iconRight="arrow-right" onPress={() => router.replace("/live" as any)} />
      </DCard>
        : !data ? (pass.error ? <ErrorBox testID="tp-error" error={pass.error} retry={pass.reload} /> : <><Skeleton h={90} /><Skeleton h={260} /></>)
          : <>
            <DCard testID="tp-lead" style={{ gap: 6 }}>
              <T w="heavy" size={15} color={colors.onSurface}>{data.series}</T>
              <T size={13} color={colors.muted} style={{ lineHeight: 19 }}>Aane wale AITS din ka TEST copy, sirf is account ke liye. Asli din, rank aur leaderboard par koi asar nahi.</T>
            </DCard>
            {error ? <ErrorBox testID="tp-inline-error" error={error} /> : null}
            <DCard testID="tp-days" style={styles.list}>
              {data.days.length ? data.days.map((d, i) => <DayRow key={d.date} d={d} last={i === data.days.length - 1} busy={busy === d.date} onMake={make} onOpen={open} />)
                : <T size={13} color={colors.muted}>Series mein abhi koi din nahi hai.</T>}
            </DCard>
          </>}
    </ScrollView>
  </View>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  body: { padding: space.lg, paddingTop: space.sm, gap: space.lg },
  list: { gap: 0, paddingVertical: 4 },
  row: { flexDirection: "row", alignItems: "center", gap: space.md, minHeight: 64, paddingVertical: 10, borderBottomWidth: StyleSheet.hairlineWidth, borderBottomColor: colors.custom_cardLine },
  lastRow: { borderBottomWidth: 0 },
  num: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_cardRaised, borderWidth: 1, borderColor: colors.custom_cardLine },
  main: { flex: 1, minWidth: 0, gap: 2 },
  note: { flexDirection: "row", alignItems: "center", gap: 4, maxWidth: 120 },
});
