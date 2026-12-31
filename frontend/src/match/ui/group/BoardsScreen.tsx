// Phase 97 (REQ-9720..9722, JRN-9712/9713): Match boards. "Match League": your friends by this week's Match XP, then wins
// (an empty state under 3 active players), and last week's top-3 claim (150/100/50 coins, once; a second answers
// "Already claimed"). "Match All India": the exam's top 100 by Match XP with your own rank pinned below.
import { useRouter } from "expo-router";
import { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, FlatList, Pressable, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, RoundButton } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import type { AllIndia, LeagueView } from "@/src/match/api/group";
import { DuelError, duelMessage } from "@/src/match/state/duels";
import { boards, groupMessage } from "@/src/match/state/group";
import { WorldScreen, useWorld } from "@/src/match/ui/World";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { fonts, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

const off = (e: unknown) => e instanceof DuelError && e.code === "not_available";

export function BoardsScreen() {
  const router = useRouter(), insets = useSafeAreaInsets(), w = useWorld(), { colors } = useTheme();
  const [tab, setTab] = useState<"league" | "india">("league");
  return (
    <WorldScreen testID="match-boards-screen">
      <View style={[styles.body, { paddingTop: insets.top + 8, paddingBottom: insets.bottom + 8 }]}>
        <View style={styles.head}>
          <RoundButton testID="match-boards-back" accessibilityLabel="Back" icon="chevronLeft" size={40} onPress={() => (router.canGoBack() ? router.back() : router.replace("/match"))} />
          <T variant="headline" style={{ flex: 1, fontFamily: fonts.bold }}>Match boards</T>
        </View>
        <View style={[styles.tabs, { borderColor: colors.hairline }]}>
          {([["league", "Match League"], ["india", "Match All India"]] as const).map(([k, l]) => (
            <Pressable key={k} testID={`match-boards-tab-${k}`} hitSlop={{ top: 2, bottom: 2 }} accessibilityRole="tab" accessibilityState={{ selected: tab === k }} onPress={() => setTab(k)} style={[styles.tab, tab === k && { backgroundColor: w.deep }]}>
              <T variant="label" style={{ color: tab === k ? "#FFFFFF" : colors.text, fontFamily: fonts.bold }}>{l}</T>
            </Pressable>))}
        </View>
        {tab === "league" ? <League /> : <India />}
      </View>
    </WorldScreen>
  );
}

function Row({ testID, rank, name, xp, wins, you }: { testID: string; rank: number | string; name: string; xp: number; wins: number; you?: boolean }) {
  const w = useWorld(), { colors } = useTheme();
  return (
    <View testID={testID} style={[styles.row, { borderColor: you ? w.deep : colors.hairline, backgroundColor: you ? "rgba(255,255,255,0.9)" : "rgba(255,255,255,0.6)" }]}>
      <T variant="headline" style={[styles.rank, { color: w.deep }]}>{String(rank)}</T>
      <T variant="label" numberOfLines={1} style={{ flex: 1, color: colors.text, fontFamily: you ? fonts.bold : undefined }}>{you && !name.startsWith("You") ? `You · ${name}` : name}</T>
      <T variant="caption" tone="secondary">{`${wins} wins`}</T>
      <T variant="label" style={{ color: w.deep, fontFamily: fonts.bold, minWidth: 64, textAlign: "right" }}>{`${xp.toLocaleString("en-US")} XP`}</T>
    </View>
  );
}

function useWho() { const { token, guestId } = useAccount(); return useMemo(() => ({ token, guestId }), [token, guestId]); }

function League() {
  const who = useWho(), w = useWorld();
  const [v, setV] = useState<LeagueView | null>(null), [err, setErr] = useState<unknown>(null), [busy, setBusy] = useState(false), [claim, setClaim] = useState("");
  useEffect(() => { if (who.token || who.guestId) void boards.league(who).then(setV).catch(setErr); }, [who]);
  if (err) return <GlassCard testID="match-league-error" radius={22} style={styles.card}><T variant="callout" tone="secondary">{off(err) ? "The Match League isn't open yet." : duelMessage(err)}</T></GlassCard>;
  if (!v) return <ActivityIndicator testID="match-league-loading" style={{ marginTop: 40 }} />;
  const wk = v.this_week, done = v.claimed || claim === "Already claimed";
  const doClaim = async () => { setBusy(true); try { const r = await boards.claim(who); setClaim(`+${r.coins} coins collected`); } catch (e) { setClaim(groupMessage(e, duelMessage)); } finally { setBusy(false); } };
  return (
    <FlatList testID="match-league-list" data={wk.empty ? [] : wk.rows} keyExtractor={(r) => `${r.rank}:${r.name}`} contentContainerStyle={{ gap: 6, paddingBottom: 20 }}
      ListHeaderComponent={<View style={{ gap: 8, marginBottom: 4 }}>
        <T variant="caption" tone="secondary">{`Your friends by this week's Match XP, then wins · week ${wk.week}${v.period ? ` · season from ${v.period.start_label}` : ""}`}</T>
        {v.prize ? <GlassCard testID="match-league-claim-card" radius={20} style={styles.card}>
          <T variant="label" style={{ fontFamily: fonts.bold }}>{`Last week you made the top 3: ${v.prize} coins`}</T>
          <GlossyCTA testID="match-league-claim" label={done ? "Already claimed" : claim && !claim.startsWith("+") ? claim : claim || `Claim ${v.prize} coins`} busy={busy} disabled={busy || done || claim.startsWith("+")} onPress={() => void doClaim()} />
          {claim && claim !== "Already claimed" ? <T testID="match-league-claim-note" variant="caption" style={{ color: w.accentText }}>{claim}</T> : null}
        </GlassCard> : null}
      </View>}
      ListEmptyComponent={<GlassCard testID="match-league-empty" radius={22} style={styles.card}><T variant="callout" tone="secondary">{`The Match League starts when 3 friends play Match this week (${wk.active} so far). Invite friends to a room or a duel.`}</T></GlassCard>}
      renderItem={({ item }) => <Row testID={`match-league-row-${item.rank}`} rank={item.rank} name={item.name} xp={item.xp} wins={item.wins} you={item.you} />} />
  );
}

function India() {
  const who = useWho(), exam = usePrefs().exam === "NEET" ? "NEET" : "JEE";
  const [v, setV] = useState<AllIndia | null>(null), [err, setErr] = useState<unknown>(null);
  useEffect(() => { if (who.token || who.guestId) void boards.allIndia(who, exam).then(setV).catch(setErr); }, [who, exam]);
  if (err) return <GlassCard testID="match-india-error" radius={22} style={styles.card}><T variant="callout" tone="secondary">{off(err) ? "Match All India isn't open yet." : duelMessage(err)}</T></GlassCard>;
  if (!v) return <ActivityIndicator testID="match-india-loading" style={{ marginTop: 40 }} />;
  return (
    <View style={{ flex: 1, gap: 8 }}>
      <FlatList testID="match-india-list" style={{ flex: 1 }} data={v.top} keyExtractor={(r) => String(r.rank)} contentContainerStyle={{ gap: 6, paddingBottom: 12 }} initialNumToRender={20}
        ListHeaderComponent={<T variant="caption" tone="secondary" style={{ marginBottom: 4 }}>{`Top 100 by Match XP · ${v.exam}${v.period ? ` · season from ${v.period.start_label}` : ""}`}</T>}
        ListEmptyComponent={<GlassCard testID="match-india-empty" radius={22} style={styles.card}><T variant="callout" tone="secondary">No one on the board yet. Verified Match games put you on it.</T></GlassCard>}
        renderItem={({ item }) => <Row testID={`match-india-row-${item.rank}`} rank={item.rank} name={item.name} xp={item.xp} wins={item.wins} you={item.you} />} />
      <Row testID="match-india-me" rank={v.me.rank ? `#${v.me.rank}` : "–"} name={v.me.rank ? `You: #${v.me.rank}` : "You: not ranked yet"} xp={v.me.xp} wins={v.me.wins} you />
    </View>
  );
}

const styles = StyleSheet.create({
  body: { flex: 1, gap: 10, paddingHorizontal: 14, width: "100%", maxWidth: 600, alignSelf: "center" },
  head: { flexDirection: "row", alignItems: "center", gap: 10 },
  tabs: { flexDirection: "row", borderWidth: 1, borderRadius: 999, padding: 3, backgroundColor: "rgba(255,255,255,0.6)" },
  tab: { flex: 1, minHeight: 40, borderRadius: 999, alignItems: "center", justifyContent: "center" },
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 8, borderWidth: 1, borderRadius: 14, paddingHorizontal: 10, minHeight: 46 },
  rank: { width: 40, textAlign: "center", fontFamily: fonts.bold, fontVariant: ["tabular-nums"] },
});
