// Phase 32's section reader route; Phase 39b (REQ-956): it opens the College Story viewer at the matching story.
import { Redirect, useLocalSearchParams } from "expo-router";

import { STORY_OF } from "@/src/colleges/api";

export default function ReaderRoute() {
  const { id, s } = useLocalSearchParams<{ id: string; s?: string }>();
  const story = s ? STORY_OF[s] ?? s : undefined;
  return <Redirect href={{ pathname: "/colleges/story/[id]", params: { id: String(id ?? ""), ...(story ? { s: story } : {}) } }} />;
}
