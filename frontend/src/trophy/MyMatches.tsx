// Trophy Room → My matches (REQ-484): the Battles data, split into Matches and Solo sprints; each row opens its review.
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, View } from "react-native";

import { useWho } from "@/src/duel/api";
import { ordinal } from "@/src/duel/MatchParts";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Skeleton } from "@/src/kit/feedback";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Verdict = "win" | "tie" | "loss";
type Solo = { id: string; label: string; completed_at: string; summary: { score: number; total: number }; rival?: { score: number; verdict: Verdict } | null };
type Duel = { id: string; label: string; finished_at: string; score: number; total: number; verdict: Verdict; vs: string | null; their_score: number | null; place: number; players: number; mode: string };
type Row = { id: string; label: string; when: string; line: string; chip: string; tone: Verdict | "place" | "solo"; duel: boolean };
const CHIP = { win: "WON", tie: "TIE", loss: "LOST" } as const;
const day = (iso: string) => new Date(iso).toLocaleDateString("en-IN", { day: "numeric", month: "short" });

export function MyMatches() {
  const { colors } = useTheme();
  const router = useRouter();
  const who = useWho();
  const { exam } = usePrefs();
  const [rows, setRows] = useState<{ matches: Row[]; solo: Row[] } | null>(null);
  const [view, setView] = useState<"matches" | "solo">("matches");
  useFocusEffect(useCallback(() => {
    if (!who.token && !who.guestId) return;
    void Promise.all([rf<{ items: Solo[] }>(`/history?exam=${exam ?? "JEE"}`, who), rf<{ items: Duel[] }>(`/duels?exam=${exam ?? "JEE"}`, who).catch(() => ({ items: [] }))]).then(([s, d]) => {
      const duels: Row[] = d.items.map((m) => ({ id: m.id, label: m.label, when: m.finished_at, duel: true, tone: m.players > 2 ? "place" : m.verdict, chip: m.players > 2 ? ordinal(m.place).toUpperCase() : CHIP[m.verdict],
        line: m.players > 2 ? `Match room · ${ordinal(m.place)} of ${m.players}` : `${m.mode === "random" ? "Quick Match" : m.mode === "cup" ? "Knockout Cup" : "Friend duel"} vs ${m.vs ?? "rival"} · ${m.score}–${m.their_score ?? 0}` }));
      const bots: Row[] = s.items.filter((x) => x.rival).map((x) => ({ id: x.id, label: x.label, when: x.completed_at, duel: false, tone: x.rival!.verdict, chip: CHIP[x.rival!.verdict],
        line: `Practice rival · ${x.summary.score}–${x.rival!.score}` }));
      const solo: Row[] = s.items.filter((x) => !x.rival).map((x) => ({ id: x.id, label: x.label, when: x.completed_at, duel: false, tone: "solo", chip: `${x.summary.score}/${x.summary.total}`, line: "Solo Sprint" }));
      setRows({ matches: [...duels, ...bots].sort((a, b) => (a.when < b.when ? 1 : -1)), solo });
    }).catch(() => setRows({ matches: [], solo: [] }));
  }, [who.token, who.guestId, exam])); // eslint-disable-line react-hooks/exhaustive-deps
  const tone = (t: Row["tone"]) => (t === "win" ? colors.emerald : t === "loss" ? colors.ruby : t === "place" ? colors.gold : colors.sapphire);
  const list = rows ? rows[view] : null;
  return (
    <View testID="my-matches" style={styles.gap}>
      <View style={styles.seg}>
        {([["matches", "Matches"], ["solo", "Solo sprints"]] as const).map(([k, t]) => (
          <PressScale key={k} testID={`my-matches-${k}`} accessibilityRole="button" accessibilityState={{ selected: view === k }} onPress={() => setView(k)}
            style={[styles.chip, { borderColor: view === k ? colors.sapphire : colors.hairline, backgroundColor: view === k ? colors.sapphireFill : undefined }]}><T variant="label">{t}</T></PressScale>
        ))}
      </View>
      {!list ? <Skeleton rows={5} height={64} testID="my-matches-loading" /> : !list.length ? (
        <T testID="my-matches-empty" variant="callout" tone="secondary" style={styles.center}>{view === "matches" ? "No matches yet. Hit PLAY in the Arena!" : "No sprints yet. Try a Solo Sprint."}</T>
      ) : list.map((r, k) => (
        <PressScale key={r.id} testID={`my-match-${view}-${k}`} accessibilityRole="button" onPress={() => router.push(r.duel ? { pathname: "/rapid/duel", params: { id: r.id } } : { pathname: "/rapid/session", params: { review: r.id } })}>
          <GlassCard style={styles.row}>
            <View style={[styles.verdict, { borderColor: tone(r.tone) }]}><T variant="caption" style={{ color: tone(r.tone) }} numberOfLines={1}>{r.chip}</T></View>
            <View style={styles.flex}>
              <T variant="label" numberOfLines={1}>{r.label}</T>
              <T variant="caption" tone="tertiary" numberOfLines={1}>{`${r.line} · ${day(r.when)}`}</T>
            </View>
          </GlassCard>
        </PressScale>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  gap: { gap: 8 },
  flex: { flex: 1, minWidth: 0 },
  seg: { flexDirection: "row", gap: 8 },
  chip: { height: 36, flexShrink: 0, borderWidth: 1, borderRadius: 999, paddingHorizontal: 14, justifyContent: "center" },
  row: { flexDirection: "row", alignItems: "center", gap: 12, padding: 12 },
  verdict: { minWidth: 58, height: 30, borderWidth: 1, borderRadius: 999, alignItems: "center", justifyContent: "center", paddingHorizontal: 8 },
  center: { textAlign: "center", marginTop: 24 },
});
