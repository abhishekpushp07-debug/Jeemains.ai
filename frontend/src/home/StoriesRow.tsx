// Stories row (pockets q, w, x): one glass ring per subject and class (JEE 6, NEET 8), scrolling sideways at a fixed
// height like the reference app's row. Labels: subject on line 1, class on line 2. Phase 34b: a ring with a story opens
// it full screen (src/stories): turning boundary = slides still unread, grey and still = all read. A ring with no story
// yet keeps "Soon" and its note.
import { router, useIsFocused } from "expo-router";
import { ScrollView, StyleSheet, View } from "react-native";

import { useDream } from "@/src/colleges/api";
import { Photo } from "@/src/colleges/parts";
import { STORIES_SOON_NOTE } from "@/src/exam/examCopy";
import { PressScale, tapFeedback } from "@/src/glass/Glass";
import { StoryItem, StorySubject } from "@/src/home/homeConfig";
import { Icon, IconName } from "@/src/icons/Icon";
import { useNote } from "@/src/note/Note";
import { GlassRing } from "@/src/objects/GlassObjects";
import { radius, useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";
import { hasContent, isDone, useStoriesHome, useStoriesTick } from "@/src/stories/api";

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
  return (
    <ScrollView
      testID="home-stories-row"
      horizontal
      showsHorizontalScrollIndicator={false}
      style={[styles.row, { marginHorizontal: -bleed }]}
      contentContainerStyle={{ paddingHorizontal: bleed - 2 }}
    >
      {dream ? <DreamRing col={col} ring={ring} running={running} /> : null}
      {stories.map((s) => {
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
            <GlassRing size={ring} running={running} seen={done}>
              <RingFace item={s} />
            </GlassRing>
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
function DreamRing({ col, ring, running }: { col: number; ring: number; running: boolean }) {
  const { colors } = useTheme();
  const { dream } = useDream();
  const c = dream.college;
  const inner = Math.round(ring * 0.8);
  return (
    <PressScale
      testID="story-ring-dream"
      accessibilityRole="button"
      accessibilityLabel={c ? `Mera Dream: ${c.short}. Kholo` : "Dream college chuno"}
      onPress={() => { tapFeedback(); router.push(c ? `/colleges/${c.id}` : "/colleges"); }}
      style={[styles.item, { width: col }]}
    >
      <GlassRing size={ring} running={running}>
        {c ? <Photo pic={c.hero} style={{ width: inner, height: inner, borderRadius: inner / 2 }} testID="story-ring-dream-photo" />
          : <View style={styles.face}><Icon name="plus" size={18} color={colors.iconMuted} /></View>}
      </GlassRing>
      <T testID="story-label-dream" variant="caption" tone="secondary" numberOfLines={2} style={[styles.label, { width: col - 4 }]}>{c ? `Mera Dream\n${c.short}` : "+ Dream\nCollege"}</T>
    </PressScale>
  );
}

function RingFace({ item }: { item: StoryItem }) {
  const { colors } = useTheme();
  return (
    <View style={styles.face}>
      <Icon name={ICON[item.subject]} size={15} color={colors.iconMuted} />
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
  tagWrap: { position: "absolute", left: 0, right: 0, bottom: -7, alignItems: "center" },
  tag: { height: 17, paddingHorizontal: 7, borderRadius: radius.pill, borderWidth: 1, justifyContent: "center" },
  tagText: { fontSize: 10, lineHeight: 12, letterSpacing: 0.4 },
});
