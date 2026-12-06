import React, { useCallback, useState } from "react";
import { useLocalSearchParams, useRouter } from "expo-router";
import { Viewer } from "@/src/stories/Viewer";
import { useStories } from "@/src/stories/config";
import type { SlideAction } from "@/src/stories/slides";
import { setArenaTab } from "@/src/rapid/social";

// One of Home's stories, full screen (src/stories). Closing goes back to where it was opened; a story's button opens
// its feature in the viewer's place, so Back from there returns to Home. The row is read once, so a change the owner
// saves meanwhile never reorders the stories under the student's thumb.
export default function StoryScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const latest = useStories();
  const [stories] = useState(latest);
  const start = Math.max(0, stories.findIndex(s => s.id === id));
  const close = useCallback(() => { if (router.canGoBack()) router.back(); else router.replace("/(tabs)"); }, [router]);
  const open = useCallback((a: SlideAction) => {
    // Rapid Fire is one of Home's own tabs: dismiss back to the tabs (never a second copy of them), Gang/Arena in front.
    if (a.tab) { setArenaTab(a.tab); router.dismissTo(a.to as any); return; }
    router.replace(a.to as any);
  }, [router]);
  return <Viewer stories={stories} start={start} onClose={close} onAction={open} />;
}
