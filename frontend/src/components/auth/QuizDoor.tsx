import React, { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, View, useWindowDimensions } from "react-native";
import { useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { ErrorBox, Press, T } from "@/src/components/ui";
import { RapidGem } from "@/src/components/RapidGem";
import { GUEST_HOME } from "@/src/guestMode";
import { setArenaTab } from "@/src/rapid/social";
import { arena, colors, fx, radius, space } from "@/src/theme";
import { WC_EXAM } from "@/src/witcircle/shown";

const SUBJECT_LINE = WC_EXAM === "NEET" ? "Physics, Chemistry and Biology" : "Physics, Chemistry and Mathematics";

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
      accessibilityLabel={`Quiz. Challenge yourself in a pen-down fight of ${SUBJECT_LINE} concepts. No pen, only brain. Bina sign-in ke khelo.`}>
      {/* One frosted glass card (the owner, 9 Dec 2026, after the LiquidGlass look): colour behind a frosted pane, a white rim, a soft light on its upper
          half and a wide soft shadow under it. The shadow is on the key itself, whose base is solid (no dark patch through
          the glass on Android); the glass layers are drawn on top and never take a tap. */}
      <View testID="entry-quiz-card" style={styles.glass}>
        {/* What the glass is seen against: the brand's rose-to-royal wash and three soft colour orbs. */}
        <LinearGradient pointerEvents="none" colors={[colors.custom_quizBackFrom, colors.custom_quizBackTo]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
        <View pointerEvents="none" style={[styles.orb, styles.orbRuby]} />
        <View pointerEvents="none" style={[styles.orb, styles.orbRoyal]} />
        <View pointerEvents="none" style={[styles.orb, styles.orbTeal]} />
        <LinearGradient pointerEvents="none" colors={[colors.custom_quizGlassFrom, colors.custom_quizGlassTo]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
        <LinearGradient pointerEvents="none" colors={[colors.custom_quizGloss, colors.custom_clear]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.gloss} />
        <View style={[styles.content, narrow && styles.contentNarrow]}>
          {/* The tab bar's Quiz key as it stands on Home (the turning diamond and its glowing name on the ink-black dock),
              set in a thick soft rim of glass. */}
          <View style={styles.halo}>
            <View testID="entry-quiz-dock" style={styles.dock}>
              <RapidGem size={narrow ? 52 : 60} testID="entry-quiz-gem" />
              {/* Orange-gold with a soft glow, like the fire in the diamond above it (as on the tab bar). */}
              <T testID="entry-quiz-label" w="bold" size={13} numberOfLines={1} color={fx.ember} style={styles.label}>QUIZ</T>
            </View>
          </View>
          <View testID="entry-quiz-tab" style={styles.tab}>
            <T testID="entry-quiz-line" w="semibold" size={narrow ? 12 : 12.5} color={arena.tealOutline} style={styles.center}>{`Challenge yourself in a pen-down fight of ${SUBJECT_LINE} concepts.`}</T>
            <T testID="entry-quiz-motto" w="heavy" size={narrow ? 12.5 : 13} color={arena.tealOutline} style={[styles.center, styles.motto]}>NO PEN, ONLY BRAIN.</T>
          </View>
          {busy || wanted ? <ActivityIndicator testID="entry-quiz-busy" color={colors.brandPrimary} /> : null}
        </View>
      </View>
    </Press>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
}

const GLASS_RADIUS = 32;
const styles = StyleSheet.create({
  wrap: { gap: space.sm },
  press: { borderRadius: GLASS_RADIUS, backgroundColor: colors.custom_quizBase, shadowColor: colors.custom_quizShadow, shadowOpacity: 1,
    shadowRadius: 24, shadowOffset: { width: 0, height: 12 }, elevation: 6 },
  waiting: { opacity: 0.55 }, // the session check is still running: a tap now plays the moment it ends
  glass: { borderRadius: GLASS_RADIUS, borderWidth: 1.5, borderColor: colors.custom_quizRim, overflow: "hidden" },
  gloss: { position: "absolute", top: 0, left: 0, right: 0, height: "55%" },
  orb: { position: "absolute", width: 180, height: 180, borderRadius: 90 },
  orbRuby: { top: -70, left: -50, backgroundColor: colors.custom_quizOrbRuby },
  orbRoyal: { bottom: -80, right: -50, backgroundColor: colors.custom_quizOrbRoyal },
  orbTeal: { top: 30, right: -90, width: 150, height: 150, borderRadius: 75, backgroundColor: colors.custom_quizOrbTeal },
  content: { alignItems: "center", gap: space.md, padding: space.lg + 2 },
  contentNarrow: { padding: space.md + 2 },
  halo: { padding: 6, borderRadius: radius.lg + 6, borderWidth: 1, borderColor: colors.custom_quizHaloLine, backgroundColor: colors.custom_quizHalo },
  dock: { alignItems: "center", gap: 4, paddingTop: 10, paddingBottom: 8, paddingHorizontal: space.xl, borderRadius: radius.lg, backgroundColor: colors.custom_dock },
  label: { letterSpacing: 0.9, textShadowColor: fx.fire, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 6 },
  // A raised teal key, like the teal keys inside Rapid Fire; the deep teal words read clearly on it.
  tab: { alignSelf: "stretch", gap: 2, paddingVertical: 10, paddingHorizontal: space.md, borderRadius: radius.lg, backgroundColor: arena.teal,
    borderWidth: 1.5, borderColor: arena.tealOutline, borderBottomWidth: 4, borderBottomColor: arena.tealDeep },
  center: { textAlign: "center" }, motto: { letterSpacing: 1.2 },
});
