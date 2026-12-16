// Phase 43c (REQ-1087): moved from app/colleges/story/[id].tsx so the route can load it lazily.
// Phase 39b (REQ-944) / Phase 40: a college's stories, full screen over its cover (src/colleges/viewer). `s` opens that
// section; without it the viewer resumes at the first section with an unseen tab (REQ-975).
// Phase 42a (REQ-1012): the cover is light; the viewer opens once its first section and the next one are fetched, and
// each tab that comes to the front fetches its own section (if not here yet) and the next one (never more than that ahead).
// Opened at a section (`s`), the one before it is fetched too, so going back never waits. A section kept on the phone is
// shown at once and refreshed quietly; one that cannot be fetched shows the glass error with Retry.
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useCallback, useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";

import { College, loadSection, shownStories, storiesSeen, useCollege } from "@/src/colleges/api";
import { CollegeViewer } from "@/src/colleges/viewer/Viewer";
import { loadTabSeen, tabSeenListeners } from "@/src/colleges/viewer/seen";
import { useCoverBackdrop } from "@/src/background/Backdrop";
import { GlassError } from "@/src/kit/WaterKit";
import { story } from "@/src/theme";

/** Fetches `at` and the section after it (in the cover's story order). */
const near = (c: College, at: number) => Promise.all(shownStories(c).slice(Math.max(0, at), at + 2).map((s) => loadSection(c.id, s.key)));

function useSections(c: College | null, start?: string) {
  const [ready, setReady] = useState(false);
  const id = c?.id;
  useEffect(() => {
    if (!c) return;
    let live = true;
    void Promise.all([loadTabSeen(), storiesSeen()]).then(([, done]) => {
      const shown = shownStories(c);
      const unseen = shown.findIndex((s) => !done.includes(`${c.id}/${s.key}`)); // = the viewer's resume point (a story is seen when all its tabs are)
      const at = start ? shown.findIndex((s) => s.key === start) : unseen;
      return Promise.all([near(c, Math.max(0, at)), start && at > 0 ? loadSection(c.id, shown[at - 1].key) : null]);
    }).then(() => { if (live) setReady(true); });
    const on = (cid: string, tabId: string) => {
      if (cid !== c.id) return;
      const key = tabId.slice(0, tabId.lastIndexOf("-"));
      void near(c, shownStories(c).findIndex((s) => s.key === key)).catch(() => {});
    };
    tabSeenListeners.add(on);
    return () => { live = false; tabSeenListeners.delete(on); };
  }, [id, start]); // eslint-disable-line react-hooks/exhaustive-deps
  return ready;
}

export function StoryScreen() {
  useCoverBackdrop(); // Phase 43c: full screen and opaque: the root backdrop's orbs rest meanwhile
  const { id, s } = useLocalSearchParams<{ id: string; s?: string }>();
  const router = useRouter();
  const { c, error, retry } = useCollege(String(id ?? ""));
  const ready = useSections(c, s);
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace(`/colleges/${id}`); }, [router, id]);
  if (!c || !ready) return <View style={[styles.state, { backgroundColor: story.bg }]}>
    {error ? <GlassError textTestID="college-story-error" text={error} retry={{ label: "Retry", testID: "college-story-retry", onPress: retry }} /> : null}
  </View>;
  return <CollegeViewer c={c} start={s} onClose={close} />;
}

const styles = StyleSheet.create({ state: { flex: 1, justifyContent: "center", padding: 24 } });
