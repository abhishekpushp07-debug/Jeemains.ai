// Diamond Rush (5 chests a day) and the 3 daily quests on the arena home (REQ-466–468). Both reset at midnight IST.
import { useFocusEffect } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, View } from "react-native";

import { hms, useEndsIn } from "@/src/daily/api";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

type Rush = { won: number; resets_in: number; chests: { n: number; title: string; coins: number; reached: boolean; claimed: boolean }[] };
type Quests = { resets_in: number; items: { id: string; title: string; goal: number; progress: number; coins: number; done: boolean; claimed: boolean }[] };

export function DailyRewards() {
  const { colors } = useTheme();
  const who = useWho();
  const [r, setR] = useState<Rush | null>(null);
  const [q, setQ] = useState<Quests | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  useFocusEffect(useCallback(() => {
    if (!who.token && !who.guestId) return;
    void rf<Rush>("/rush", who).then(setR).catch(() => {});
    void rf<Quests>("/quests", who).then(setQ).catch(() => {});
  }, [who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  const left = useEndsIn(r?.resets_in);
  const [busy, setBusy] = useState("");
  const claim = async (path: "rush" | "quests", id: string, coins: number, extra = "") => {
    if (busy) return;
    setMsg(null); setBusy(id);
    try {
      if (path === "rush") setR(await rf<Rush>("/rush/claim", who, { method: "POST", body: { id } })); else setQ(await rf<Quests>("/quests/claim", who, { method: "POST", body: { id } }));
      setMsg({ ok: true, text: `+${coins} coins${extra}` });
    } catch (e) {
      setMsg({ ok: false, text: e instanceof Error ? e.message : "Something went wrong." });
      void rf<Rush>("/rush", who).then(setR).catch(() => {}); // a stale screen (another phone claimed it) catches up
      void rf<Quests>("/quests", who).then(setQ).catch(() => {});
    } finally { setBusy(""); }
  };
  if (!r || !q) return null;
  return (
    <GlassCard testID="daily-rewards" style={styles.card}>
      <View style={styles.row}>
        <T variant="eyebrow" style={[styles.flex, { color: colors.gold }]}>DIAMOND RUSH</T>
        <T testID="rush-reset" variant="caption" tone="tertiary" style={{ fontVariant: ["tabular-nums"] }}>{`Resets in ${hms(left)}`}</T>
      </View>
      <T testID="rush-won" variant="caption" tone="secondary">{`${r.won} diamond${r.won === 1 ? "" : "s"} won today`}</T>
      <View style={styles.chests}>
        {r.chests.map((c) => (
          <View key={c.n} style={styles.flex}><PressScale testID={`rush-chest-${c.n}`} accessibilityRole="button" accessibilityLabel={`${c.title} chest, ${c.n} diamonds`} disabled={c.claimed || !c.reached} onPress={() => void claim("rush", String(c.n), c.coins, c.n === 6 ? " · +1 streak freeze" : c.n === 10 ? " · +1 Blue diamond" : c.n === 15 ? " · +1 Gold diamond" : "")}
            style={[styles.chest, { borderColor: c.claimed ? colors.emerald : c.reached ? colors.gold : colors.hairline, backgroundColor: c.reached && !c.claimed ? colors.goldFill : undefined }]}>
            <Icon name={c.claimed ? "check" : c.reached ? "gem" : "lock"} size={16} color={c.claimed ? colors.emerald : c.reached ? colors.gold : colors.textTertiary} />
            <T variant="caption" numberOfLines={1}>{c.n}</T>
          </PressScale></View>
        ))}
      </View>
      <T variant="eyebrow" style={{ color: colors.sapphire, marginTop: 6 }}>Daily quests</T>
      {q.items.map((x) => (
        <View key={x.id} testID={`quest-${x.id}`} style={styles.row}>
          <View style={styles.flex}>
            <T variant="label" numberOfLines={2}>{x.title}</T>
            <T testID={`quest-${x.id}-progress`} variant="caption" tone="tertiary">{`${x.progress}/${x.goal} · ${x.coins} coins`}</T>
            <View style={[styles.track, { backgroundColor: colors.hairline }]}><View style={[styles.fill, { width: `${(100 * x.progress) / x.goal}%`, backgroundColor: x.done ? colors.emerald : colors.sapphire }]} /></View>
          </View>
          {x.claimed ? <T testID={`quest-${x.id}-claimed`} variant="caption" style={{ color: colors.emerald }}>Claimed ✓</T>
            : <PressScale testID={`quest-${x.id}-claim`} accessibilityRole="button" disabled={!x.done} onPress={() => void claim("quests", x.id, x.coins)} style={[styles.btn, { borderColor: x.done ? colors.gold : colors.hairline }]}>
              <T variant="caption" style={{ color: x.done ? colors.gold : colors.textTertiary }}>{x.done ? "Claim" : "Going"}</T>
            </PressScale>}
        </View>
      ))}
      {msg ? <T testID="daily-rewards-message" variant="callout" style={{ color: msg.ok ? colors.emerald : colors.ruby }}>{msg.text}</T> : null}
    </GlassCard>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 8 },
  row: { flexDirection: "row", alignItems: "center", gap: 10 },
  flex: { flex: 1, minWidth: 0 },
  chests: { flexDirection: "row", gap: 8 },
  chest: { width: "100%", minHeight: 52, borderWidth: 1, borderRadius: 14, alignItems: "center", justifyContent: "center", gap: 2 },
  track: { height: 5, borderRadius: 3, overflow: "hidden", marginTop: 4 },
  fill: { height: "100%" },
  btn: { minHeight: 40, minWidth: 84, borderWidth: 1, borderRadius: 12, alignItems: "center", justifyContent: "center", paddingHorizontal: 8 },
});
