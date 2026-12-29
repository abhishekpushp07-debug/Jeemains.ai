// Phase 120b (REQ-12021..12027, Q-12003): the guest trial. Every feature works without sign-in; a guest's ACTIVE
// foreground time is counted on the phone (storage, per guest id) and on the server (/api/guest/trial/beat, by guest id),
// so a restart never resets it. At the server's GUEST_TRIAL_MINUTES (default 10, 0 = no limit, read at every foreground)
// a friendly full-screen gate asks for a free account (the existing number + PIN sign-up; merge_guest keeps progress).
// Never mid-round: RF and Match mark their rounds with useRoundActive and the gate waits for the results. Offline the
// guest keeps practising; the gate shows once the phone is online. Signed-in students never see it.
import NetInfo from "@react-native-community/netinfo";
import { usePathname, useRouter } from "expo-router";
import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { AppState, Platform, ScrollView, StyleSheet, View } from "react-native";
import Animated, { FadeIn } from "react-native-reanimated";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import { useAccount } from "@/src/account/AccountProvider";
import { LinkButton, PrimaryButton } from "@/src/account/ui";
import { GlassCard } from "@/src/glass/Glass";
import { Icon } from "@/src/icons/Icon";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { storage } from "@/src/utils/storage";
import { bootPart } from "@/src/net/bootstrap";

const API = `${process.env.EXPO_PUBLIC_BACKEND_URL}/api`;
const TICK_MS = 5000, BEAT_EVERY_S = 15;
const FREE = ["/entry", "/privacy", "/terms", "/forgot-pin", "/recovery-code", "/new-code", "/change-pin"]; // REQ-12024
const key = (g: string) => `trial.used.v1.${g}`;

// ---- rounds in play (RF / Match): the gate waits while any is on screen
let rounds = 0;
const subs = new Set<() => void>();
const bump = (d: number) => { rounds = Math.max(0, rounds + d); subs.forEach((f) => f()); };
const GRACE_MS = 10000; // the results stay readable for 10 s before the gate (iteration 105)
export function useRoundActive(on: boolean) {
  useEffect(() => { if (!on) return; bump(1); return () => { setTimeout(() => bump(-1), GRACE_MS); }; }, [on]);
}
const useRoundsOn = () => useSyncExternalStore((f) => { subs.add(f); return () => { subs.delete(f); }; }, () => rounds > 0, () => rounds > 0);

const mono = () => (globalThis.performance?.now ? globalThis.performance.now() : Date.now());
const foreground = () => AppState.currentState === "active" && (Platform.OS !== "web" || typeof document === "undefined" || document.visibilityState === "visible");

/** The counter: returns whether this guest's trial is over (null while unknown / not a guest / no limit). */
function useTrial(guestId: string | null, signedIn: boolean) {
  const [limit, setLimit] = useState<number | null>(null);
  const [used, setUsed] = useState(0);
  const usedRef = useRef(0), pending = useRef(0), last = useRef(mono());
  const on = !!guestId && !signedIn;
  useEffect(() => {
    if (!on) return;
    let alive = true;
    usedRef.current = 0; pending.current = 0; last.current = mono(); setUsed(0); // a new guest id starts from its own count
    const cfg = () => bootPart<{ guest_trial_minutes: number }>("config").then((b) => b ?? fetch(`${API}/app/config`).then((r) => r.json())).then((c) => { /* P133b: bootstrap first */ if (alive) setLimit(c.guest_trial_minutes > 0 ? c.guest_trial_minutes * 60 : 0); }).catch(() => {});
    const merge = (n: number) => { if (alive && n > usedRef.current) { usedRef.current = n; setUsed(n); void storage.setItem(key(guestId!), n); } };
    void storage.getItem<number>(key(guestId!), 0).then((n) => merge(Number(n) || 0));
    fetch(`${API}/guest/trial`, { headers: { "X-Guest-Id": guestId! } }).then((r) => r.json()).then((t) => merge(t.used_s ?? 0)).catch(() => {});
    void cfg();
    const beat = () => {
      const s = Math.min(120, Math.round(pending.current));
      fetch(`${API}/guest/trial/beat`, { method: "POST", headers: { "Content-Type": "application/json", "X-Guest-Id": guestId! }, body: JSON.stringify({ seconds: s, device_total: Math.round(usedRef.current) }) })
        .then((r) => r.json()).then((t) => { if (!alive) return; pending.current = Math.max(0, pending.current - s); merge(t.used_s ?? 0); }).catch(() => {}); // offline: kept for the next beat
    };
    const tick = () => {
      const now = mono(), d = Math.min(30, (now - last.current) / 1000); last.current = now;
      if (!foreground()) return;
      usedRef.current += d; pending.current += d;
      setUsed(Math.floor(usedRef.current)); void storage.setItem(key(guestId!), Math.floor(usedRef.current));
      if (pending.current >= BEAT_EVERY_S) beat();
    };
    const t = setInterval(tick, TICK_MS);
    const app = AppState.addEventListener("change", (s) => { last.current = mono(); if (s === "active") void cfg(); else if (pending.current >= 1) beat(); });
    return () => { alive = false; clearInterval(t); app.remove(); };
  }, [on, guestId]);
  return { over: on && !!limit && used >= limit, minutes: limit ? Math.round(limit / 60) : 0 };
}

function useOnline() {
  const [online, setOnline] = useState(true);
  useEffect(() => NetInfo.addEventListener((s) => setOnline(s.isConnected !== false)), []);
  return online;
}

export function TrialGate() {
  const { token, guestId, account } = useAccount();
  const { over, minutes } = useTrial(guestId, !!token || !!account);
  const busy = useRoundsOn();
  const online = useOnline();
  const path = usePathname();
  if (!over || busy || !online || FREE.some((p) => path.startsWith(p))) return null;
  return <Gate minutes={minutes} />;
}

function Gate({ minutes }: { minutes: number }) {
  const router = useRouter();
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  return (
    <Animated.View entering={FadeIn.duration(220)} testID="trial-gate" style={[StyleSheet.absoluteFill, { backgroundColor: colors.surface }]}>
      <ScrollView contentContainerStyle={[styles.body, { paddingTop: insets.top + 48, paddingBottom: insets.bottom + 24 }]}>
        <GlassCard testID="trial-gate-card" radius={28} style={styles.card}>
          <View style={[styles.badge, { backgroundColor: colors.goldFill, borderColor: colors.hairline }]}><Icon name="sparkle" size={22} color={colors.gold} /></View>
          <T testID="trial-gate-title" variant="title" accessibilityRole="header">Free account banao (30 sec)</T>
          <T testID="trial-gate-body" variant="body" tone="secondary">
            Tumhare free trial ke {minutes} minute poore ho gaye. Bas number aur 4-digit PIN se free account banao, koi OTP nahi, koi paisa nahi.
          </T>
          <View style={styles.keep}>
            <Icon name="check" size={16} color={colors.gold} />
            <T testID="trial-gate-keep" variant="callout" tone="secondary" style={{ flex: 1 }}>Tumhari saari progress saath rahegi: cards, Rapid Fire, Match rounds aur coins.</T>
          </View>
          <PrimaryButton testID="trial-gate-create" label="Free account banao" arrow onPress={() => router.push({ pathname: "/entry", params: { mode: "signup" } })} />
          <LinkButton testID="trial-gate-sign-in" label="Pehle se account hai? Sign in" onPress={() => router.push({ pathname: "/entry", params: { mode: "signin" } })} />
        </GlassCard>
        <View style={styles.links}>
          <LinkButton testID="trial-gate-forgot-pin" label="Forgot PIN?" onPress={() => router.push("/forgot-pin")} />
          <LinkButton testID="trial-gate-privacy" label="Privacy policy" onPress={() => router.push("/privacy")} />
          <LinkButton testID="trial-gate-terms" label="Terms of use" onPress={() => router.push("/terms")} />
        </View>
      </ScrollView>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  body: { flexGrow: 1, justifyContent: "center", paddingHorizontal: 20, width: "100%", maxWidth: 520, alignSelf: "center" },
  card: { padding: 24, gap: 14 },
  badge: { width: 48, height: 48, borderRadius: 24, borderWidth: 1, alignItems: "center", justifyContent: "center" },
  keep: { flexDirection: "row", gap: 10, alignItems: "flex-start" },
  links: { marginTop: 16, flexDirection: "row", flexWrap: "wrap", justifyContent: "center", gap: 8 },
});
