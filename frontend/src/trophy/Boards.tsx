// Trophy Room boards (REQ-482, 490–497; the old app's Leagues.tsx and TrophyTab ranks): the All India XP board, the
// Friends League (with last week's podium) and Gang War legends. Tapping a row opens that player's profile.
import { PlayerMenu } from "@/src/moderation/PlayerMenu";
import { shownName, useBlocked } from "@/src/moderation/store";
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import Animated, { FadeInUp, FadeOut } from "react-native-reanimated";
import { ScrollView, StyleSheet, View } from "react-native";

import { NameWithCrown } from "@/src/cup/Crown";
import { Crown } from "@/src/cup/api";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { GlossyCTA, Skeleton } from "@/src/kit/feedback";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { rf } from "@/src/rapid/api";
import { setArenaTab } from "@/src/rapid/arenaTab";
import { Avatar } from "@/src/store/Look";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Row = { rank: number; pid: string; name: string; avatar: string; frame: string | null; crown: Crown; you: boolean; xp?: number; wins?: number; level?: number; score?: number; matches?: number };
type Board = { items: Row[]; you: { rank: number; xp: number; level: number } | null };
type League = { week: string; ends_in: number; friends: number; items: Row[]; all_time: Row[]; prizes: number[];
  last: { week: string; items: Row[]; rank: number | null; prize: number; claimed: boolean; can_claim: boolean } };
type Wars = { items: Row[]; you: { rank: number; score: number; matches: number; wins: number } | null };

const wins = (n: number) => `${n} win${n === 1 ? "" : "s"}`;

function useGet<X>(path: string): [X | null, () => void] {
  const who = useWho();
  const [x, setX] = useState<X | null>(null);
  const load = useCallback(() => { if (who.token || who.guestId) void rf<X>(path, who).then(setX).catch(() => setX((v) => v)); }, [path, who.token, who.guestId]); // eslint-disable-line react-hooks/exhaustive-deps
  useFocusEffect(load);
  return [x, load];
}


/** A short burst of jewel confetti over the podium when a prize is collected. */
function Confetti({ onDone }: { onDone: () => void }) {
  const { colors } = useTheme();
  const tones = [colors.gold, colors.sapphire, colors.emerald, colors.ruby];
  useEffect(() => { const t = setTimeout(onDone, 2200); return () => clearTimeout(t); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <View testID="league-confetti" pointerEvents="none" style={StyleSheet.absoluteFill}>
      {Array.from({ length: 28 }, (_, k) => (
        <Animated.View key={k} entering={FadeInUp.delay(k * 30).duration(700)} exiting={FadeOut}
          style={[styles.bit, { backgroundColor: tones[k % 4], left: `${(k * 37) % 96}%`, top: `${(k * 53) % 70}%`, transform: [{ rotate: `${k * 33}deg` }] }]} />
      ))}
    </View>
  );
}

function BoardRow({ r, sub, value, testID }: { r: Row; sub: string; value: string; testID: string }) {
  const { colors } = useTheme();
  const router = useRouter();
  const medal = r.rank <= 3 && ((r.xp ?? r.score ?? 0) > 0) ? [colors.gold, colors.silver, colors.ruby][r.rank - 1] : null;
  const { pids } = useBlocked();
  const name = shownName(pids, r.pid, r.name); // Phase 144: "Blocked player" to the blocker
  return (
    <PressScale testID={testID} accessibilityRole="button" accessibilityLabel={`${name}, rank ${r.rank}`} onPress={() => router.push(`/rapid/player/${r.pid}`)}
      style={[styles.row, r.you ? { backgroundColor: colors.sapphireFill, borderColor: colors.sapphire } : { borderColor: "transparent" }]}>
      <View style={styles.rank}>{medal ? <Icon name="medal" size={20} color={medal} filled /> : <T variant="label" tone="secondary" style={styles.num}>{`#${r.rank}`}</T>}</View>
      <Avatar avatar={r.avatar} frame={r.frame} size={36} />
      <View style={styles.flex}>
        <NameWithCrown name={r.you ? `${r.name} (you)` : name} crown={r.crown} />
        <T variant="caption" tone="tertiary" numberOfLines={1}>{sub}</T>
      </View>
      <T variant="label" style={[styles.num, { color: r.you ? colors.sapphire : colors.text }]} numberOfLines={1}>{value}</T>
      {!r.you && r.pid ? <PlayerMenu pid={r.pid} name={r.name} avatar={r.avatar} testID={`${testID}-menu`} size={40} /> : null}
    </PressScale>
  );
}

export function AllIndiaBoard() {
  const { colors } = useTheme();
  const { exam } = usePrefs();
  const [b] = useGet<Board>(`/trophy/board?exam=${exam ?? "JEE"}`);
  if (!b) return <Skeleton rows={6} height={56} testID="board-loading" />;
  return (
    <View testID="board-all-india" style={styles.gap}>
      <GlassCard style={styles.head}>
        <T variant="eyebrow" style={{ color: colors.gold }}>{`ALL INDIA · ${exam ?? "JEE"}`}</T>
        <T testID="board-you-rank" variant="headline">{b.you ? `Your rank #${b.you.rank}` : "Play a sprint to get your rank"}</T>
        {b.you ? <T testID="board-you-xp" variant="caption" tone="secondary">{`${b.you.xp} XP · Level ${b.you.level}`}</T> : null}
      </GlassCard>
      {b.items.length ? b.items.map((r) => <BoardRow key={r.pid + r.rank} r={r} testID={`board-row-${r.rank}`} sub={`Level ${r.level} · ${wins(r.wins ?? 0)}`} value={`${r.xp} XP`} />)
        : <T testID="board-empty" variant="callout" tone="secondary" style={styles.center}>Nobody on the board yet. Play a sprint and take the first spot!</T>}
      <T variant="caption" tone="tertiary" style={styles.center}>Ranked by Rapid Fire practice XP. Not exam ranks.</T>
    </View>
  );
}

export function FriendsLeague() {
  const { colors } = useTheme();
  const router = useRouter();
  const who = useWho();
  const [l, reload] = useGet<League>("/league/friends");
  const [view, setView] = useState<"week" | "all">("week");
  const [note, setNote] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const [party, setParty] = useState(false);
  if (!l) return <Skeleton rows={6} height={56} testID="league-loading" />;
  const days = Math.floor(l.ends_in / 86400), hours = Math.floor((l.ends_in % 86400) / 3600);
  const rows = view === "week" ? l.items : l.all_time;
  const collect = async () => {
    if (busy) return;
    setBusy(true); setNote(null);
    try { const r = await rf<{ coins: number }>("/league/friends/claim", who, { method: "POST" }); setNote({ ok: true, text: `+${r.coins} coins added!` }); setParty(true); reload(); }
    catch (e) { setNote({ ok: false, text: e instanceof Error ? e.message : "Something went wrong." }); reload(); } finally { setBusy(false); }
  };
  const podium = l.last.items.length >= 3 && (l.last.rank ?? 9) <= 3;
  return (
    <View testID="league-friends" style={styles.gap}>
      <GlassCard style={styles.head}>
        <T testID="league-week" variant="eyebrow" style={{ color: colors.gold }}>{`FRIENDS LEAGUE · ${l.week}`}</T>
        <T variant="headline">Race your friends</T>
        <T testID="league-resets" variant="caption" tone="secondary">{`Resets in ${days ? `${days}d ` : ""}${hours}h · top 3 win ${l.prizes.join(" / ")} coins`}</T>
      </GlassCard>
      {podium || l.last.claimed || note ? (
        <GlassCard testID="league-podium" style={[styles.head, { borderColor: colors.gold, borderWidth: 1 }]}>
          <T variant="eyebrow" style={{ color: colors.gold }}>LAST WEEK’S PODIUM</T>
          <View style={styles.podium}>
            {[1, 0, 2].map((k) => l.last.items[k] ? (
              <View key={k} style={[styles.step, { height: [76, 60, 48][k] + 40 }]}>
                <Avatar avatar={l.last.items[k].avatar} frame={l.last.items[k].frame} size={k ? 34 : 42} />
                <T variant="caption" numberOfLines={1} style={styles.center}>{l.last.items[k].name}</T>
                <View style={[styles.block, { height: [36, 24, 14][k], backgroundColor: [colors.gold, colors.silver, colors.ruby][k] }]} />
              </View>
            ) : null)}
          </View>
          {l.last.can_claim ? (
            <>
              <T testID="league-finished" variant="headline" style={styles.center}>{`You finished ${["1st", "2nd", "3rd"][(l.last.rank ?? 1) - 1]}!`}</T>
              <GlossyCTA testID="league-collect" label={`COLLECT ${l.last.prize} COINS`} busy={busy} disabled={busy} onPress={() => void collect()} />
            </>
          ) : l.last.claimed ? <T testID="league-collected" variant="label" style={[styles.center, { color: colors.emerald }]}>Prize collected ✓</T> : null}
          {note ? <T testID="league-note" variant="callout" style={[styles.center, { color: note.ok ? colors.emerald : colors.ruby }]}>{note.text}</T> : null}
        </GlassCard>
      ) : null}
      <View style={styles.seg}>
        {([["week", "This week"], ["all", "All time"]] as const).map(([k, t]) => (
          <PressScale key={k} testID={`league-view-${k}`} accessibilityRole="button" accessibilityState={{ selected: view === k }} onPress={() => setView(k)}
            style={[styles.chip, { borderColor: view === k ? colors.gold : colors.hairline, backgroundColor: view === k ? colors.goldFill : undefined }]}><T variant="label">{t}</T></PressScale>
        ))}
      </View>
      {!l.friends ? (
        <GlassCard testID="league-alone" style={styles.head}>
          <T variant="callout" tone="secondary">Your league is just you for now. Add friends with their Friend Code and race them every week.</T>
          <GlossyCTA testID="league-add-friends" label="Add friends" icon="plus" onPress={() => { setArenaTab("gang"); router.push("/quiz"); }} />
        </GlassCard>
      ) : null}
      {rows.map((r) => <BoardRow key={r.pid} r={r} testID={`league-row-${r.rank}`} sub={`Level ${r.level} · ${wins(r.wins ?? 0)}`} value={`${r.xp} XP`} />)}
      <T variant="caption" tone="tertiary" style={styles.center}>Weekly XP from every sprint and match. Practice only, not exam ranks.</T>
      {party ? <Confetti onDone={() => setParty(false)} /> : null}
    </View>
  );
}

export function GangWarBoard() {
  const { colors } = useTheme();
  const [w] = useGet<Wars>("/league/gangwar");
  if (!w) return <Skeleton rows={6} height={56} testID="wars-loading" />;
  return (
    <View testID="board-gang-war" style={styles.gap}>
      <GlassCard style={styles.head}>
        <T variant="eyebrow" style={{ color: colors.ruby }}>GANG WAR · TOP 100</T>
        <T variant="headline">Gang War legends</T>
        <T testID="wars-you" variant="caption" tone="secondary">{w.you ? `You: #${w.you.rank} · ${w.you.score} points in ${w.you.matches} wars` : "Fight a Gang War to get on this board"}</T>
      </GlassCard>
      {w.items.length ? w.items.map((r) => <BoardRow key={r.pid} r={r} testID={`wars-row-${r.rank}`} sub={`${r.matches} war${r.matches === 1 ? "" : "s"} · ${r.wins} won`} value={`${r.score} pts`} />)
        : <T testID="wars-empty" variant="callout" tone="secondary" style={styles.center}>No Gang War yet. Open your gang and press GANG WAR to battle another gang!</T>}
      <T variant="caption" tone="tertiary" style={styles.center}>Points = correct answers scored for your gang in Gang vs Gang battles.</T>
    </View>
  );
}

export function RanksSection({ guest }: { guest: boolean }) {
  const { colors } = useTheme();
  const [sub, setSub] = useState<"india" | "friends" | "wars">("india");
  const tabs = guest ? ([["india", "All India"]] as const) : ([["india", "All India"], ["friends", "Friends"], ["wars", "Gang War"]] as const);
  return (
    <View style={styles.gap}>
      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={styles.chipRow} contentContainerStyle={styles.chips}>
        {tabs.map(([k, t]) => (
          <PressScale key={k} testID={`ranks-${k}`} accessibilityRole="button" accessibilityState={{ selected: sub === k }} onPress={() => setSub(k)}
            style={[styles.chip, { borderColor: sub === k ? colors.sapphire : colors.hairline, backgroundColor: sub === k ? colors.sapphireFill : undefined }]}><T variant="label">{t}</T></PressScale>
        ))}
      </ScrollView>
      {sub === "india" || guest ? <AllIndiaBoard /> : sub === "friends" ? <FriendsLeague /> : <GangWarBoard />}
    </View>
  );
}

const styles = StyleSheet.create({
  gap: { gap: 8 },
  flex: { flex: 1, minWidth: 0 },
  head: { padding: 16, gap: 4 },
  center: { textAlign: "center" },
  row: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 56, paddingHorizontal: 10, borderRadius: 16, borderWidth: 1 },
  rank: { width: 34, alignItems: "center" },
  num: { fontVariant: ["tabular-nums"] },
  seg: { flexDirection: "row", gap: 8 },
  chipRow: { height: 56, flexGrow: 0 },
  chips: { gap: 8, alignItems: "center" },
  chip: { height: 36, flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, justifyContent: "center" },
  podium: { flexDirection: "row", justifyContent: "center", alignItems: "flex-end", gap: 10, paddingVertical: 6 },
  step: { width: 88, alignItems: "center", justifyContent: "flex-end", gap: 4 },
  bit: { position: "absolute", width: 6, height: 10, borderRadius: 2 },
  block: { width: "100%", borderTopLeftRadius: 10, borderTopRightRadius: 10, opacity: 0.85 },
});
