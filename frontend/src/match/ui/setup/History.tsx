// Phase 95 part 2 (REQ-9506): "Recent rounds" (the last 5) + "Your best" per selected chapter, in setup. v5 glass,
// compact, collapsible (the choice is remembered). Fetched once per setup open (src/match/state/history); the cached
// answer shows at once and offline. New players see a short empty state.
import { useEffect, useState } from "react";
import { Pressable, StyleSheet, View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { ago, bestFor, cachedHistory, type History, loadHistory } from "@/src/match/state/history";
import { Star } from "@/src/match/ui/game/HudV5";
import { useWorld } from "@/src/match/ui/World";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";

const OPEN_KEY = "match.history.open.v1";

export function HistoryCard({ chosen, names }: { chosen: string[]; names: Record<string, string> }) {
  const { token, guestId } = useAccount();
  const { colors } = useTheme(), w = useWorld();
  const [h, setH] = useState<History | null | undefined>(undefined);
  const [open, setOpen] = useState(true);
  const who = token ? `u:${token.length}` : guestId ?? "";
  useEffect(() => { void storage.getItem<boolean>(OPEN_KEY, true).then((v) => setOpen(v !== false)); }, []);
  useEffect(() => { // once per setup open (and once more if the guest id arrives after it)
    if (!who) return;
    let live = true;
    const me = { token, guestId };
    void cachedHistory(me).then((c) => { if (live && c) setH((x) => x ?? c); });
    void loadHistory(me).then(({ h: v }) => { if (live) setH((x) => v ?? x ?? null); });
    return () => { live = false; };
  }, [who]); // eslint-disable-line react-hooks/exhaustive-deps
  const flip = () => { const n = !open; setOpen(n); void storage.setItem(OPEN_KEY, n); };
  const rounds = h?.rounds ?? [];
  return (
    <GlassCard testID="match-history" radius={22} style={styles.card}>
      <Pressable testID="match-history-toggle" accessibilityRole="button" accessibilityState={{ expanded: open }} accessibilityLabel={open ? "Hide recent rounds" : "Show recent rounds"}
        onPress={flip} hitSlop={8} style={({ pressed }) => [styles.head, { opacity: pressed ? 0.7 : 1 }]}>
        <T variant="eyebrow" style={{ flex: 1, color: w.accentText, letterSpacing: 1.4 }}>{rounds.length ? `RECENT ROUNDS · ${rounds.length}` : "RECENT ROUNDS"}</T>
        <View style={{ transform: [{ rotate: open ? "-90deg" : "90deg" }] }}><Icon name="chevronRight" size={18} color={colors.textTertiary} /></View>
      </Pressable>
      {!open ? null : h === undefined ? <View testID="match-history-loading" style={[styles.ph, { backgroundColor: colors.hairline }]} />
        : !rounds.length ? <T testID="match-history-empty" variant="caption" tone="secondary">No rounds yet. Your last 5 rounds and your best scores show up here.</T>
        : rounds.map((r, i) => <Row key={r.session_id} i={i} title={r.chapter_titles.join(" + ") || "Match round"} level={r.level} stars={r.stars} score={r.score} when={ago(r.finished_at)} />)}
      {open && chosen.length ? <>
        <T variant="eyebrow" style={[styles.sub, { color: colors.textTertiary }]}>YOUR BEST</T>
        {chosen.slice(0, 5).map((id) => {
          const b = bestFor(h ?? null, id);
          return b ? <Row key={id} best={id} title={names[id] ?? b.chapter_titles.join(" + ")} level={b.level} stars={b.stars} score={b.score} when={ago(b.at)} />
            : <T key={id} testID={`match-best-none-${id}`} variant="caption" tone="secondary" numberOfLines={1}>{`${names[id] ?? "This chapter"}: no best yet`}</T>;
        })}
      </> : null}
    </GlassCard>
  );
}

function Row({ i, best, title, level, stars, score, when }: { i?: number; best?: string; title: string; level: number; stars: number; score: number; when: string }) {
  const { colors } = useTheme(), w = useWorld();
  const id = best ? `match-best-${best}` : `match-history-row-${i}`;
  return (
    <View testID={id} accessible accessibilityLabel={`${title}, level ${level}, ${stars} of 3 stars, score ${score}, ${when}`} style={styles.row}>
      <View style={{ flex: 1, minWidth: 0 }}>
        <T variant="label" numberOfLines={1} style={{ color: colors.text }}>{title}</T>
        <T variant="caption" tone="tertiary" numberOfLines={1}>{`L ${level}${when ? ` · ${when}` : ""}`}</T>
      </View>
      <View style={styles.stars}>{[1, 2, 3].map((n) => <Star key={n} on={stars >= n} size={13} />)}</View>
      <T testID={`${id}-score`} variant="headline" style={[styles.score, { color: w.deep }]}>{score.toLocaleString("en-US")}</T>
    </View>
  );
}

const styles = StyleSheet.create({
  card: { paddingHorizontal: 16, paddingVertical: 12, gap: 8 },
  head: { flexDirection: "row", alignItems: "center", minHeight: 32 },
  sub: { marginTop: 4 },
  row: { flexDirection: "row", alignItems: "center", gap: 10, minHeight: 40 },
  stars: { flexDirection: "row", gap: 1 },
  score: { minWidth: 52, textAlign: "right", fontVariant: ["tabular-nums"] },
  ph: { height: 40, borderRadius: 12, opacity: 0.6 },
});
