// Battles (pockets t–v, REQ-229–231): every finished sprint, newest first — score / total, "Solo Sprint · {chapter or
// Mixed}" and the day — tap for its review. No sprints yet: the Revision 2 empty state stays.
import { useFocusEffect, useRouter } from "expo-router";
import { afterPaint } from "@/src/kit/afterPaint";
import { useCallback, useState } from "react";
import { FlatList, RefreshControl, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { BATTLES_EMPTY_NOTE } from "@/src/exam/examCopy";
import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Screen } from "@/src/layout/Screen";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { EmptyArt, GlassError, GlassSkeleton } from "@/src/kit/WaterKit";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { rf, Summary, uuid } from "@/src/rapid/api";
import { ordinal } from "@/src/duel/MatchParts";
import { SwipeRow } from "@/src/kit/SwipeRow";
import { useNote } from "@/src/note/Note";
import { sendRounds } from "@/src/rapid/rounds";
import { SoonScreen } from "@/src/soon/SoonScreen";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { SheetText, useWaterHue, WaterSheet, WaterWash } from "@/src/tint/water";

type Match = { verdict: "win" | "tie" | "loss"; vs: string | null; their_score: number | null; place: number; players: number; mode: string; vs_bot: boolean };
type Item = { id: string; label: string; summary: Pick<Summary, "score" | "total" | "accuracy">; completed_at: string; mode?: string; rival?: { score: number; verdict: "win" | "tie" | "loss" } | null; match?: Match };
type DuelItem = Match & { id: string; label: string; finished_at: string; score: number; total: number };
const WORD = { win: "Won", tie: "Tie", loss: "Lost" } as const;
const matchLine = (m: Match, mine: number) => (m.players > 2 ? `Match room · ${ordinal(m.place)} of ${m.players}`
  : `${m.mode === "random" ? "Quick Match" : m.mode === "cup" ? "Knockout Cup" : "Friend duel"} vs ${m.vs ?? "rival"} · ${WORD[m.verdict]} ${mine}–${m.their_score ?? 0}`);
const day = (iso: string) => {
  const d = new Date(iso), today = new Date();
  const y = new Date(today); y.setDate(today.getDate() - 1);
  if (d.toDateString() === today.toDateString()) return "Today";
  if (d.toDateString() === y.toDateString()) return "Yesterday";
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
};

export default function Battles() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { colors } = useTheme();
  const { exam } = usePrefs();
  const wHue = useWaterHue(); // Phase 34h: the cards in the exam's water glass
  const { token, guestId } = useAccount();
  const [items, setItems] = useState<Item[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [offline, setOffline] = useState(false); // Phase 37c: no line on the first load is not "no battles yet"
  const load = useCallback(async () => {
    if (!token && !guestId) return;
    const who = { token, guestId };
    await sendRounds(who).catch(() => 0); // kept offline rounds first, so they show here once
    try {
      const [solo, live] = await Promise.all([rf<{ items: Item[] }>(`/history?exam=${exam ?? "JEE"}`, who), rf<{ items: DuelItem[] }>(`/duels?exam=${exam ?? "JEE"}`, who).catch(() => ({ items: [] }))]);
      const matches: Item[] = live.items.map((m) => ({ id: m.id, label: m.label, completed_at: m.finished_at, mode: "match", summary: { score: m.score, total: m.total, accuracy: null }, match: m }));
      setItems([...solo.items, ...matches].sort((a, b) => (a.completed_at < b.completed_at ? 1 : -1)));
      setOffline(false);
    } catch { setOffline(true); }
  }, [token, guestId, exam]);
  useFocusEffect(useCallback(() => { void load(); }, [load]));
  const note = useNote();
  // Swipe → Repeat: that sprint's missed cards as a fresh session (as "Repeat missed" on its result).
  const repeat = async (id: string) => {
    try {
      const s = await rf<{ exam: string; results: { card_id: string; outcome: string }[] }>(`/sessions/${id}`, { token, guestId });
      const ids = s.results.filter((r) => r.outcome !== "correct").map((r) => r.card_id);
      if (!ids.length) { note("No missed cards in this sprint"); return; }
      router.push({ pathname: "/rapid/session", params: { exam: s.exam, ids: ids.join(","), r: uuid() } });
    } catch { note("Internet nahi mil raha. Net check karke dobara try karo."); }
  };

  if (items !== null && !items.length && !offline) {
    // Phase 36c: the empty state on the Water Glass finish with its vector art; same words and action.
    return <SoonScreen id="battles" water title="Battles" note={BATTLES_EMPTY_NOTE} art={(size) => <EmptyArt kind="battles" size={size} testID="battles-empty-art" />}
      action={{ label: "Quiz kholo", testID: "battles-open-quiz", onPress: () => afterPaint(() => router.navigate("/quiz")) }} />;
  }
  return (
    <Screen testID="battles-screen">
      <WaterWash inside />
      <FlatList data={items ?? []} keyExtractor={(x) => x.id} testID="battles-list"
        contentContainerStyle={[styles.list, { paddingTop: insets.top + 16, paddingBottom: pad }]}
        refreshControl={<RefreshControl refreshing={busy} onRefresh={async () => { setBusy(true); await load(); setBusy(false); }} />}
        ListHeaderComponent={<WaterSheet testID="battles-sheet" style={styles.sheet}><SheetText testID="battles-title" variant="display" accessibilityRole="header">Battles</SheetText></WaterSheet>}
        ListEmptyComponent={offline && !items?.length ? <GlassError testID="battles-offline" textTestID="battles-offline-text" text="Internet nahi mil raha. Net check karke dobara try karo." retry={{ label: "Retry", testID: "battles-retry", onPress: () => void load() }} />
          : items === null ? <GlassSkeleton shape="battles" testID="battles-skeleton" /> : undefined}
        renderItem={({ item, index }) => (
          <SwipeRow testID={`battle-swipe-${index}`} actions={item.match ? [
            { label: "Review", icon: "eye", testID: `battle-row-${index}-review`, onPress: () => router.push({ pathname: "/rapid/duel", params: { id: item.id } }) },
          ] : [
            { label: "Review", icon: "eye", testID: `battle-row-${index}-review`, onPress: () => router.push({ pathname: "/rapid/session", params: { review: item.id } }) },
            { label: "Repeat", icon: "repeat", tone: "gold", testID: `battle-row-${index}-repeat`, onPress: () => void repeat(item.id) },
          ]} pressTestID={`battle-row-${index}`} onPress={() => (item.match ? router.push({ pathname: "/rapid/duel", params: { id: item.id } }) : router.push({ pathname: "/rapid/session", params: { review: item.id } }))}>
            <GlassCard style={styles.row} tint={wHue}>
              <View style={[styles.score, { borderColor: colors.hairline }]}>
                <T testID={`battle-row-${index}-score`} variant="headline" style={{ color: colors.textLarge }}>{item.summary.score}</T>
                <T variant="caption" tone="tertiary">/ {item.summary.total}</T>
              </View>
              <View style={{ flex: 1, gap: 2 }}>
                <T testID={`battle-row-${index}-label`} variant="label" numberOfLines={2}>{item.match ? matchLine(item.match, item.summary.score) : item.rival ? `Practice rival · ${item.rival.verdict === "win" ? "Won" : item.rival.verdict === "tie" ? "Tie" : "Lost"} ${item.summary.score}–${item.rival.score}` : item.mode === "weak" ? "Weak Topic Sprint" : item.mode === "revision" ? "Weak chapter revision" : `Solo Sprint · ${item.label}`}</T>
                <T variant="caption" tone="secondary">{day(item.completed_at)}{item.summary.accuracy != null ? ` · ${item.summary.accuracy}% accuracy` : ""}</T>
              </View>
              <Icon name="chevronRight" size={16} color={colors.textSecondary} />
            </GlassCard>
          </SwipeRow>
        )}
        ItemSeparatorComponent={() => <View style={{ height: 10 }} />} />
    </Screen>
  );
}

const styles = StyleSheet.create({
  list: { paddingHorizontal: 20 },
  sheet: { marginBottom: 8, marginHorizontal: -8, paddingVertical: 16 }, // Phase 34h: the title on a water-glass sheet
  row: { flexDirection: "row", alignItems: "center", gap: 14, padding: 14 },
  score: { width: 56, height: 56, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
