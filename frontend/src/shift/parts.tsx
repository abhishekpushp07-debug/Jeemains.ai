// The 2027 Jan Attempt screen's small parts: the countdown to the first shift, and a day of the timeline.
import React, { useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import { T } from "@/src/components/ui";
import { colors, space } from "@/src/theme";

const UNITS = ["DIN", "GHANTE", "MINUTE", "SECOND"];

/** Days, hours, minutes and seconds to `to` (unix seconds) by the phone's clock; nothing once it is reached, and then
 *  `onEnd` once (the screen shows the server's line and reads the session again). */
export function Countdown({ to, testID, onEnd }: { to: number; testID: string; onEnd: (to: number) => void }) {
  const [now, setNow] = useState(() => Date.now());
  const ended = useRef(0); // the moment whose end was told: a new `to` is told again
  useEffect(() => {
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, []);
  const left = Math.floor(to - now / 1000);
  useEffect(() => {
    if (left <= 0 && ended.current !== to) { ended.current = to; onEnd(to); }
  }, [left, to, onEnd]);
  if (left <= 0) return null;
  const parts = [Math.floor(left / 86400), Math.floor((left % 86400) / 3600), Math.floor((left % 3600) / 60), left % 60];
  return <View testID={testID} style={styles.count} accessibilityLabel={`${parts[0]} din ${parts[1]} ghante baaki`}>
    {parts.map((v, i) => <View key={UNITS[i]} style={styles.unit}>
      <T testID={`${testID}-${UNITS[i].toLowerCase()}`} w="heavy" size={24} color={colors.custom_royalMaroon} style={styles.digits}>{String(v).padStart(2, "0")}</T>
      <T w="bold" size={9} color={colors.custom_eyebrow} style={styles.unitWord}>{UNITS[i]}</T>
    </View>)}
  </View>;
}

/** One exam day: a dot on the timeline, its date, and "AAJ" when it is today in India. */
export function DayHead({ day, label, weekday, today }: { day: string; label: string; weekday: string; today: boolean }) {
  return <View testID={`shift-day-${day}-head`} style={styles.head}>
    <View style={[styles.dot, today && styles.dotToday]} />
    <T w="heavy" size={16}>{label}</T>
    <T size={12.5} color={colors.muted}>{weekday}</T>
    {today ? <View testID={`shift-day-${day}-today`} style={styles.today}><T w="heavy" size={10} color={colors.onBrandPrimary} style={styles.todayWord}>AAJ</T></View> : null}
  </View>;
}

const styles = StyleSheet.create({
  count: { flexDirection: "row", gap: space.sm },
  unit: { flex: 1, alignItems: "center", paddingVertical: 10, borderRadius: 14, backgroundColor: colors.custom_card, borderWidth: 1, borderColor: colors.custom_cardLine },
  digits: { fontVariant: ["tabular-nums"] },
  unitWord: { letterSpacing: 1.2, marginTop: 2 },
  head: { flexDirection: "row", alignItems: "center", gap: space.sm },
  dot: { width: 12, height: 12, borderRadius: 6, borderWidth: 2, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.surface },
  dotToday: { borderColor: colors.brandPrimary, backgroundColor: colors.brandPrimary },
  today: { paddingHorizontal: 8, height: 20, borderRadius: 10, justifyContent: "center", backgroundColor: colors.brandPrimary },
  todayWord: { letterSpacing: 1.4 },
});
