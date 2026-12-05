// "Mere High chance mocks" (website pack v7 §3, door my-mocks): every High chance mock of this student, newest first,
// made on the website or in the app, each with its number and way and Start / Resume / Result; above them made, taken
// and best, and how much of the High chance list has come in his mocks. Only while chapter-wise is open for him.
import React, { useCallback, useState } from "react";
import { FlatList, RefreshControl, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import { useAuth } from "@/src/auth";
import { Empty, ErrorBox, IconName, Notice, Skeleton, T } from "@/src/components/ui";
import { Pill, ScreenHeader } from "@/src/components/design";
import { ScreenMotion } from "@/src/motion";
import { useListFocus } from "@/src/useListFocus";
import { colors, space } from "@/src/theme";
import { timeLabel } from "@/src/choice/api";
import { MyMock, myMocksPage, useCoverage, useCwOpen, useMyMocks } from "@/src/highchance/cw/api";
import { CoverageCard } from "@/src/highchance/cw/parts";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const dateOf = (t: number) => { if (!t) return ""; const d = new Date(t * 1000); return `${d.getDate()} ${MONTHS[d.getMonth()]}`; };
const GO: Record<MyMock["state"], [string, IconName]> = { start: ["Start", "play"], resume: ["Resume", "play-circle-outline"], result: ["Result", "chart-box-outline"] };

function MockCard({ m, onGo }: { m: MyMock; onGo: () => void }) {
  const id = `hc-mine-${m.number}`;
  const [label, icon] = GO[m.state];
  const facts = [`${m.questions} sawaal`, m.minutes ? timeLabel(m.minutes) : "", m.maximum ? `${m.maximum} marks` : "", m.chapters ? `${m.chapters} chapters` : ""].filter(Boolean).join(" · ");
  return <View testID={id} style={styles.card}>
    <View style={styles.row}>
      <View style={styles.number}><T testID={`${id}-number`} w="heavy" size={12} color={colors.custom_hcBlood}>#{m.number}</T></View>
      <View style={styles.kind}><T testID={`${id}-kind`} w="heavy" size={10.5} color={colors.custom_softText} style={styles.caps}>{m.kind.toUpperCase()}</T></View>
      <View style={styles.grow} />
      <T size={12} color={colors.muted}>{dateOf(m.created_at)}</T>
    </View>
    <T testID={`${id}-title`} w="bold" size={14.5} numberOfLines={2}>{m.title}</T>
    <T size={12.5} color={colors.custom_softText}>{facts}</T>
    {m.score !== null ? <T testID={`${id}-score`} w="semibold" size={12.5}>Score {m.score}{m.maximum ? ` / ${m.maximum}` : ""}{m.best !== null ? ` · Best ${m.best}` : ""} · {m.tries} baar</T>
      : m.state === "resume" ? <T testID={`${id}-score`} size={12.5} color={colors.custom_softText}>Chal raha hai: wahin se aage karo.</T> : null}
    <Pill testID={`${id}-go`} kind={m.state === "result" ? "outline" : "brand"} icon={icon} label={label} accessibilityLabel={`Mock ${m.number}: ${label}`} onPress={onGo} />
  </View>;
}

export default function HcMine() {
  const insets = useSafeAreaInsets();
  const router = useRouter();
  const { user } = useAuth();
  const uid = user?.id || "";
  const gate = useCwOpen(uid);
  const first = useMyMocks(uid, gate.open, 1);
  const cov = useCoverage(uid, gate.open);
  const [extra, setExtra] = useState<{ items: MyMock[]; page: number }>({ items: [], page: 1 });
  const [moreBusy, setMoreBusy] = useState(false);
  const [moreError, setMoreError] = useState("");
  const again = first.revalidate, covAgain = cov.revalidate;
  useListFocus(useCallback(() => { again(); covAgain(); setExtra({ items: [], page: 1 }); }, [again, covAgain])); // back from a mock: fresh states
  const data = first.data;
  const seen = new Set<string>();
  const items = [...(data?.items || []), ...extra.items].filter(m => !seen.has(m.paper_id) && !!seen.add(m.paper_id));
  const pages = data?.pages || 1;
  const loadMore = async () => {
    if (moreBusy) return;
    setMoreBusy(true); setMoreError("");
    try {
      const next = await myMocksPage(extra.page + 1);
      if (next) setExtra(x => ({ items: [...x.items, ...next.items], page: x.page + 1 }));
    } catch (e: any) { setMoreError(e?.message || "Aur mocks load nahi ho paaye. Dobara try karo."); }
    setMoreBusy(false);
  };
  const go = (m: MyMock) => {
    if (m.state === "start" || !m.attempt) router.push(`/set/${m.paper_id}`);
    else router.push(`/${m.state === "resume" ? "attempt" : "result"}/${m.attempt.id}` as any);
  };
  const back = () => (router.canGoBack() ? router.back() : router.replace("/exam/jee-main"));
  const closed = gate.known && !gate.open;

  return <ScreenMotion>
    <View testID="hc-mine-screen" style={[styles.screen, { paddingTop: insets.top + space.sm }]}>
      <ScreenHeader testID="hc-mine-header" title="Mere High chance mocks" eyebrow="JEE Main · High chance" backTestID="hc-mine-back" onBack={back} />
      <FlatList testID="hc-mine-list" data={gate.open ? items : []} keyExtractor={m => m.paper_id} renderItem={({ item }) => <MockCard m={item} onGo={() => go(item)} />}
        refreshControl={<RefreshControl testID="hc-mine-refresh" refreshing={first.refreshing} onRefresh={() => { first.reload(); cov.reload(); setExtra({ items: [], page: 1 }); }} />}
        initialNumToRender={6} showsVerticalScrollIndicator={false} contentContainerStyle={{ paddingHorizontal: space.lg, paddingBottom: insets.bottom + space.xxl, gap: space.md }}
        ListHeaderComponent={<View style={styles.top}>
          {closed ? <Empty testID="hc-mine-closed" icon="history" title="Aapke High chance results My Tests mein hain"
            action={<Pill testID="hc-mine-closed-go" kind="brand" label="My Tests kholo" onPress={() => router.replace({ pathname: "/(tabs)/tests", params: { tab: "completed", kind: "high_chance", at: String(Date.now()) } })} />} /> : null}
          <ErrorBox testID="hc-mine-error" error={first.error} retry={first.reload} />
          {!closed && !data && !first.error ? <View style={styles.top}><Skeleton h={80} /><Skeleton h={140} /><Skeleton h={140} /></View> : null}
          {data ? <View testID="hc-mine-counts" style={styles.counts}>
            <View style={styles.tile}><T testID="hc-mine-made" w="heavy" size={22}>{data.made}</T><T size={11.5} color={colors.muted}>bane</T></View>
            <View style={styles.tile}><T testID="hc-mine-taken" w="heavy" size={22}>{data.taken}</T><T size={11.5} color={colors.muted}>diye</T></View>
            <View style={[styles.tile, styles.wide]}>
              <T testID="hc-mine-best" w="heavy" size={data.best ? 18 : 22} numberOfLines={1}>{data.best ? `${data.best.score} / ${data.best.maximum}` : "—"}</T>
              <T size={11.5} color={colors.muted} numberOfLines={1}>{data.best ? `best · #${data.best.number} · ${data.best.percent}%` : "best"}</T>
            </View>
          </View> : null}
          {cov.data && gate.open ? <CoverageCard testID="hc-mine-coverage" coverage={cov.data} /> : null}
          {data && !items.length ? <Empty testID="hc-mine-empty" icon="bullseye-arrow" title="Abhi koi High chance mock nahi" body="JEE Main par High chance ya Chapter-wise se pehla mock banao."
            action={<Pill testID="hc-mine-empty-go" kind="outline" label="JEE Main par wapas" onPress={back} />} /> : null}
        </View>}
        ListFooterComponent={gate.open && data && extra.page < pages ? <View style={styles.top}>
          {moreError ? <Notice testID="hc-mine-more-error" tone="error">{moreError}</Notice> : null}
          <Pill testID="hc-mine-more" kind="outline" icon="chevron-down" label="Aur mocks dikhao" busy={moreBusy} onPress={() => void loadMore()} />
        </View> : undefined} />
    </View>
  </ScreenMotion>;
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: colors.surface },
  top: { gap: space.md, paddingBottom: space.xs },
  counts: { flexDirection: "row", gap: space.sm },
  tile: { flex: 1, minWidth: 0, alignItems: "center", gap: 2, paddingVertical: space.md, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_card },
  wide: { flex: 1.6 },
  card: { gap: 8, padding: space.md, borderRadius: 18, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm },
  number: { minWidth: 36, height: 24, paddingHorizontal: 8, borderRadius: 12, alignItems: "center", justifyContent: "center", backgroundColor: colors.custom_hcPink },
  kind: { height: 24, paddingHorizontal: 8, borderRadius: 12, justifyContent: "center", backgroundColor: colors.custom_cardRaised },
  caps: { letterSpacing: 1.1 },
  grow: { flex: 1, minWidth: 0 },
});
