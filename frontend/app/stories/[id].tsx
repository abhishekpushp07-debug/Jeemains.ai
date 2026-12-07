import React, { useCallback, useState } from "react";
import { useLocalSearchParams, useRouter } from "expo-router";
import { Viewer } from "@/src/stories/Viewer";
import { useStories } from "@/src/stories/config";
import { editionNow } from "@/src/stories/edition";
import type { SlideAction } from "@/src/stories/slides";
import { setArenaTab } from "@/src/rapid/social";

// One of Home's stories, full screen (src/stories). Closing goes back to where it was opened; a story's button opens
// its feature in the viewer's place, so Back from there returns to Home. The row and the 12-hour edition are read once,
// so a change the owner saves meanwhile never reorders the stories under the student's thumb, and a story being watched
// at 12 o'clock does not change half-way (the new edition shows the next time the viewer opens).
export default function StoryScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const latest = useStories();
  const [stories] = useState(latest);
  const [edition] = useState(editionNow);
  const start = Math.max(0, stories.findIndex(s => s.id === id));
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace("/(tabs)"); }, [router]);
  const open = useCallback((a: SlideAction) => {
    // Rapid Fire is one of Home's own tabs: dismiss back to the tabs (never a second copy of them), Gang/Arena in front.
    if (a.tab) { setArenaTab(a.tab); router.dismissTo(a.to as any); return; }
    // Rank is a tab too: back to the tabs, its tool (and exam) in front; `at` makes the same tool ask again.
    if (a.params) { router.dismissTo({ pathname: a.to, params: { ...a.params, at: String(Date.now()) } } as any); return; }
    router.replace(a.to as any);
  }, [router]);
  return <Viewer stories={stories} start={start} edition={edition} onClose={close} onAction={open} />;
}
