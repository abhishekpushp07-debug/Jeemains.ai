// Stories row (pockets q, w, x): one glass ring per subject and class (JEE 6, NEET 8), scrolling sideways at a fixed
// height like the reference app's row. Labels: subject on line 1, class on line 2. Phase 34b: a ring with a story opens
// it full screen (src/stories): turning boundary = slides still unread, grey and still = all read. A ring with no story
// yet keeps "Soon" and its note.
import { LinearGradient } from "expo-linear-gradient";
import { router, useIsFocused } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";

import { useDream } from "@/src/colleges/api";
import { Photo } from "@/src/colleges/parts";
import { STORIES_SOON_NOTE } from "@/src/exam/examCopy";
import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { StoryItem, StorySubject } from "@/src/home/homeConfig";
import { Icon, IconName } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import { StoryRing } from "@/src/objects/StoryRing";
import { radius, storyRing, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { hasContent, isDone, useStoriesHome, useStoriesTick } from "@/src/stories/api";
import { usePortal } from "@/src/match/state/portal";
import { MatchPortals } from "@/src/match/ui/portal/PortalRings";
import { usePrefs } from "@/src/prefs/PrefsProvider";

const ICON: Record<StorySubject, IconName> = { Physics: "atom", Chemistry: "flask", Maths: "pi", Botany: "leaf", Zoology: "paw" };

/** `bleed` is the screen's side padding: the row scrolls edge to edge while its first ring lines up with the page. */
export function StoriesRow({ stories, width, bleed, dream = false }: { stories: StoryItem[]; width: number; bleed: number; dream?: boolean }) {
  const note = useNote();
  const { scheme } = useTheme();
  const running = useIsFocused(); // the boundaries turn only while Home is on screen
  useStoriesHome(stories, scheme === "dark" ? "navy" : "light");
  useStoriesTick();
  const col = width / 4; // the approved ring size; the fifth ring peeks in from the right
  const ring = Math.min(70, Math.floor(col - 10));
  const portal = usePortal("JEE"); // Phase 95: while the server switch is on for JEE, JEE's subject rings are Match portals
  const portals = (usePrefs().exam ?? "JEE") === "JEE" && portal.state !== "off";
  const n = (portals ? 3 : stories.length) + (dream ? 1 : 0), lead = dream ? 1 : 0; // the shine visits the rings in turn
  return (
    <ScrollView
      testID="home-stories-row"
      horizontal
      showsHorizontalScrollIndicator={false}
      style={[styles.row, { marginHorizontal: -bleed }]}
      contentContainerStyle={{ paddingHorizontal: bleed - 2 }}
    >
      {dream ? <DreamRing col={col} ring={ring} running={running} slot={{ i: 0, n }} /> : null}
      {portals ? <MatchPortals portal={portal} col={col} ring={ring} running={running} lead={lead} n={n} /> : stories.map((s, k) => {
        const live = hasContent(s.id), done = live && isDone(s.id);
        return (
        <PressScale
          key={s.id}
          testID={`story-ring-${s.id}`}
          accessibilityRole="button"
          accessibilityLabel={live ? `${s.subject}, Class ${s.cls}. Story${done ? "" : ", nayi"}` : `${s.subject}, Class ${s.cls}. ${STORIES_SOON_NOTE}`}
          onPress={() => { tapFeedback(); if (live) router.push(`/stories/${s.id}`); else note(STORIES_SOON_NOTE); }}
          style={[styles.item, { width: col }]}
        >
          <View testID={live ? `story-ring-${s.id}-${done ? "seen" : "new"}` : undefined}>
            <StoryRing size={ring} running={running} seen={done} pearl={storyRing.tint[s.subject]} slot={{ i: k + lead, n }}>
              <RingFace item={s} />
            </StoryRing>
            <RingGloss size={ring} />
            {live ? null : <SoonTag />}
          </View>
          <T testID={`story-label-${s.id}`} variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{`${s.subject}\nClass ${s.cls}`}</T>
        </PressScale>
        );
      })}
    </ScrollView>
  );
}

/** Phase 32 (REQ-823): the first ring is the student's Dream college: its photo, or "+ Dream" to pick one in Colleges. */
function DreamRing({ col, ring, running, slot }: { col: number; ring: number; running: boolean; slot: { i: number; n: number } }) {
  const { dream } = useDream();
  const light = useTheme().scheme === "light";
  const c = dream.college;
  const inner = ring - 6;
  return (
    <PressScale
      testID="story-ring-dream"
      accessibilityRole="button"
      accessibilityLabel={c ? `Mera Dream: ${c.short}. Kholo` : "Dream college chuno"}
      onPress={() => { tapFeedback(); router.push(c ? `/colleges/${c.id}` : "/colleges"); }}
      style={[styles.item, { width: col }]}
    >
      <StoryRing size={ring} running={running} pearl={storyRing.tint.Dream} slot={slot}>
        {c ? <Photo pic={c.hero} style={{ width: inner, height: inner, borderRadius: inner / 2 }} testID="story-ring-dream-photo" />
          : <View style={styles.face}><Icon name="plus" size={20} strokeWidth={2.2} color={light ? storyRing.iconLight.Dream : storyRing.icon.Dream} /></View>}
      </StoryRing>
      <T testID="story-label-dream" variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{c ? `Mera Dream\n${c.short}` : "+ Dream\nCollege"}</T>
    </PressScale>
  );
}

/** Phase 63a-WOW: the ring as a glass droplet: a specular cap over the top of the disc and a bright highlight dot. */
function RingGloss({ size }: { size: number }) {
  const d = size * 0.78, o = (size - d) / 2;
  return (
    <View pointerEvents="none" style={[styles.gloss, { left: o, top: o, width: d, height: d * 0.5, borderTopLeftRadius: d / 2, borderTopRightRadius: d / 2 }]}>
      <LinearGradient colors={["rgba(255,255,255,0.38)", "rgba(255,255,255,0)"]} start={{ x: 0, y: 0 }} end={{ x: 0, y: 1 }} style={StyleSheet.absoluteFill} />
      <View style={[styles.glint, { left: d * 0.2, top: d * 0.1 }]} />
    </View>
  );
}

function RingFace({ item }: { item: StoryItem }) {
  const { scheme } = useTheme(); // 36a2: deeper subject-tone icons on the light pearl; bright ones on navy's lucent glass
  return (
    <View style={styles.face}>
      <Icon name={ICON[item.subject]} size={19} strokeWidth={2.2} color={scheme === "light" ? storyRing.iconLight[item.subject] : storyRing.icon[item.subject]} />
      <T variant="caption" style={styles.cls}>{item.cls}</T>
    </View>
  );
}

function SoonTag() {
  const { colors } = useTheme();
  return (
    <View style={styles.tagWrap} pointerEvents="none">
      <View style={[styles.tag, { backgroundColor: colors.barFillStill, borderColor: colors.hairline }]}>
        <T variant="caption" tone="secondary" style={styles.tagText}>Soon</T>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexGrow: 0 },
  item: { alignItems: "center", gap: 10 },
  face: { alignItems: "center", gap: 1 },
  gloss: { position: "absolute", overflow: "hidden" },
  glint: { position: "absolute", width: 9, height: 5, borderRadius: 4, backgroundColor: "rgba(255,255,255,0.9)", transform: [{ rotate: "-32deg" }] },
  cls: { fontSize: 13, lineHeight: 16 },
  label: { textAlign: "center", height: 32, lineHeight: 16 },
  tagWrap: { position: "absolute", left: 0, right: 0, bottom: -7, alignItems: "center" },
  tag: { height: 17, paddingHorizontal: 7, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
  tagText: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4 },
});
