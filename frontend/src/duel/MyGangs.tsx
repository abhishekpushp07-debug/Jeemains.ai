// "My gangs" on Gang & Friends (Phase 16): your gangs with record and online count, and "Start a gang".
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { StyleSheet, View } from "react-native";

import { useWho } from "@/src/duel/api";
import { EmblemBadge, GangItem, RecordLine } from "@/src/duel/gangs";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { Skeleton } from "@/src/kit/feedback";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function MyGangs() {
  const router = useRouter();
  const who = useWho();
  const { colors } = useTheme();
  const [items, setItems] = useState<GangItem[] | null>(null);
  useFocusEffect(useCallback(() => { void rf<{ items: GangItem[] }>("/gangs", who).then((r) => setItems(r.items)).catch(() => setItems((x) => x ?? [])); }, [who.token])); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <View testID="my-gangs" style={styles.wrap}>
      <View style={styles.between}>
        <T variant="headline">My gangs</T>
        <PressScale testID="gang-start" accessibilityRole="button" onPress={() => router.push("/rapid/gang/new")} style={[styles.start, { borderColor: colors.sapphire }]}>
          <Icon name="gang" size={15} color={colors.sapphire} /><T variant="label" style={{ color: colors.sapphire }}>Start a gang</T>
        </PressScale>
      </View>
      {items === null ? <Skeleton rows={1} height={64} testID="my-gangs-loading" /> : !items.length ? (
        <T testID="my-gangs-empty" variant="callout" tone="secondary">No gang yet. Start one with your friends, or open a gang invite link.</T>
      ) : items.map((g) => (
        <PressScale key={g.id} testID={`my-gang-${g.id}`} accessibilityRole="button" onPress={() => router.push({ pathname: "/rapid/gang/[gid]", params: { gid: g.id } })}>
          <GlassCard style={styles.row}>
            <EmblemBadge emblem={g.emblem} size={44} />
            <View style={styles.flex}>
              <T variant="label" numberOfLines={1}>{g.name}{g.leader ? " · Leader" : ""}</T>
              <T variant="caption" tone="tertiary" numberOfLines={1}>{g.kind === "batch" ? "Batch" : "Gang"} · {g.members} members · {g.online ?? 0} online</T>
            </View>
            <RecordLine r={g} />
          </GlassCard>
        </PressScale>
      ))}
    </View>
  );
}

const styles = StyleSheet.create({
  wrap: { gap: 10 },
  between: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" },
  start: { flexDirection: "row", alignItems: "center", gap: 6, minHeight: 40, paddingHorizontal: 12, borderRadius: 20, borderWidth: 1 },
  row: { flexDirection: "row", alignItems: "center", gap: 12, padding: 12 },
  flex: { flex: 1, minWidth: 0 },
});
