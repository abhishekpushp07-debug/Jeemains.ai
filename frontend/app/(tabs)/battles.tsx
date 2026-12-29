// Battles (pockets t–v, REQ-229–231; Phase 120b REQ-12001..12008): every finished round of both games, newest first -
// Rapid Fire sprints, RF duels / match rooms and Match rounds - with the filter chips All · Rapid Fire · Match (a sticky
// header row). Each row: Replay (the SAME round again as fresh practice: RF the same cards in the same order and mode,
// Match the same chapters, level, deck and seed), Review (RF's review / the Match round's results view) and, on RF
// sprints, "Galat wale dobara" (that sprint's missed cards). No rounds yet: the Revision 2 empty state.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { FlatList, Pressable, RefreshControl, ScrollView, StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { ordinal } from "@/src/duel/MatchParts";
import { BATTLES_EMPTY_NOTE } from "@/src/exam/examCopy";
import { GlassCard } from "@/src/glass/Glass";
import { Icon, IconName } from "@/src/icons/Icon";
import { afterPaint } from "@/src/kit/afterPaint";
import { EmptyArt, GlassError, GlassSkeleton } from "@/src/kit/WaterKit";
import { Screen } from "@/src/layout/Screen";
import { V1, who2h } from "@/src/match/state/api";
import { TopButtons } from "@/src/nav/TopButtons";
import { useTabContentPad } from "@/src/nav/tabSpace";
import { useNote } from "@/src/note/Note";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { rf, Summary, uuid } from "@/src/rapid/api";
import { sendRounds } from "@/src/rapid/rounds";
import { SoonScreen } from "@/src/soon/SoonScreen";
import { useTheme } from "@/src/theme";
import { useWaterHue, WaterWash } from "@/src/tint/water";
import { T } from "@/src/type/Text";

type Duel = { verdict: "win" | "tie" | "loss"; vs: string | null; their_score: number | null; place: number; players: number; mode: string; vs_bot: boolean };
type RfItem = { id: string; label: string; summary: Pick<Summary, "score" | "total" | "accuracy">; completed_at: string; mode?: string; replay_of?: string; rival?: { score: number; verdict: "win" | "tie" | "loss" } | null };
type DuelItem = Duel & { id: string; label: string; finished_at: string; score: number; total: number };
type MatchItem = { session_id: string; chapter_ids: string[]; chapter_titles: (string | null)[]; level: number; score: number; stars: number; cleared: boolean; finished_at: string; replay?: boolean };
type Row = { key: string; game: "rf" | "match"; at: string; rf?: RfItem; duel?: DuelItem; match?: MatchItem };
type Filter = "all" | "rf" | "match";
const FILTERS: { key: Filter; label: string }[] = [{ key: "all", label: "All" }, { key: "rf", label: "Rapid Fire" }, { key: "match", label: "Match" }];
const WORD = { win: "Won", tie: "Tie", loss: "Lost" } as const;
const duelLine = (m: Duel, mine: number) => (m.players > 2 ? `Match room · ${ordinal(m.place)} of ${m.players}`
  : `${m.mode === "random" ? "Quick Match" : m.mode === "cup" ? "Knockout Cup" : "Friend duel"} vs ${m.vs ?? "rival"} · ${WORD[m.verdict]} ${mine}–${m.their_score ?? 0}`);
const rfLine = (i: RfItem) => `${i.replay_of ? "Replay · " : ""}${i.rival ? `Practice rival · ${WORD[i.rival.verdict]} ${i.summary.score}–${i.rival.score}` : i.mode === "weak" ? "Weak Topic Sprint" : i.mode === "revision" ? "Weak chapter revision" : `Solo Sprint · ${i.label}`}`;
const day = (iso: string) => {
  const d = new Date(iso), today = new Date();
  const y = new Date(today); y.setDate(today.getDate() - 1);
  if (d.toDateString() === today.toDateString()) return "Today";
  if (d.toDateString() === y.toDateString()) return "Yesterday";
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short" });
};

async function matchRounds(who: { token: string | null; guestId: string | null }, exam: string): Promise<MatchItem[]> {
  const r = await fetch(`${V1}/history?limit=50`, { headers: { Accept: "application/json", ...who2h(who) } });
  if (!r.ok) return [];
  const j = await r.json() as { rounds: MatchItem[] };
  const pre = `${exam.toLowerCase()}-`;
  return j.rounds.filter((m) => m.chapter_ids.every((c) => c.startsWith(pre)));
}

export default function Battles() {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const pad = useTabContentPad();
  const { exam } = usePrefs();
  const { token, guestId } = useAccount();
  const [rows, setRows] = useState<Row[] | null>(null);
  const [filter, setFilter] = useState<Filter>("all");
  const [busy, setBusy] = useState(false);
  const [offline, setOffline] = useState(false); // Phase 37c: no line on the first load is not "no battles yet"
  const lastSig = useRef<string | null>(null); // null: an empty first answer ("") must still leave the skeleton
  const load = useCallback(async () => {
    if (!token && !guestId) return;
    const who = { token, guestId }, ex = exam ?? "JEE";
    await sendRounds(who).catch(() => 0); // kept offline rounds first, so they show here once
    try {
      const [solo, live, mr] = await Promise.all([rf<{ items: RfItem[] }>(`/history?exam=${ex}`, who), rf<{ items: DuelItem[] }>(`/duels?exam=${ex}`, who).catch(() => ({ items: [] })),
        matchRounds(who, ex).catch(() => [] as MatchItem[])]);
      const next = [...solo.items.map((i): Row => ({ key: `rf-${i.id}`, game: "rf", at: i.completed_at, rf: i })),
        ...live.items.map((d): Row => ({ key: `duel-${d.id}`, game: "rf", at: d.finished_at, duel: d })),
        ...mr.map((m): Row => ({ key: `match-${m.session_id}`, game: "match", at: m.finished_at, match: m }))].sort((a, b) => (a.at < b.at ? 1 : -1));
      const sig = next.map((r) => r.key).join("|"); // a focus re-load that found nothing new keeps the rendered rows
      if (sig !== lastSig.current) { lastSig.current = sig; setRows(next); }
      setOffline(false);
    } catch { setOffline(true); }
  }, [token, guestId, exam]);
  useEffect(() => { void load(); }, [load]); // 120b (Q-12002): a pre-built (idle) Battles already has its rows
  useFocusEffect(useCallback(() => { void load(); }, [load]));
  const note = useNote();
  const shown = useMemo(() => (rows ?? []).filter((r) => filter === "all" || r.game === filter), [rows, filter]);
  // "Galat wale dobara": that sprint's missed cards as a fresh session (as "Repeat missed" on its result).
  const missed = async (id: string) => {
    try {
      const s = await rf<{ exam: string; results: { card_id: string; outcome: string }[] }>(`/sessions/${id}`, { token, guestId });
      const ids = s.results.filter((r) => r.outcome !== "correct").map((r) => r.card_id);
      if (!ids.length) { note("Is sprint me koi galat card nahi tha"); return; }
      router.push({ pathname: "/rapid/session", params: { exam: s.exam, ids: ids.join(","), r: uuid() } });
    } catch { note("Internet nahi mil raha. Net check karke dobara try karo."); }
  };
  const open = (r: Row, what: "replay" | "review") => afterPaint(() => {
    if (r.match) {
      const m = r.match;
      if (what === "review") router.push({ pathname: "/match/review", params: { id: m.session_id } } as never);
      else router.push({ pathname: "/match/play", params: { chapter_ids: m.chapter_ids.join(","), level: String(m.level), replay: m.session_id, names: m.chapter_titles.filter(Boolean).join(" + ") } } as never);
    } else if (r.duel) {
      if (what === "review") router.push({ pathname: "/rapid/duel", params: { id: r.duel.id } });
      else router.push({ pathname: "/rapid/session", params: { exam: exam ?? "JEE", replay: r.duel.id, r: uuid() } });
    } else if (r.rf) {
      if (what === "review") router.push({ pathname: "/rapid/session", params: { review: r.rf.id } });
      else router.push({ pathname: "/rapid/session", params: { exam: exam ?? "JEE", replay: r.rf.id, r: uuid() } });
    }
  });

  if (rows !== null && !rows.length && !offline) {
    // Phase 36c: the empty state on the Water Glass finish with its vector art; 120b: both games' doors.
    return <View style={styles.flex}><SoonScreen id="battles" water title="Battles" note={BATTLES_EMPTY_NOTE} art={(size) => <EmptyArt kind="battles" size={size} testID="battles-empty-art" />}
      action={{ label: "Quiz kholo", testID: "battles-open-quiz", onPress: () => afterPaint(() => router.navigate("/quiz")) }}
      action2={{ label: "Match kholo", testID: "battles-open-match", onPress: () => afterPaint(() => router.push("/match" as never)) }} />
      <View style={[styles.emptyTop, { top: insets.top + 12 }]}><TopButtons id="battles" /></View></View>;
  }
  return (
    <Screen testID="battles-screen">
      <WaterWash inside />
      <View style={[styles.head, { paddingTop: insets.top + 12 }]}>
        <View style={styles.titleRow}>
          <T testID="battles-title" variant="display" accessibilityRole="header">Battles</T>
          <TopButtons id="battles" />
        </View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} testID="battles-filters" style={styles.chipRow} contentContainerStyle={styles.chips}>
          {FILTERS.map((f) => <Chip key={f.key} label={f.label} on={filter === f.key} testID={`battles-filter-${f.key}`} onPress={() => setFilter(f.key)} />)}
        </ScrollView>
      </View>
      <FlatList data={shown} keyExtractor={(x) => x.key} testID="battles-list" initialNumToRender={6} maxToRenderPerBatch={6} windowSize={7}
        contentContainerStyle={[styles.list, { paddingBottom: pad }]}
        refreshControl={<RefreshControl refreshing={busy} onRefresh={async () => { setBusy(true); await load(); setBusy(false); }} />}
        ListEmptyComponent={offline && !rows?.length ? <GlassError testID="battles-offline" textTestID="battles-offline-text" text="Internet nahi mil raha. Net check karke dobara try karo." retry={{ label: "Retry", testID: "battles-retry", onPress: () => void load() }} />
          : rows === null ? <GlassSkeleton shape="battles" testID="battles-skeleton" /> : <T testID="battles-filter-empty" variant="callout" tone="secondary" style={styles.none}>Is filter me abhi koi round nahi.</T>}
        renderItem={({ item, index }) => <BattleRow r={item} i={index} onReplay={() => open(item, "replay")} onReview={() => open(item, "review")} onMissed={item.rf ? () => void missed(item.rf!.id) : undefined} />}
        ItemSeparatorComponent={Sep} />
    </Screen>
  );
}

const Sep = () => <View style={{ height: 10 }} />;

function Chip({ label, on, onPress, testID }: { label: string; on: boolean; onPress: () => void; testID: string }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={testID} accessibilityRole="button" accessibilityState={{ selected: on }} onPress={onPress}
      style={[styles.chip, { backgroundColor: on ? colors.surfaceInverse : colors.surfaceSecondary, borderColor: on ? colors.surfaceInverse : colors.hairline }]}>
      <T variant="label" style={{ color: on ? colors.onSurfaceInverse : colors.onSurface }}>{label}</T>
    </Pressable>
  );
}

function BattleRow({ r, i, onReplay, onReview, onMissed }: { r: Row; i: number; onReplay: () => void; onReview: () => void; onMissed?: () => void }) {
  const { colors } = useTheme();
  const wHue = useWaterHue();
  const m = r.match, d = r.duel, s = r.rf;
  const score = m ? m.score : d ? d.score : s!.summary.score;
  const total = m ? null : d ? d.total : s!.summary.total;
  const title = m ? `${m.replay ? "Replay · " : ""}${m.chapter_titles.filter(Boolean).join(" + ") || "Match round"}` : d ? duelLine(d, d.score) : rfLine(s!);
  const sub = m ? `Match · L ${m.level} · ${"★".repeat(m.stars)}${"☆".repeat(3 - m.stars)} · ${m.cleared ? "Cleared" : "Not cleared"} · ${day(m.finished_at)}`
    : `Rapid Fire · ${day(r.at)}${s?.summary.accuracy != null ? ` · ${s.summary.accuracy}% accuracy` : ""}`;
  return (
    <View testID={`battle-row-${i}`} accessibilityLabel={`${title}. ${sub}`}>
      <GlassCard style={styles.row} tint={wHue}>
        <View style={styles.top}>
          <View style={[styles.score, { borderColor: colors.hairline }]}>
            <T testID={`battle-row-${i}-score`} variant="headline" style={{ color: colors.textLarge }}>{score}</T>
            {total != null ? <T variant="caption" tone="tertiary">/ {total}</T> : <T variant="caption" tone="tertiary">pts</T>}
          </View>
          <View style={{ flex: 1, gap: 2 }}>
            <T testID={`battle-row-${i}-label`} variant="label" numberOfLines={2}>{title}</T>
            <T testID={`battle-row-${i}-sub`} variant="caption" tone="secondary" numberOfLines={1}>{sub}</T>
          </View>
        </View>
        <View style={styles.actions}>
          <Act testID={`battle-row-${i}-replay`} icon="repeat" label="Replay" onPress={onReplay} strong />
          <Act testID={`battle-row-${i}-review`} icon="eye" label="Review" onPress={onReview} />
          {onMissed ? <Act testID={`battle-row-${i}-missed`} icon="wrong" label="Galat wale dobara" onPress={onMissed} /> : null}
        </View>
      </GlassCard>
    </View>
  );
}

function Act({ testID, icon, label, onPress, strong }: { testID: string; icon: IconName; label: string; onPress: () => void; strong?: boolean }) {
  const { colors } = useTheme();
  return (
    <Pressable testID={testID} accessibilityRole="button" accessibilityLabel={label} onPress={onPress} hitSlop={4}
      style={({ pressed }) => [styles.act, { borderColor: colors.hairline, backgroundColor: strong ? colors.ctaBg : colors.surfaceSecondary, opacity: pressed ? 0.7 : 1 }]}>
      <Icon name={icon} size={14} color={strong ? colors.ctaText : colors.onSurface} />
      <T variant="caption" style={{ color: strong ? colors.ctaText : colors.onSurface }}>{label}</T>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  emptyTop: { position: "absolute", right: 20 },
  head: { paddingHorizontal: 20, gap: 4, width: "100%", maxWidth: 720, alignSelf: "center" },
  titleRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", minHeight: 52 },
  chipRow: { height: 56, flexGrow: 0, marginHorizontal: -20 },
  chips: { gap: 8, paddingHorizontal: 20, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, paddingHorizontal: 16, borderRadius: 18, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  list: { paddingHorizontal: 20, paddingTop: 4, width: "100%", maxWidth: 720, alignSelf: "center" },
  row: { padding: 14, gap: 12 },
  top: { flexDirection: "row", alignItems: "center", gap: 14 },
  score: { width: 56, height: 56, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  actions: { flexDirection: "row", flexWrap: "wrap", gap: 8 },
  act: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 44, paddingHorizontal: 12, borderRadius: 18, borderWidth: 1 },
  none: { textAlign: "center", marginTop: 24 },
});
