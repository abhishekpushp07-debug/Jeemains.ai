// Revision cards (REQ-262–263): the chapters holding the player's still-missed cards, most missed first. A tap starts
// a revision round of that chapter's cards (up to 30).
import { GlassError } from "@/src/kit/WaterKit";
import { useFocusEffect, useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { View } from "react-native";

import { useAccount } from "@/src/account/AccountProvider";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Skeleton } from "@/src/kit/feedback";
import { rf, uuid } from "@/src/rapid/api";
import { revLine } from "@/src/rapid/copy";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { Page } from "@/src/witcards/Page";

type Row = { chapter: string; chapter_id: string; misses: number; remaining: number; card_ids: string[] };

export default function Revision() {
  const { exam } = useLocalSearchParams<{ exam?: string }>();
  const ex = exam === "NEET" ? "NEET" : "JEE";
  const router = useRouter();
  const { colors } = useTheme();
  const { token, guestId } = useAccount();
  const [rows, setRows] = useState<Row[] | null>(null);
  const [failed, setFailed] = useState(false); // Phase 109 (REQ-10902): a failed load is an error card with Retry, not "nothing to recover"
  const load = useCallback(() => {
    if (!token && !guestId) return;
    setFailed(false);
    void rf<{ chapters: Row[] }>(`/revision?exam=${ex}`, { token, guestId }).then((r) => setRows(r.chapters)).catch(() => { setFailed(true); setRows((v) => v ?? []); });
  }, [ex, token, guestId]);
  useFocusEffect(load);
  return (
    <Page testID="revision-page" title="Revision cards" subtitle={`${ex} · cards you missed`}>
      {failed && !rows?.length ? <GlassError testID="revision-error" textTestID="revision-offline" text="Internet nahi mil raha. Net check karke Retry dabao." retry={{ label: "Retry", testID: "revision-retry", onPress: load }} />
        : <T testID="revision-summary" variant="callout" tone="secondary">{revLine(rows && { cards: rows.reduce((a, r) => a + r.remaining, 0), chapters: rows.length })}</T>}
      {rows === null ? <Skeleton rows={4} testID="revision-skeleton" /> : !rows.length ? null : rows.map((r) => (
        <PressScale key={r.chapter_id} testID={`revision-row-${r.chapter_id}`} accessibilityRole="button"
          onPress={() => router.push({ pathname: "/rapid/session", params: { exam: ex, mode: "revision", ids: r.card_ids.join(","), r: uuid() } })}>
          <GlassCard style={{ flexDirection: "row", alignItems: "center", gap: 12, padding: 14 }}>
            <View style={{ flex: 1, gap: 2 }}>
              <T variant="headline" numberOfLines={2}>{r.chapter}</T>
              <T testID={`revision-row-${r.chapter_id}-count`} variant="caption" tone="secondary">{r.remaining} card{r.remaining === 1 ? "" : "s"} to recover · {r.misses} miss{r.misses === 1 ? "" : "es"}</T>
            </View>
            <Icon name="chevronRight" size={16} color={colors.textSecondary} />
          </GlassCard>
        </PressScale>
      ))}
    </Page>
  );
}
