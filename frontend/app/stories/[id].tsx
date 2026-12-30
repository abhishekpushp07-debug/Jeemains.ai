// Phase 34b: one of Home's story rings, full screen (src/stories). Closing goes back to Home. The row is read once, so
// a change meanwhile never reorders the stories under the student's thumb. A link to a ring that has no story yet (or
// a mistyped one) goes to Home.
// Phase 138 (REQ-13801, 13806): opened without a chapter (Home's ring, the Formula screen), the chapter chooser comes first;
// `?chapter=<chapter id>` (a deep link) opens that chapter directly.
import { useLocalSearchParams, useRouter } from "expo-router";
import { PressClassic, RoundButton } from "@/src/glass/Glass";
import React, { useCallback, useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import type { Syllabus } from "@/src/match/ui/setup/subjects";
import { ringChapters, ringDoc, loadDoc, useStoriesRead } from "@/src/stories/api";
import { examOfRing, type Place, StoryChooser, storySubject, subjectOfRing } from "@/src/stories/chooser";
import { useTheme } from "@/src/theme";
import { T } from "@/src/type/Text";

import { encodePicks, uuid } from "@/src/rapid/api";
import { viewerRow, type Slide } from "@/src/stories/api";
import { loadSyllabus } from "@/src/witcards/data";
import { Viewer } from "@/src/stories/Viewer";

export default function StoryScreen() {
  const { id, chapter } = useLocalSearchParams<{ id: string; chapter?: string }>();
  const router = useRouter();
  useStoriesRead();
  const [stories, setStories] = useState(() => viewerRow(String(id)));
  const exam = examOfRing(String(id));
  const [syl, setSyl] = useState<Syllabus | null | undefined>(undefined);
  useEffect(() => { let live = true; void loadSyllabus(exam).then((v) => { if (live) setSyl(v); }); return () => { live = false; }; }, [exam]);
  const [tab, setTab] = useState(() => subjectOfRing(String(id)));
  const [picked, setPickedRaw] = useState<Place | null>(null);
  // the viewer's rings are read when a chapter is picked (the ring list is on the phone by then), so every subject's
  // rings are there for the strip and the sheet; the picked ring always is
  const setPicked = useCallback((p: Place) => {
    const row = viewerRow(String(id));
    if (!row.some((r) => r.id === p.ring)) { const [, subj, cls] = p.ring.split("-"); row.push({ id: p.ring, subject: storySubject(subj as never), cls: cls as "11" | "12", state: "live" }); }
    setStories(row);
    setPickedRaw(p);
  }, [id]);
  useEffect(() => { // a deep link's chapter: its ring's opening slide for that chapter, once the slides are on the phone
    if (!chapter || picked) return;
    void loadDoc(String(id)).then((d) => {
      const c = ringChapters(d ?? ringDoc(String(id))).find((x) => x.key === chapter);
      setPicked({ ring: String(id), at: c?.at ?? "" });
    });
  }, [chapter, id, picked, setPicked]);
  const ring = picked?.ring ?? String(id);
  const home = stories.findIndex((s) => s.id === id), k = stories.findIndex((s) => s.id === ring);
  const start = k >= 0 ? k : home;
  useEffect(() => { if (home < 0) router.replace("/home"); }, [home, router]);
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace("/home"); }, [router]);
  // "Is chapter ka Rapid Fire": a Solo Sprint on the slide's chapter, in the viewer's place (Back returns to Home).
  const rapid = useCallback((s: Slide) => {
    const exam = String(id).startsWith("neet-") ? "NEET" : "JEE";
    void loadSyllabus(exam).then((syl) => {
      let subject: string | null = null;
      for (const sub of syl?.subjects ?? []) for (const g of sub.groups ?? [{ classes: sub.classes ?? [] }]) for (const c of g.classes) {
        const hit = c.chapters.find((x) => x.id === s.chapter_id);
        if (hit) subject = hit.subject;
      }
      if (!subject) return;
      router.replace({ pathname: "/rapid/session", params: { exam, picks: encodePicks([{ subject, chapter: s.chapter_id ?? null }]), n: "30", r: uuid() } });
    });
  }, [id, router]);
  if (start < 0) return null;
  if (!picked) return chapter ? null : <Choose exam={exam} tab={tab} onTab={setTab} syl={syl} onPlace={setPicked} onClose={close} />;
  return <PressClassic.Provider value><Viewer key={stories.map((r) => r.id).join(",")} stories={stories} start={start} onClose={close} onRapid={rapid} initial={picked} syl={syl} onOutside={setPicked} /></PressClassic.Provider>;
}

/** The chooser before any card (full screen, the viewer's black). */
function Choose({ exam, tab, onTab, syl, onPlace, onClose }: { exam: "JEE" | "NEET"; tab: ReturnType<typeof subjectOfRing>; onTab: (t: ReturnType<typeof subjectOfRing>) => void;
  syl: Syllabus | null | undefined; onPlace: (p: Place) => void; onClose: () => void }) {
  const insets = useSafeAreaInsets();
  const { colors } = useTheme();
  return (
    <View testID="story-chooser-screen" style={[styles.root, { backgroundColor: colors.surface, paddingTop: insets.top + 8 }]}>
      <View style={styles.head}>
        <RoundButton testID="story-chooser-close" accessibilityLabel="Band karo" icon="chevronLeft" size={40} onPress={onClose} />
        <View style={{ flex: 1 }}>
          <T variant="eyebrow" style={{ color: colors.textTertiary }}>{`${exam} · WIT CARDS`}</T>
          <T variant="title" accessibilityRole="header" style={{ color: colors.text }}>Chapter chuno</T>
        </View>
      </View>
      <StoryChooser testID="story-chooser" exam={exam} tab={tab} onTab={onTab} syl={syl} onPlace={onPlace} bottomPad={insets.bottom + 16} />
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  head: { flexDirection: "row", alignItems: "center", gap: 12, paddingHorizontal: 16, paddingBottom: 4 },
});
