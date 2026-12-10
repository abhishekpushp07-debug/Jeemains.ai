import React, { useCallback, useEffect, useState } from "react";
import { Platform } from "react-native";
import { useLocalSearchParams, useRouter } from "expo-router";
import { Viewer } from "@/src/stories/Viewer";
import { useStories } from "@/src/stories/config";
import { editionNow } from "@/src/stories/edition";
import type { SlideAction } from "@/src/stories/slides";
import { setArenaTab } from "@/src/rapid/social";

type Router = ReturnType<typeof useRouter>;

// Back to Home's tabs with one of them in front (never a second copy of the tabs). On the web one step (close + tab)
// made the browser replace Home's history entry with the tab's, so the browser's Back then left the app: there the story
// closes first and the tab opens once the browser is back on Home, so Back returns to Home.
function toTab(router: Router, to: any) {
  if (Platform.OS !== "web" || !router.canGoBack()) { router.dismissTo(to); return; }
  let done = false;
  const go = () => {
    if (done) return;
    done = true;
    window.removeEventListener("popstate", back);
    router.navigate(to);
  };
  const back = () => setTimeout(go, 0);
  window.addEventListener("popstate", back);
  setTimeout(go, 800);
  router.back();
}

// One of Home's stories, full screen (src/stories). Closing goes back to where it was opened; a story's button opens
// its feature in the viewer's place, so Back from there returns to Home. The row and the 12-hour edition are read once,
// so a change the owner saves meanwhile never reorders the stories under the student's thumb, and a story being watched
// at 12 o'clock does not change half-way (the new edition shows the next time the viewer opens). A link to a story that
// is not in the row (an old or mistyped one) goes to Home.
export default function StoryScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const latest = useStories();
  const [stories] = useState(latest);
  const [edition] = useState(editionNow);
  const start = stories.findIndex(s => s.id === id);
  useEffect(() => { if (start < 0) router.replace("/(tabs)"); }, [start, router]);
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace("/(tabs)"); }, [router]);
  const open = useCallback((a: SlideAction) => {
    // Rapid Fire is one of Home's own tabs: back to the tabs, Gang/Arena in front.
    if (a.tab) { setArenaTab(a.tab); toTab(router, a.to); return; }
    // Rank is a tab too: back to the tabs, its tool (and exam) in front; `at` makes the same tool ask again.
    if (a.params) { toTab(router, { pathname: a.to, params: { ...a.params, at: String(Date.now()) } }); return; }
    router.replace(a.to as any);
  }, [router]);
  if (start < 0) return null;
  return <Viewer stories={stories} start={start} edition={edition} onClose={close} onAction={open} />;
}
