// A guest on the Rank tab (opened from the sign-in screen's Rank portal) is asked once to sign up or sign in (the owner,
// 17 Dec 2026): after a Rank tool's result has been on screen for 5 seconds, at most once a day for that guest, and
// nowhere but here. A student never sees it.
import React, { useCallback, useEffect, useRef, useState } from "react";
import { AppState, StyleSheet, View } from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { useAuth } from "@/src/auth";
import { useGuestMode } from "@/src/guestMode";
import { DSheet } from "@/src/components/design";
import { RapidGem } from "@/src/components/RapidGem";
import { Button, Press, T } from "@/src/components/ui";
import { space, useTheme } from "@/src/theme";
import { storage } from "@/src/utils/storage";
import { onRankResult } from "./api";

const LOOK_MS = 5000;
const key = (uid: string) => `rank.signup.nudge.v1.${uid}`;
/** Today in India ("2026-12-17"): the day the "once a day" counts by. */
const today = () => new Date().toLocaleDateString("en-CA", { timeZone: "Asia/Kolkata" });

export function RankNudge() {
  const guest = useGuestMode();
  const uid = useAuth().user?.id;
  const router = useRouter();
  const { colors } = useTheme();
  const [open, setOpen] = useState(false);
  const focused = useRef(false);
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const stop = () => { if (timer.current) clearTimeout(timer.current); timer.current = null; };
  // The 5 seconds count only while Rank is in front and the app is open.
  useFocusEffect(useCallback(() => { focused.current = true; return () => { focused.current = false; stop(); }; }, []));
  useEffect(() => { const sub = AppState.addEventListener("change", s => { if (s !== "active") stop(); }); return () => sub.remove(); }, []);
  useEffect(() => {
    if (!guest || !uid) return;
    const off = onRankResult(() => {
      if (!focused.current) return;
      stop(); // a newer result: its own 5 seconds
      timer.current = setTimeout(async () => {
        timer.current = null;
        if (!focused.current || AppState.currentState !== "active") return;
        if (await storage.getItem<string | null>(key(uid), null) === today()) return;
        if (!focused.current) return;
        await storage.setItem(key(uid), today());
        setOpen(true);
      }, LOOK_MS);
    });
    return () => { off(); stop(); };
  }, [guest, uid]);
  if (!guest) return null;
  const go = (mode: "signup" | "login") => {
    setOpen(false);
    router.push({ pathname: "/entry", params: { mode, next: "/rank" } }); // back to Rank after signing in
  };
  return <DSheet visible={open} onClose={() => setOpen(false)} testID="rank-nudge" scroll={false}>
    <View style={styles.body}>
      <RapidGem size={56} tone="target" testID="rank-nudge-gem" />
      <T testID="rank-nudge-title" w="heavy" size={20} style={styles.center}>Apna rank save karo</T>
      <T testID="rank-nudge-text" size={14} color={colors.muted} style={styles.center}>
        Account banao ya sign in karo: rank, colleges aur dream colleges ek jagah, app aur website dono par. Tests aur results bhi.
      </T>
    </View>
    <Button testID="rank-nudge-signup" label="Create account" icon="arrow-right" onPress={() => go("signup")} />
    <Button testID="rank-nudge-signin" label="Sign in" kind="ghost" color={colors.onSurface} style={[styles.outline, { borderColor: colors.custom_rankSilverMuted }]} onPress={() => go("login")} />
    <Press testID="rank-nudge-later" onPress={() => setOpen(false)} style={styles.later} accessibilityLabel="Abhi nahi">
      <T w="bold" size={13.5} color={colors.muted}>Abhi nahi</T>
    </Press>
  </DSheet>;
}

const styles = StyleSheet.create({
  body: { alignItems: "center", gap: space.sm, paddingTop: space.sm },
  center: { textAlign: "center" },
  later: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  outline: { borderWidth: 1.5 },
});
