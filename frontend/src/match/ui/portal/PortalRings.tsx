// Phase 95 (REQ-9501/9504/9509/9510): the JEE Home rings as Match portals - one glossy droplet ring per JEE subject, in
// the same ring size and place as the Stories rings (StoriesRow swaps them in only while the server switch is on for
// JEE). The band is the subject's candy colours, the face Match's light-teal JEE world, the subject icon, and a level
// badge (the lowest remembered level among that subject's chapters, or "New"). A subject with 0 sets is a calm grey
// "Coming soon" ring (not tappable); API down with the switch cached on, or an empty catalog: "Resting".
import { LinearGradient } from "expo-linear-gradient";
import { router } from "expo-router";
import { useEffect, useMemo } from "react";
import { StyleSheet, Text, View } from "react-native";

import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { Icon, type IconName } from "@/src/icons/Icon";
import { useLevels } from "@/src/match/state/levels";
import { schedulePrefetch, type Portal, type PortalSubject } from "@/src/match/state/portal";
import { useNote } from "@/src/note/Note";
import { StoryRing } from "@/src/objects/StoryRing";
import { fonts, radius, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { BubbleFace } from "@/src/witcards/SubjectArt";
import type { BubbleId } from "@/src/witcards/subjectArt";
import { ResumePrompt } from "./ResumePrompt";

export const RESTING_NOTE = "Match is resting — try again soon";
const SUBJECTS: { id: PortalSubject; name: string; icon: IconName; prefix: string; band: readonly string[]; ink: string }[] = [
  { id: "physics", name: "Physics", icon: "atom", prefix: "jee-phy-", band: ["#4F75F3", "#17C6C2", "#2B45CC"], ink: "#1E3AA8" },
  { id: "chemistry", name: "Chemistry", icon: "flask", prefix: "jee-chem-", band: ["#EE3FA2", "#FF8C2E", "#B25AEE"], ink: "#9A1563" },
  { id: "maths", name: "Maths", icon: "pi", prefix: "jee-math", band: ["#B25AEE", "#A6D52F", "#7E30CB"], ink: "#6A26AE" },
];
const FACE = ["#F7FFFE", "#C6EFE9"] as const; // Match v5's light-teal JEE world

export function MatchPortals({ portal, col, ring, running, lead, n }: { portal: Portal; col: number; ring: number; running: boolean; lead: number; n: number }) {
  const note = useNote();
  const { levels } = useLevels();
  const low = useMemo(() => Object.fromEntries(SUBJECTS.map((s) => {
    const ls = Object.entries(levels).filter(([k]) => k.startsWith(s.prefix)).map(([, v]) => v.level);
    return [s.id, ls.length ? Math.min(...ls) : null];
  })) as Record<PortalSubject, number | null>, [levels]);
  const recent = useMemo(() => Object.entries(levels).sort((a, b) => b[1].at - a[1].at).slice(0, 3).map(([k]) => k), [levels]);
  const on = portal.state === "on";
  useEffect(() => (on ? schedulePrefetch((c) => import("@/src/match/state/api").then((m) => m.loadPack(c)), recent, () => import("@/src/witcards/data").then((m) => m.loadSyllabus("JEE"))) : undefined), [on, recent]);
  return (
    <>
      {SUBJECTS.map((s, k) => {
        const sets = portal.sets[s.id] ?? 0, soon = sets <= 0 && portal.state !== "resting", resting = portal.state === "resting";
        const badge = soon ? "Soon" : resting ? "Resting" : low[s.id] ? `L ${low[s.id]}` : "New";
        const tap = () => {
          tapFeedback();
          if (soon) { note(`${s.name} Match is coming soon`); return; }
          if (resting && portal.reason === "empty") { note(RESTING_NOTE); return; }
          router.push({ pathname: "/match", params: { subject: s.id } }); // offline + cached on: setup, for offline practice
        };
        const state = soon ? "soon" : resting ? "resting" : "on";
        return (
          <PressScale key={s.id} testID={`match-portal-${s.id}`} accessibilityRole="button" accessibilityState={{ disabled: soon }}
            accessibilityLabel={soon ? `${s.name} Match, coming soon` : resting ? `${s.name} Match. ${RESTING_NOTE}` : `${s.name} Match, ${low[s.id] ? `level ${low[s.id]}` : "new"}. Open`}
            onPress={tap} style={[styles.item, { width: col }]}>
            <View testID={`match-portal-${s.id}-${state}`}>
              <StoryRing size={ring} running={running} seen={soon || resting} colorsOf={s.band} face={FACE} slot={{ i: k + lead, n }}>
                {/* Pocket L2: the face is the owner's water bubble; the icon is its still placeholder (and offline) */}
                <BubbleFace testID={`match-portal-${s.id}-bubble`} id={s.id as BubbleId /* SUBJECTS are JEE's three */} placeholder={<Icon name={s.icon} size={21} strokeWidth={2.3} color={soon || resting ? "#7C8F94" : s.ink} />} />
              </StoryRing>
              <View pointerEvents="none" style={[styles.gloss, { left: ring * 0.11, top: ring * 0.11, width: ring * 0.78, height: ring * 0.39, borderTopLeftRadius: ring, borderTopRightRadius: ring }]}>
                <LinearGradient colors={GLOSS} style={StyleSheet.absoluteFill} />
              </View>
              <Badge testID={`match-portal-${s.id}-badge`} text={badge} quiet={soon || resting} />
            </View>
            <T testID={`match-portal-${s.id}-label`} variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{`${s.name}\n${soon ? "Coming soon" : "Match"}`}</T>
          </PressScale>
        );
      })}
      {portal.state !== "off" ? <ResumePrompt where="home" /> : null}
    </>
  );
}

function Badge({ text, quiet, testID }: { text: string; quiet: boolean; testID: string }) {
  const { colors } = useTheme();
  return (
    <View style={styles.badgeWrap} pointerEvents="none">
      {quiet ? <View style={[styles.badge, { backgroundColor: colors.barFillStill, borderColor: colors.hairline }]}><Text testID={testID} allowFontScaling={false} style={[styles.badgeT, { color: colors.textSecondary }]}>{text}</Text></View>
        : <LinearGradient colors={["#0E9A9A", "#05656B"]} start={{ x: 0.5, y: 0 }} end={{ x: 0.5, y: 1 }} style={[styles.badge, styles.badgeOn]}>
          <Text testID={testID} allowFontScaling={false} style={[styles.badgeT, styles.badgeTOn]}>{text}</Text>
        </LinearGradient>}
    </View>
  );
}

const GLOSS = ["rgba(255,255,255,0.55)", "rgba(255,255,255,0)"] as const;
const styles = StyleSheet.create({
  item: { alignItems: "center", gap: 10 },
  gloss: { position: "absolute", overflow: "hidden" },
  label: { textAlign: "center", height: 32, lineHeight: 16 },
  badgeWrap: { position: "absolute", left: 0, right: 0, bottom: -7, alignItems: "center" },
  badge: { height: 18, minWidth: 30, paddingHorizontal: 7, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center", alignItems: "center" },
  badgeOn: { borderColor: "#FFFFFF" },
  badgeT: { fontSize: 10.5, lineHeight: 13, fontFamily: fonts.bold, letterSpacing: 0.3 },
  badgeTOn: { color: "#FFFFFF" },
});
