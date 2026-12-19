import React, { useCallback, useEffect, useState } from "react";
import { ActivityIndicator, StyleSheet, View, useWindowDimensions } from "react-native";
import { useRouter } from "expo-router";
import { LinearGradient } from "expo-linear-gradient";
import { useAuth } from "@/src/auth";
import { ErrorBox, Press, T } from "@/src/components/ui";
import { QUIZ_TONE, RapidGem } from "@/src/components/RapidGem";
import { GUEST_HOME, GUEST_RANK } from "@/src/guestMode";
import { setArenaTab } from "@/src/rapid/social";
import { arena, colors, fx, radius, space } from "@/src/theme";
import { WC_EXAM } from "@/src/witcircle/shown";

const SUBJECT_LINE = WC_EXAM === "NEET" ? "Physics, Chemistry and Biology" : "Physics, Chemistry and Mathematics";

type Door = "quiz" | "rank";
const DOORS: Door[] = ["quiz", "rank"];
const DOOR_TO = { quiz: GUEST_HOME, rank: GUEST_RANK } as const;
const QUIZ_SAYS = `Quiz. Challenge yourself in a pen-down fight of ${SUBJECT_LINE} concepts. No pen, only brain. Bina sign-in ke khelo.`;
// The sign-in screen's two portals say what a tap does (the owner, 17 Dec 2026: "Click to enter Quiz", "Click to enter Rank").
const ENTER_SAYS = { quiz: `Click to enter Quiz. ${QUIZ_SAYS}`, rank: "Click to enter Rank. Marks se apna rank, colleges aur cutoffs dekho. Bina sign-in ke." };

/** The sign-in screen's Quiz key (the owner, 7 Dec 2026): the tab bar's turning diamond (blue for JEE, red for NEET),
 *  the same Quiz name, and the game's line in a teal tab. One tap plays Rapid Fire at once as "Guest N", with no
 *  sign-up; signing in stays right below for the whole app.
 *  With `rank` (the app's sign-in and create-account screens; the owner, 17 Dec 2026): the same glass card with two
 *  portals side by side, Quiz's diamond and Rank's light-teal water droplet of light (the owner, 18 Dec 2026),
 *  everything else the same. Rank opens the Rank tab as the same "Guest N", also with no sign-up. The browser arena
 *  (Rapid Fire only) keeps the single Quiz card. */
export function QuizDoor({ rank = false }: { rank?: boolean }) {
  const { playAsGuest, ready } = useAuth();
  const router = useRouter();
  const narrow = useWindowDimensions().width < 360;
  const [busy, setBusy] = useState<Door | null>(null), [error, setError] = useState("");
  // A tap while the session check still runs is kept and opens the moment it ends (iteration 195: never a dead tap).
  const [wanted, setWanted] = useState<Door | null>(null);
  const open = useCallback(async (door: Door) => {
    if (busy) return;
    if (!ready) { setWanted(door); return; }
    setWanted(null); setBusy(door); setError("");
    try {
      await playAsGuest();
      if (door === "quiz") setArenaTab("arena"); // Quiz means play: the lobby, whichever arena tab was open before
      // Back to the lobby (or Rank) this sign-in screen was opened from (a guest's Sign in), or in its place when it stands alone.
      if (router.canDismiss()) router.dismissTo(DOOR_TO[door]);
      else router.replace(DOOR_TO[door]);
    } catch (e: any) {
      // The server's own words when this network has made too many guests this hour; else this portal's retry line.
      setError(door === "rank" && e?.status !== 429 ? "Rank abhi khul nahi saka. Retry dabao." : e?.message || "Quiz abhi shuru nahi ho saka. Retry dabao.");
    } finally { setBusy(null); }
  }, [busy, ready, playAsGuest, router]);
  useEffect(() => { if (ready && wanted) void open(wanted); }, [ready, wanted, open]);
  const gem = narrow ? 52 : 60;
  const waiting = !ready && !wanted; // the session check is still running: a tap now opens the moment it ends
  const spinner = busy || wanted ? <ActivityIndicator testID="entry-quiz-busy" color={colors.brandPrimary} /> : null;
  const line = (text: string, testID: string) => <T testID={testID} w="semibold" size={narrow ? 12 : 12.5} color={arena.tealOutline} style={styles.center}>{text}</T>;
  const motto = <T testID="entry-quiz-motto" w="heavy" size={narrow ? 12.5 : 13} color={arena.tealOutline} style={[styles.center, styles.motto]}>NO PEN, ONLY BRAIN.</T>;
  // One frosted glass card (the owner, 9 Dec 2026, after the LiquidGlass look): colour behind a frosted pane, a white rim,
  // a soft light on its upper half and a wide soft shadow under it. The shadow is on the card's base, which is solid (no
  // dark patch through the glass on Android); the glass layers are drawn on top and never take a tap.
  if (!rank) return <View style={styles.wrap}>
    <Press testID="entry-quiz" onPress={() => open("quiz")} disabled={!!busy} accessibilityRole="button" scaleTo={0.96} style={[styles.press, waiting && styles.waiting]}
      accessibilityLabel={QUIZ_SAYS}>
      <View testID="entry-quiz-card" style={styles.glass}>
        <GlassBack />
        <View style={[styles.content, narrow && styles.contentNarrow]}>
          <Dock door="quiz" size={gem} />
          <View testID="entry-quiz-tab" style={styles.tab}>
            {line(`Challenge yourself in a pen-down fight of ${SUBJECT_LINE} concepts.`, "entry-quiz-line")}
            {motto}
          </View>
          {spinner}
        </View>
      </View>
    </Press>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
  return <View style={styles.wrap}>
    <View testID="entry-doors" style={styles.press}>
      <View testID="entry-quiz-card" style={styles.glass}>
        <GlassBack />
        <View style={[styles.content, narrow && styles.contentNarrow]}>
          {/* Two portals, each its own key: Quiz plays Rapid Fire, Rank opens the Rank tab. */}
          <View style={[styles.doors, waiting && styles.waiting]}>
            {DOORS.map(door => <Press key={door} testID={`entry-${door}`} onPress={() => open(door)} disabled={!!busy} accessibilityRole="button" scaleTo={0.96}
              accessibilityLabel={ENTER_SAYS[door]} style={styles.portal}>
              <Dock door={door} size={gem} pair narrow={narrow} />
            </Press>)}
          </View>
          <View testID="entry-quiz-tab" style={styles.tab}>
            {line(`Quiz: challenge yourself in a pen-down fight of ${SUBJECT_LINE} concepts.`, "entry-quiz-line")}
            {line("Rank: marks se apna rank, colleges aur cutoffs.", "entry-rank-line")}
            {motto}
          </View>
          {spinner}
        </View>
      </View>
    </View>
    <ErrorBox testID="entry-quiz-error" error={error} />
  </View>;
}

/** What the glass is seen against (the brand's rose-to-royal wash and three soft colour orbs), then the frosted pane and its gloss. */
function GlassBack() {
  return <>
    <LinearGradient pointerEvents="none" colors={[colors.custom_quizBackFrom, colors.custom_quizBackTo]} start={{ x: 0, y: 0 }} end={{ x: 1, y: 1 }} style={StyleSheet.absoluteFill} />
    <View pointerEvents="none" style={[styles.orb, styles.orbRuby]} />
    <View pointerEvents="none" style={[styles.orb, styles.orbRoyal]} />
    <View pointerEvents="none" style={[styles.orb, styles.orbTeal]} />
    <LinearGradient pointerEvents="none" colors={[colors.custom_quizGlassFrom, colors.custom_quizGlassTo]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
    <LinearGradient pointerEvents="none" colors={[colors.custom_quizGloss, colors.custom_clear]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={styles.gloss} />
  </>;
}

/** A portal's key as the tab bar's Quiz key stands on Home: the turning diamond (or Rank's floating droplet) and its
 *  glowing name on the ink-black dock, set in a thick soft rim of glass. On the sign-in screen's two portals the name
 *  says "CLICK TO ENTER" above it. */
function Dock({ door, size, pair = false, narrow = false }: { door: Door; size: number; pair?: boolean; narrow?: boolean }) {
  const name = door === "rank" ? "RANK" : "QUIZ";
  return <View style={[styles.halo, pair && styles.haloPair]}>
    <View testID={`entry-${door}-dock`} style={[styles.dock, pair && styles.dockPair]}>
      <RapidGem size={size} tone={door === "rank" ? "drop" : QUIZ_TONE} testID={`entry-${door}-gem`} />
      {/* Orange-gold with a soft glow, like the fire in the diamond above it (as on the tab bar). */}
      {pair ? <T testID={`entry-${door}-label`} w="bold" size={narrow ? 9.5 : 10.5} numberOfLines={2} color={fx.ember} style={[styles.label, styles.enter]}>
        CLICK TO ENTER{"\n"}<T w="bold" size={13} color={fx.ember} style={styles.label}>{name}</T>
      </T> : <T testID={`entry-${door}-label`} w="bold" size={13} numberOfLines={1} color={fx.ember} style={styles.label}>{name}</T>}
    </View>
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
  // Two portals share the card's width evenly, on a 340 px phone too.
  doors: { flexDirection: "row", alignSelf: "stretch", gap: space.md },
  portal: { flex: 1, borderRadius: radius.lg + 6 },
  haloPair: { alignSelf: "stretch" }, dockPair: { paddingHorizontal: space.sm },
  enter: { textAlign: "center", letterSpacing: 0.5 },
  label: { letterSpacing: 0.9, textShadowColor: fx.fire, textShadowOffset: { width: 0, height: 0 }, textShadowRadius: 6 },
  // A raised teal key, like the teal keys inside Rapid Fire; the deep teal words read clearly on it.
  tab: { alignSelf: "stretch", gap: 2, paddingVertical: 10, paddingHorizontal: space.md, borderRadius: radius.lg, backgroundColor: arena.teal,
    borderWidth: 1.5, borderColor: arena.tealOutline, borderBottomWidth: 4, borderBottomColor: arena.tealDeep },
  center: { textAlign: "center" }, motto: { letterSpacing: 1.2 },
});
