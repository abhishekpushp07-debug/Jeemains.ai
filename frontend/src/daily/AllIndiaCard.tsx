// The arena's All India card (REQ-428; the old app's AllIndiaCard.tsx) and the daily pop-up (REQ-429; DailyPopup.tsx).
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { Modal, Pressable, StyleSheet, View } from "react-native";

import { DailyStatus, grouped, hms, trio, useDailyLook, useEndsIn } from "@/src/daily/api";
import { DailyScene } from "@/src/daily/Scenes";
import { useWho } from "@/src/duel/api";
import { GlassCard, PressScale } from "@/src/glass/Glass";
import { GlossyCTA } from "@/src/kit/feedback";
import { rf } from "@/src/rapid/api";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

export function useDaily(exam: string) {
  const who = useWho();
  const [d, setD] = useState<DailyStatus | null>(null);
  useFocusEffect(useCallback(() => {
    if (!who.token && !who.guestId) return;
    let stop = false;
    const look = () => void rf<DailyStatus>(`/daily?exam=${exam}`, who).then((v) => { if (!stop) setD(v); }).catch(() => {});
    look();
    const t = setInterval(look, 8000);
    return () => { stop = true; clearInterval(t); };
  }, [exam, who.token, who.guestId])); // eslint-disable-line react-hooks/exhaustive-deps
  return d;
}

export function AllIndiaCard({ d }: { d: DailyStatus | null }) {
  const router = useRouter();
  const { colors } = useTheme();
  const look = useDailyLook();
  const left = useEndsIn(d?.ends_in);
  if (!d) return null;
  const you = d.you, total = d.total, t = trio(d.exam);
  const done = you.status === "done", on = you.status === "playing";
  const title = done ? (you.rank ? `#${grouped(you.rank)} in India` : "Done for today") : on ? "Your round is on" : "Play for #1 in India";
  const line = done ? `${you.correct}/${total} · ${grouped(d.players)} played today` : on ? `Card ${(you.i || 0) + 1} of ${total} · the clock is running`
    : `${total} ${t} cards · ${d.seconds} s each · ${d.players ? `${grouped(d.players)} played` : "be the first!"}`;
  const cta = done ? "SEE ALL INDIA BOARD" : on ? "CONTINUE" : "PLAY NOW";
  const champ = d.top[0] ? `Today’s #1: ${d.top[0].you ? "You" : d.top[0].name} · ${d.top[0].correct}/${total}`
    : d.yesterday[0] ? `Yesterday’s champion: ${d.yesterday[0].you ? "You" : d.yesterday[0].name} · ${d.yesterday[0].correct}/${total}` : null;
  return (
    <GlassCard testID="all-india-card" style={[styles.card, { borderColor: colors.gold }]}>
      <View style={styles.top}>
        <View style={styles.flex}>
          <T testID="all-india-kicker" variant="eyebrow" style={{ color: colors.gold }} numberOfLines={2}>ALL INDIA RAPID FIRE · TODAY</T>
          <View style={styles.chips}>
            <View style={[styles.chip, { borderColor: colors.ruby }]}><View style={[styles.dot, { backgroundColor: colors.ruby }]} /><T testID="all-india-live" variant="caption" style={{ color: colors.ruby }}>{`LIVE · ${grouped(d.players)}`}</T></View>
            <View style={[styles.chip, { borderColor: colors.hairline }]}><T testID="all-india-countdown" variant="caption" tone="secondary" style={{ fontVariant: ["tabular-nums"] }}>{hms(left)}</T></View>
          </View>
          <T testID="all-india-title" variant="title" numberOfLines={2}>{title}</T>
          <T testID="all-india-line" variant="caption" tone="secondary" numberOfLines={2}>{line}</T>
        </View>
        <PressScale testID="all-india-style" accessibilityRole="button" accessibilityLabel="Change style" onPress={() => router.push("/rapid/daily-styles")} style={styles.scene}>
          <DailyScene look={look} width={112} height={86} />
        </PressScale>
      </View>
      <GlossyCTA testID="all-india-cta" label={cta} icon="bolt" disabled={!d.ready && !done} onPress={() => router.push(done ? { pathname: "/rapid/daily", params: { tab: "board" } } : "/rapid/daily")} />
      {!d.ready && !done ? <T testID="all-india-not-ready" variant="caption" style={{ color: colors.ruby }}>Today&apos;s All India Rapid is not ready yet. Please try again in a minute.</T> : null}
      <View style={styles.foot}>
        {champ ? <T testID="all-india-champion" variant="caption" tone="tertiary" numberOfLines={2} style={styles.flex}>{champ}</T> : <View style={styles.flex} />}
        <PressScale testID="all-india-change-style" accessibilityRole="button" onPress={() => router.push("/rapid/daily-styles")} style={styles.link}><T variant="caption" style={{ color: colors.sapphire }}>Change style</T></PressScale>
      </View>
    </GlassCard>
  );
}

let shownOn = ""; // REQ-429: at most once a day per app session
export function DailyPopup({ d }: { d: DailyStatus | null }) {
  const router = useRouter();
  const { colors } = useTheme();
  const look = useDailyLook();
  const [open, setOpen] = useState(false);
  const due = !!d && d.ready && d.you.status !== "done" && shownOn !== d.day;
  useEffect(() => { if (due && d) { shownOn = d.day; setOpen(true); } }, [due]); // eslint-disable-line react-hooks/exhaustive-deps
  if (!d) return null;
  const on = d.you.status === "playing";
  return (
    <Modal visible={open} transparent animationType="fade" onRequestClose={() => setOpen(false)}>
      <View style={[styles.scrim, { backgroundColor: colors.dropShadow }]}>
        <Pressable testID="daily-popup-backdrop" accessibilityRole="button" accessibilityLabel="Close" onPress={() => setOpen(false)} style={StyleSheet.absoluteFill} />
        <GlassCard testID="daily-popup" style={[styles.pop, { backgroundColor: colors.surface, borderColor: colors.gold }]}>
          <DailyScene look={look} width={200} height={150} />
          <T testID="daily-popup-kicker" variant="eyebrow" style={{ color: colors.gold }}>TODAY’S BIG MATCH</T>
          <T testID="daily-popup-title" variant="title" style={styles.center}>{on ? "Finish what you started!" : "All India Rapid is live!"}</T>
          <T variant="callout" tone="secondary" style={styles.center}>{`Same ${d.total} ${trio(d.exam)} cards for all of India · ${grouped(d.players)} played`}</T>
          <View style={styles.row}>
            <PressScale testID="daily-popup-exit" accessibilityRole="button" onPress={() => setOpen(false)} style={[styles.exit, { borderColor: colors.hairline }]}><T variant="label" tone="secondary">EXIT</T></PressScale>
            <View style={styles.flex}><GlossyCTA testID="daily-popup-enter" label={on ? "CONTINUE" : "ENTER"} icon="bolt" onPress={() => { setOpen(false); router.push("/rapid/daily"); }} /></View>
          </View>
        </GlassCard>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  card: { padding: 16, gap: 12, borderWidth: 1 },
  top: { flexDirection: "row", gap: 8 },
  flex: { flex: 1, minWidth: 0 },
  chips: { flexDirection: "row", gap: 6, flexWrap: "wrap", marginVertical: 6 },
  chip: { flexDirection: "row", alignItems: "center", gap: 5, borderWidth: 1, borderRadius: 999, paddingHorizontal: 8, paddingVertical: 2 },
  dot: { width: 6, height: 6, borderRadius: 3 },
  scene: { width: 112, alignItems: "center", justifyContent: "center", flexShrink: 0 },
  foot: { flexDirection: "row", alignItems: "center", gap: 8 },
  link: { minHeight: 44, justifyContent: "center", paddingHorizontal: 4 },
  scrim: { flex: 1, alignItems: "center", justifyContent: "center", padding: 20 },
  pop: { width: "100%", maxWidth: 420, padding: 20, gap: 10, alignItems: "center", borderWidth: 1 },
  center: { textAlign: "center" },
  row: { flexDirection: "row", gap: 10, alignSelf: "stretch", marginTop: 6 },
  exit: { minHeight: 52, paddingHorizontal: 18, borderRadius: 16, borderWidth: 1, alignItems: "center", justifyContent: "center" },
});
