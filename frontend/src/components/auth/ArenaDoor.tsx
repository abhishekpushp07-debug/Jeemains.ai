import React from "react";
import { StyleSheet, View } from "react-native";
import { useAuth } from "@/src/auth";
import { Button, ErrorBox, Icon, Press, T } from "@/src/components/ui";
import { BrandMark } from "@/src/components/BrandMark";
import { AuthShell } from "@/src/components/auth/AuthShell";
import { QuizDoor } from "@/src/components/auth/QuizDoor";
import { OfflineDoor } from "@/src/offline/door";
import { WEB_DESKTOP } from "@/src/arenaMode";
import { arenaHomeUrl, websiteSignIn } from "@/src/api/client";
import { isRoomPath } from "@/src/rapid/social";
import { useCanSignIn } from "@/src/rapid/GuestDoor";
import { ARENA_NEET } from "@/src/witcircle/arenaExam";
import { colors, space } from "@/src/theme";

const SITE = ARENA_NEET ? "neetlive.ai" : "jeelive.ai";
const BRAND = SITE.toUpperCase();

/** The browser arena's sign-in screen (website contract v2, point 1): no number or PIN here. Play at once as a guest
 *  (Quiz), or sign in on the website and come straight back as yourself (point 12): jeelive.ai, or neetlive.ai for the
 *  NEET arena (src/witcircle/arenaExam.ts) once our server is joined to its sign-in (until then guests only). */
export function ArenaDoor({ next }: { next?: string }) {
  const { sessionError, checkSession } = useAuth();
  const can = useCanSignIn();
  const room = isRoomPath(next);
  const back = "/api/arena" + (room ? next : "/rapid");
  return <AuthShell testID="entry-screen">
    {WEB_DESKTOP ? <Press testID="entry-back-website" accessibilityRole="link" accessibilityLabel={`Back to ${SITE}`}
      onPress={() => window.location.assign(arenaHomeUrl())} style={styles.back}>
      <Icon name="arrow-left" size={18} color={colors.brandText} />
      <T testID="entry-back-website-label" size={13} w="bold" color={colors.brandText}>Back to {SITE}</T>
    </Press> : null}
    <View style={styles.intro}>
      {ARENA_NEET ? null : <BrandMark testID="entry-brand" />}
      <T testID="entry-eyebrow" size={11} w="bold" color={colors.brandText} style={styles.eyebrow}>{ARENA_NEET ? "NEET RAPID FIRE" : "RAPID FIRE · ONE ACCOUNT"}</T>
      <T testID="entry-title" size={30} w="heavy">{room ? "Take your seat." : ARENA_NEET ? "Play NEET Rapid Fire." : "Play Rapid Fire."}</T>
      <T testID="entry-description" size={14} color={colors.muted}>{!can
        ? "Play now as a guest: Physics, Chemistry, Botany aur Zoology ke cards."
        : room
        ? `Sign in on ${BRAND} to take your seat in this match, or play as a guest.`
        : `Play now as a guest, or sign in on ${BRAND} to put your own name on the leaderboard.`}</T>
    </View>
    <QuizDoor />
    {sessionError ? <ErrorBox testID="entry-session-error" error={sessionError} retry={checkSession} /> : null}
    {sessionError ? <OfflineDoor note="Internet nahi hai? Phone par rakhe cards se Rapid Fire khel sakte ho." /> : null}
    {can ? <>
      <Button testID="entry-website-signin" label={`Sign in on ${BRAND}`} icon="arrow-right" onPress={() => websiteSignIn("login", back)} />
      <Press testID="entry-website-signup" accessibilityRole="link" onPress={() => websiteSignIn("signup", back)} style={styles.link}>
        <T testID="entry-website-signup-label" size={13} w="bold" color={colors.brandText}>New here? Create your {BRAND} account</T>
      </Press>
    </> : null}
    <T testID="entry-sync-note" size={12} w="medium" color={colors.muted} style={styles.center}>{can
      ? "Your coins, diamonds, friends and gangs are the same as in the app."
      : "Apna naam, friends aur gangs app mein sign in karke milte hain."}</T>
  </AuthShell>;
}

const styles = StyleSheet.create({
  intro: { gap: space.sm }, eyebrow: { letterSpacing: 1.5, marginTop: space.sm }, center: { textAlign: "center" },
  link: { minHeight: 44, alignItems: "center", justifyContent: "center" },
  back: { flexDirection: "row", alignItems: "center", gap: space.xs, alignSelf: "flex-start", minHeight: 44, paddingRight: space.sm },
});
