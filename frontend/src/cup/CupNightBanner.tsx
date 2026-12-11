// The arena's Cup Night banner (REQ-398; the old app's CupNight.tsx) and the "Knockout Cup" entry.
import { useRouter } from "expo-router";
import { StyleSheet, View } from "react-native";

import { countdown, Night } from "@/src/cup/api";
import { useNight } from "@/src/cup/night";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

function banner(n: Night, now: number): { kicker: string; line: string; cta: string } {
  const l = (to: number) => countdown(to - now);
  if (n.status === "seating") return { kicker: "LIVE NOW", line: "Drawing tonight’s cups…", cta: "OPEN" };
  if (n.status === "seated" || now >= n.start_ts) {
    if (n.my_cup && n.cups.some((c) => c.mine && c.status === "live")) return { kicker: "YOUR CUP IS ON", line: "Your match is waiting. Go!", cta: "PLAY" };
    if (n.cups.length && n.cups.every((c) => c.status === "finished")) return { kicker: "CHAMPIONS CROWNED", line: `${n.cups.length} cup${n.cups.length === 1 ? "" : "s"} · ${n.count} students`, cta: "OPEN" };
    if (n.cups.length) return { kicker: "LIVE NOW", line: `${n.cups.length} cup${n.cups.length === 1 ? "" : "s"} · ${n.count} students`, cta: "WATCH" };
    return { kicker: `DAILY · ${n.time_label.toUpperCase()}`, line: `Next one in ${l(n.next_ts)}`, cta: "OPEN" };
  }
  if (n.joined) return { kicker: "YOU’RE IN ✓", line: `Starts in ${l(n.start_ts)} · ${n.count} in`, cta: "OPEN" };
  if (now >= n.doors_ts) return { kicker: "DOORS ARE OPEN", line: `Starts in ${l(n.start_ts)} · ${n.count} in`, cta: "JOIN" };
  return { kicker: `DAILY · ${n.time_label.toUpperCase()}`, line: `Doors open in ${l(n.doors_ts)} · ${n.doors_label}`, cta: "OPEN" };
}

export function CupNightBanner({ exam }: { exam: string }) {
  const router = useRouter();
  const { colors } = useTheme();
  const { n, now } = useNight(exam, 10000);
  if (!n) return null;
  const b = banner(n, now);
  const go = () => (b.cta === "PLAY" && n.my_cup ? router.push({ pathname: "/rapid/cup/[cid]", params: { cid: n.my_cup } }) : router.push("/rapid/cup/night"));
  return (
    <PressScale testID="cup-night-banner" accessibilityRole="button" accessibilityLabel={`Cup Night. ${b.kicker}. ${b.line}`} onPress={go}>
      <GlassCard style={[styles.tile, { borderColor: colors.gold }]}>
        <View style={[styles.badge, { backgroundColor: colors.goldFill, borderColor: colors.gold }]}><Icon name="crown" size={20} color={colors.gold} strokeWidth={1.4} filled /></View>
        <View style={styles.flex}>
          <T testID="cup-night-banner-kicker" variant="eyebrow" style={{ color: colors.gold }} numberOfLines={1}>{b.kicker}</T>
          <T variant="headline" numberOfLines={1}>Cup Night</T>
          <T testID="cup-night-banner-line" variant="caption" tone="secondary" numberOfLines={2}>{b.line}</T>
        </View>
        <View style={[styles.cta, { backgroundColor: colors.ctaFill, borderColor: colors.ctaRim }]}><T variant="label" style={{ color: colors.ctaLabel }}>{b.cta}</T></View>
      </GlassCard>
    </PressScale>
  );
}

export function KnockoutCupTile() {
  const router = useRouter();
  const { colors } = useTheme();
  return (
    <PressScale testID="rf-knockout-cup" accessibilityRole="button" accessibilityLabel="Knockout Cup. Win every round. Lift the cup." onPress={() => router.push("/rapid/cup")}>
      <GlassCard style={styles.tile}>
        <View style={[styles.badge, { backgroundColor: colors.goldFill, borderColor: colors.gold }]}><Icon name="trophy" size={20} color={colors.gold} strokeWidth={1.6} /></View>
        <View style={styles.flex}><T variant="headline" numberOfLines={1}>KNOCKOUT CUP</T><T variant="caption" tone="secondary" numberOfLines={2}>Win every round. Lift the cup. · 4 / 8 / 16 players · free</T></View>
        <Icon name="chevronRight" size={16} color={colors.textSecondary} />
      </GlassCard>
    </PressScale>
  );
}

const styles = StyleSheet.create({
  tile: { flexDirection: "row", alignItems: "center", gap: 14, padding: 16, borderWidth: 1 },
  flex: { flex: 1, minWidth: 0 },
  badge: { width: 46, height: 46, borderRadius: 23, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  cta: { minHeight: 40, minWidth: 64, paddingHorizontal: 12, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center", flexShrink: 0 },
});
