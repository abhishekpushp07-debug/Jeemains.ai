// Stories row (pockets q, w, x): one glass ring per subject and class (JEE 6, NEET 8), scrolling sideways at a fixed
// height like the reference app's row. Labels: subject on line 1, class on line 2. Phase 34b: a ring with a story opens
// it full screen (src/stories): turning boundary = slides still unread, grey and still = all read. A ring with no story
// yet keeps "Soon" and its note.
import { router, useIsFocused } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";

import { useDream } from "@/src/colleges/api";
import { COLLEGE_PHOTOS, Photo } from "@/src/colleges/parts";
import { STORIES_SOON_NOTE } from "@/src/exam/examCopy";
import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { StoryItem, StorySubject } from "@/src/home/homeConfig";
import { Icon, IconName } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import { StoryRing } from "@/src/objects/StoryRing";
import { radius, storyRing, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { hasContent, ringsKnown, ringsOf, isDone, useStoriesHome, useStoriesTick, warmStory } from "@/src/stories/api";
import { FormulaStar, RingGloss } from "@/src/stories/FormulaRings";
import { usePortal } from "@/src/match/state/portal";
import { MatchBubble } from "@/src/match/ui/portal/MatchBubble";
import { usePrefs } from "@/src/prefs/PrefsProvider";
import { BubbleFace, useAfterFirstPaint } from "@/src/witcards/SubjectArt";
import type { BubbleId } from "@/src/witcards/subjectArt";
import { afterPaint } from "@/src/kit/afterPaint";

const ICON: Record<StorySubject, IconName> = { Physics: "atom", Chemistry: "flask", Maths: "pi", Botany: "leaf", Zoology: "paw" };
// Pocket L2: the subject rings (both exams) wear the owner's water-bubble faces
const LATER: { id: BubbleId; name: string; icon: IconName; note?: string }[] = [{ id: "english", name: "English", icon: "book" }, { id: "lr", name: "LR", icon: "concept" }];
// Phase 109 (REQ-10905): NEET shows Match as "Soon" too (same ring, same tag, a friendly note), never a missing or broken entry
const NEET_LATER: typeof LATER = [{ id: "match", name: "Match", icon: "concept", note: "NEET Match jald aa raha hai. Tab tak Rapid Fire khelo!" }];
const BUBBLE: Record<StorySubject, BubbleId> = { Physics: "physics", Chemistry: "chemistry", Maths: "maths", Botany: "botany", Zoology: "zoology" };

/** `bleed` is the screen's side padding: the row scrolls edge to edge while its first ring lines up with the page. */
export function StoriesRow({ stories, width, bleed, dream = false }: { stories: StoryItem[]; width: number; bleed: number; dream?: boolean }) {
  const note = useNote();
  const { scheme } = useTheme();
  const running = useIsFocused(); // the boundaries turn only while Home is on screen
  useStoriesHome(stories, scheme === "dark" ? "navy" : "light");
  useStoriesTick();
  const col = Math.min(width / 4, 104); // the approved ring size; the fifth ring peeks in from the right (phase 103: capped, so a fold / tablet keeps the phone's spacing)
  const ring = Math.min(78, Math.floor(col - 8)); // Phase 141 (REQ-14104): larger soft circles
  const portal = usePortal("JEE"); // Phase 95: while the server switch is on for JEE, JEE's subject rings are Match portals
  const jee = (usePrefs().exam ?? "JEE") === "JEE";
  const portals = jee && portal.state !== "off";
  const neetPortal = usePortal("NEET"); // Phase 139 (iteration_150): NEET Match is on - its "Soon" ring becomes the Match bubble
  const neetOn = !jee && neetPortal.state !== "off";
  // L2: JEE's English and LR rings close the row ("Soon" until they have stories). They sit off screen at the row's end,
  // so they mount just after Home's first paint (the shine's ring count includes them from the start).
  const after = useAfterFirstPaint();
  const later = jee ? LATER : neetOn ? [] : NEET_LATER;
  // Phase 104: ⭐ Formula first, then Dream, then (JEE with the portal on / resting) ONE ∞ Match bubble in place of the
  // three portals, else the story rings; the shine visits them in that order (slot i of n)
  const subj = portals ? 1 : stories.length;
  const lead = 1 + (dream ? 1 : 0);
  const n = lead + subj + later.length + (neetOn ? 1 : 0);
  return (
    <ScrollView
      testID="home-stories-row"
      horizontal
      showsHorizontalScrollIndicator={false}
      style={[styles.row, { marginHorizontal: -bleed }]}
      contentContainerStyle={{ paddingHorizontal: bleed - 2, paddingTop: 7 }} /* phase 103: room for the corner Soon tag */
    >
      <FormulaBubble exam={jee ? "JEE" : "NEET"} col={col} ring={ring} running={running} slot={{ i: 0, n }} />
      {dream ? <DreamRing col={col} ring={ring} running={running} slot={{ i: 1, n }} /> : null}
      {portals ? <MatchBubble portal={portal} col={col} ring={ring} running={running} slot={{ i: lead, n }} /> : stories.map((s, k) => {
        const live = hasContent(s.id), done = live && isDone(s.id);
        return (
        <PressScale
          key={s.id}
          testID={`story-ring-${s.id}`}
          accessibilityRole="button"
          accessibilityLabel={live ? `${s.subject}, Class ${s.cls}. Story${done ? "" : ", nayi"}` : `${s.subject}, Class ${s.cls}. ${STORIES_SOON_NOTE}`}
          onPressIn={live ? () => warmStory(s.id, scheme === "dark" ? "navy" : "light") : undefined}
          onPress={() => { tapFeedback(); if (live) afterPaint(() => router.push(`/stories/${s.id}`)); else note(STORIES_SOON_NOTE); }}
          style={[styles.item, { width: col }]}
        >
          <View testID={live ? `story-ring-${s.id}-${done ? "seen" : "new"}` : undefined}>
            <StoryRing size={ring} running={running} seen={done} pearl={storyRing.tint[s.subject]} slot={{ i: k + lead, n }}>
              <BubbleFace testID={`story-ring-${s.id}-bubble`} id={BUBBLE[s.subject]} placeholder={<RingFace item={s} />} />
            </StoryRing>
            <RingGloss size={ring} />
            {live || !ringsKnown() ? null : <SoonTag />}
          </View>
          <T testID={`story-label-${s.id}`} variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{`${s.subject}\nClass ${s.cls}`}</T>
        </PressScale>
        );
      })}
      {neetOn ? <MatchBubble portal={neetPortal} col={col} ring={ring} running={running} slot={{ i: lead + subj, n }} /> : null}
      {after && later.map((l, j) => (
        <PressScale key={l.id} testID={`story-ring-${l.id}`} accessibilityRole="button" accessibilityLabel={`${l.name}. ${l.note ?? STORIES_SOON_NOTE}`}
          onPress={() => { tapFeedback(); note(l.note ?? STORIES_SOON_NOTE); }} style={[styles.item, { width: col }]}>
          <View>
            <StoryRing size={ring} running={running} pearl={storyRing.tint.Dream} slot={{ i: lead + subj + j, n }}>
              <BubbleFace testID={`story-ring-${l.id}-bubble`} id={l.id} placeholder={<View style={styles.face}><Icon name={l.icon} size={19} strokeWidth={2.2} color={scheme === "light" ? storyRing.iconLight.Dream : storyRing.icon.Dream} /></View>} />
            </StoryRing>
            <RingGloss size={ring} />
            <SoonTag />
          </View>
          <T testID={`story-label-${l.id}`} variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{`${l.name}\nSoon`}</T>
        </PressScale>
      ))}
    </ScrollView>
  );
}

/** Phase 104 (REQ-10406/10409): the ⭐ Formula bubble opens the Formula screen (every ring of the exam). The art is the
 *  generated star bubble (`formula`); the icon-kit star, gold → pink, is its placeholder and offline face. Calm grey and
 *  still once every ring of the exam has been read, the same rule as a story ring. */
function FormulaBubble({ exam, col, ring, running, slot }: { exam: "JEE" | "NEET"; col: number; ring: number; running: boolean; slot: { i: number; n: number } }) {
  const all = ringsOf(exam);
  const seen = all.length > 0 && all.every((r) => isDone(r.id));
  return (
    <PressScale testID="story-ring-formula" accessibilityRole="button" accessibilityLabel={`Formula. ${exam} ke saare formula stories`}
      onPress={() => { tapFeedback(); afterPaint(() => router.push("/formula")); }} style={[styles.item, { width: col }]}>
      <View testID={`story-ring-formula-${seen ? "seen" : "new"}`}>
        <StoryRing size={ring} running={running} seen={seen} pearl={storyRing.tint.Dream} slot={slot}>
          <BubbleFace testID="story-ring-formula-bubble" id="formula" placeholder={<View style={styles.face}><FormulaStar size={24} /></View>} />
        </StoryRing>
      </View>
      <T testID="story-label-formula" variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{"Formula\nClass 11 · 12"}</T>
    </PressScale>
  );
}

/** Phase 32 (REQ-823): the first ring is the student's Dream college: its photo, or "+ Dream" to pick one in Colleges. */
function DreamRing({ col, ring, running, slot }: { col: number; ring: number; running: boolean; slot: { i: number; n: number } }) {
  const { dream } = useDream();
  const light = useTheme().scheme === "light";
  const c = dream.college;
  const tag = c ? bubbleName(c.short, (c as { city?: string }).city) : "";
  const inner = ring - 6;
  const plus = <View style={styles.face}><Icon name="plus" size={20} strokeWidth={2.2} color={light ? storyRing.iconLight.Dream : storyRing.icon.Dream} /></View>;
  return (
    <PressScale
      testID="story-ring-dream"
      accessibilityRole="button"
      accessibilityLabel={c ? `Mera Dream: ${c.short}. Kholo` : "Dream college chuno"}
      onPress={() => { tapFeedback(); afterPaint(() => router.push(c ? `/colleges/${c.id}` : "/colleges")); }}
      style={[styles.item, { width: col }]}
    >
      <StoryRing size={ring} running={running} pearl={storyRing.tint.Dream} slot={slot}>
        {c && COLLEGE_PHOTOS ? <Photo pic={c.hero} style={{ width: inner, height: inner, borderRadius: inner / 2 }} testID="story-ring-dream-photo" />
          : <BubbleFace testID="story-ring-dream-bubble" id="dream" placeholder={plus} /* phase 104: the 3D arrow-in-target; phase 108: also once a college is chosen (its short name is the label) */ />}
      </StoryRing>
      <T testID="story-label-dream" variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{c ? `Mera Dream\n${tag}` : "+ Dream\nCollege"}</T>
    </PressScale>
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
  cls: { fontSize: 13, lineHeight: 16 },
  label: { textAlign: "center", height: 32, lineHeight: 16 },
  // phase 103: the corner of the ring (top right), clear of the bubble's name pill at the bottom
  tagWrap: { position: "absolute", top: -7, right: -12 },
  tag: { height: 17, paddingHorizontal: 7, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
  tagText: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4 },
});

/** Phase 109 (REQ-10911): a long short name fits the bubble's one label line ("IIT (BHU) Varanasi" → "IIT BHU"). */
export function bubbleName(short: string, city?: string): string {
  let t = short.replace(/[()]/g, "").replace(/\s+/g, " ").trim();
  if (t.length > 11 && city && t.toLowerCase().endsWith(city.toLowerCase()) && t.length > city.length + 2) t = t.slice(0, t.length - city.length).trim();
  return t;
}
