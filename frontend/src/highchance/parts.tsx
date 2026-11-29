// The small parts of the High chance screens: the count (quick numbers and − / +), the mock's make-up with its time and
// marks, a short "Jald aa raha hai" note, and the one request that asks jeelive.ai for the mock.
import React, { useCallback, useEffect, useRef, useState } from "react";
import { StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";
import { uuid } from "@/src/api/client";
import { Icon, Press, T, buzz } from "@/src/components/ui";
import { RedTabs } from "@/src/components/RedTabs";
import { colors, space, subjectColor } from "@/src/theme";
import { Counts, SHORT, SUBJECTS, timeLabel, totalOf } from "@/src/choice/api";
import { HcAsk, HcBank, makeHcMock, mockMinutes, timeCapped } from "./api";

const STEPS = [-5, -1, 1, 5];

/** Quick numbers (only those that fit), then − 5, − 1, the count, + 1, + 5. A button rests when it cannot go that way. */
export function CountPicker({ id, value, least, most, quick, note, onChange }: { id: string; value: number; least: number; most: number; quick: number[]; note: string; onChange: (n: number) => void }) {
  const fits = quick.filter(n => n >= least && n <= most);
  const set = (n: number) => onChange(Math.max(least, Math.min(most, n)));
  const button = (by: number) => {
    const off = by < 0 ? value <= least : value >= most;
    return <Press key={by} testID={`${id}-${by < 0 ? "less" : "more"}${Math.abs(by)}`} disabled={off} onPress={() => set(value + by)}
      accessibilityLabel={`${Math.abs(by)} sawaal ${by < 0 ? "kam" : "zyada"}`} style={[styles.step, off && styles.stepOff]}>
      {Math.abs(by) === 1 ? <Icon name={by < 0 ? "minus" : "plus"} size={20} color={colors.onSurface} />
        : <T w="heavy" size={13}>{by < 0 ? "−5" : "+5"}</T>}
    </Press>;
  };
  return <View style={{ gap: space.md }}>
    {fits.length ? <RedTabs prefix={`${id}-quick`} value={String(value)} onChange={k => set(Number(k))} items={fits.map(n => ({ key: String(n), label: String(n) }))} /> : null}
    <View style={styles.stepper}>
      {STEPS.slice(0, 2).map(button)}
      <View style={styles.value}>
        <T testID={`${id}-value`} w="heavy" size={22}>{value}</T>
        <T size={11.5} color={colors.muted} numberOfLines={1}>{note}</T>
      </View>
      {STEPS.slice(2).map(button)}
    </View>
  </View>;
}

/** The mock subject by subject, then its whole count, time and marks. */
export function HcMakeup({ counts, bank, testID }: { counts: Counts; bank: HcBank; testID: string }) {
  const n = totalOf(counts);
  return <View testID={testID} style={styles.makeup}>
    {SUBJECTS.filter(s => counts[s]).map(s => <View key={s} testID={`${testID}-${s.toLowerCase()}`} style={styles.row}>
      <View style={[styles.dot, { backgroundColor: subjectColor(s) }]} />
      <T w="bold" size={14} style={{ flex: 1 }}>{SHORT[s]}</T>
      <T w="heavy" size={14}>{counts[s]} <T size={12} color={colors.muted}>sawaal</T></T>
    </View>)}
    <View style={[styles.row, styles.total]}>
      <T w="heavy" size={14} style={{ flex: 1 }}>Poora mock</T>
      <T testID={`${testID}-total`} w="heavy" size={14}>{n} <T size={12} color={colors.muted}>sawaal</T></T>
    </View>
    <View style={styles.row}>
      <T size={13} color={colors.custom_softText} style={{ flex: 1 }}>Time · marks</T>
      <T testID={`${testID}-time`} w="heavy" size={13}>{timeLabel(mockMinutes(counts, bank))} · {n * bank.marks.correct} marks</T>
    </View>
    {timeCapped(counts, bank) ? <T testID={`${testID}-capped`} size={12} color={colors.muted} style={{ lineHeight: 17 }}>Rule se time 3 ghante se zyada banta hai, isliye 3 ghante milte hain; sawaal utne hi rehte hain.</T> : null}
  </View>;
}

/** The rule under every mock: marks, and which questions come first. */
export const RULE = (bank: HcBank, n: number) => `Poore ${n * bank.marks.correct} marks. Sahi jawab +${bank.marks.correct}, galat ${bank.marks.wrong}, chhoda hua 0. Result, analysis aur solutions har paper ki tarah milenge.`;

/** A short note ("Jald aa raha hai") that goes by itself after a few seconds. */
export function useNote(): [string, (text: string) => void] {
  const [note, setNote] = useState("");
  useEffect(() => { if (!note) return; const t = setTimeout(() => setNote(""), 3600); return () => clearTimeout(t); }, [note]);
  const say = useCallback((text: string) => { buzz("warning"); setNote(text); }, []);
  return [note, say];
}

/** Asks jeelive.ai for the mock; one key for every retry of the same ask. Its page opens when it is made. */
export function useMakeMock(sample: boolean) {
  const router = useRouter();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const asked = useRef({ sig: "", key: "" });
  async function make(ask: HcAsk, done?: () => void) {
    if (busy) return;
    const sig = JSON.stringify(ask);
    if (asked.current.sig !== sig) asked.current = { sig, key: uuid() };
    setBusy(true); setError("");
    try {
      const id = await makeHcMock(ask, asked.current.key, sample);
      setBusy(false);
      done?.();
      router.push(`/set/${id}`);
    } catch (e: any) {
      setError(e?.message || "Mock ban nahi paaya. Dobara try karo.");
      setBusy(false);
    }
  }
  return { busy, error, setError, make };
}

const styles = StyleSheet.create({
  stepper: { flexDirection: "row", alignItems: "center", gap: 6 },
  step: { width: 44, height: 44, borderRadius: 22, borderWidth: 1, borderColor: colors.custom_cardLineStrong, backgroundColor: colors.custom_card, alignItems: "center", justifyContent: "center" },
  stepOff: { opacity: 0.4 },
  value: { flex: 1, minWidth: 0, alignItems: "center" },
  makeup: { gap: 10, padding: space.md, borderRadius: 16, borderWidth: 1, borderColor: colors.custom_cardLine, backgroundColor: colors.custom_cardRaised },
  row: { flexDirection: "row", alignItems: "center", gap: space.sm },
  total: { paddingTop: 10, borderTopWidth: 1, borderTopColor: colors.custom_cardLine },
  dot: { width: 8, height: 8, borderRadius: 4 },
});
