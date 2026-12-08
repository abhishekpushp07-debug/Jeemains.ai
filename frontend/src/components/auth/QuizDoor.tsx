import React, { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, View, useWindowDimensions } from "react-native";
import { useRouter } from "expo-router";
import { useAuth } from "@/src/auth";
import { ErrorBox, Press, T } from "@/src/components/ui";
import { RapidGem } from "@/src/components/RapidGem";
import { GUEST_HOME } from "@/src/guestMode";
import { setArenaTab } from "@/src/rapid/social";
import { arena, colors, fx, radius, space } from "@/src/theme";

/** The sign-in screen's Quiz key (the owner, 7 Dec 2026): the tab bar's turning blue diamond, the same Quiz name, and
 *  the game's line in a teal tab. One tap plays Rapid Fire at once as "Guest N", with no sign-up; signing in stays
 *  right below for the whole app. */
export function QuizDoor() {
  const { playAsGuest, ready } = useAuth();
  const router = useRouter();
  const narrow = useWindowDimensions().width < 360;
  const [busy, setBusy] = useState(false), [error, setError] = useState("");
  // A tap while the session check still runs is kept and plays the moment it ends (iteration 195: never a dead tap).
  const [wanted, setWanted] = useState(false);
  const play = useCallback(async () => {
    if (busy) return;
    if (!ready) { setWanted(true); return; }
    setWanted(false); setBusy(true); setError("");
    try {
      await playAsGuest();
      setArenaTab("arena"); // Quiz means play: the lobby, whichever arena tab was open before
      // Back to the lobby this sign-in screen was opened from (a guest's Sign in), or in its place when it stands alone.
      if (router.canDismiss()) router.dismissTo(GUEST_HOME);
      else router.replace(GUEST_HOME);
    } catch (e: any) { setError(e?.message || "Quiz abhi shuru nahi ho saka. Retry dabao."); }
    finally { setBusy(false); }
  }, [busy, ready, playAsGuest, router]);
  useEffect(() => { if (ready && wanted) void play(); }, [ready, wanted, play]);
  return <View style={styles.wrap}>
    <Press testID="entry-quiz" onPress={play} disabled={busy} accessibilityRole="button" scaleTo={0.96} style={[styles.press, !ready && !wanted && styles.waiting]}
      accessibilityLabel="Quiz. Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts. No pen, only brain. Bina sign-in ke khelo.">
      {/* The tab bar's Quiz key as it stands on Home: the turning diamond and its glowing name on the ink-black dock. */}
      <View testID="entry-quiz-dock" style={styles.dock}>
        <RapidGem size={narrow ? 52 : 60} testID="entry-quiz-gem" />
        {/* Orange-gold with a soft glow, like the fire in the diamond above it (as on the tab bar). */}
        <T testID="entry-quiz-label" w="bold" size={13} numberOfLines={1} color={fx.ember} style={styles.label}>QUIZ</T>
      </View>
      <View testID="entry-quiz-tab" style={styles.tab}>
        <T testID="entry-quiz-line" w="semibold" size={narrow ? 12 : 12.5} color={arena.tealOutline} style={styles.center}>Challenge yourself in a pen-down fight of Physics, Chemistry and Mathematics concepts.</T>
        <T testID="entry-quiz-motto" w="heavy" size={narrow ? 12.5 : 13} color={arena.tealOutline} style={[styles.center, styles.motto]}>NO PEN, ONLY BRAIN.</T>
      </View>
      {busy || wanted ? <ActivityIndicator testID="entry-quiz-busy" color={colors.brandPrimary} /> : null}
    </Press>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
}

const styles = StyleSheet.create({
  wrap: { gap: space.sm },
  press: { alignItems: "center", gap: 8, paddingVertical: space.xs },
  waiting: { opacity: 0.55 }, // the session check is still running: a tap now plays the moment it ends
  dock: { alignItems: "center", gap: 4, paddingTop: 10, paddingBottom: 8, paddingHorizontal: space.xl, borderRadius: radius.lg, backgroundColor: colors.custom_dock },
  label: { letterSpacing: 0.9, textShadowColor: fx.fire, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 6 },
  // A raised teal key, like the teal keys inside Rapid Fire; the deep teal words read clearly on it.
  tab: { alignSelf: "stretch", gap: 2, paddingVertical: 10, paddingHorizontal: space.md, borderRadius: radius.lg, backgroundColor: arena.teal,
    borderWidth: 1.5, borderColor: arena.tealOutline, borderBottomWidth: 4, borderBottomColor: arena.tealDeep },
  center: { textAlign: "center" }, motto: { letterSpacing: 1.2 },
});
