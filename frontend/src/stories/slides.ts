import { useEffect, useMemo, useState } from "react";
import { useAuth } from "@/src/auth";
import type { ArenaTab } from "@/src/rapid/social";
import type { Story, StoryId } from "./config";
import { PARTS } from "./parts";

// What a story shows: its slides, one sub-feature each, and the one button that opens that sub-feature.
export type Stat = { label: string; value: string };
export type Row = { title: string; sub?: string };
/** to = the screen; tab = for Rapid Fire, which of its tabs is in front when it opens. */
export type SlideAction = { label: string; to: string; tab?: ArenaTab };
export type Slide = { key: string; eyebrow?: string; title: string; subtitle?: string; stats?: Stat[]; rows?: Row[];
  action?: SlideAction; soon?: boolean };

/** How long a story waits for its first numbers before it shows its plain slide instead. */
const WAIT_MS = 2500;

/** The screen each story opens when it has nothing more specific to point at. */
export const HOME_OF: Record<StoryId, string | null> = {
  friends: "/(tabs)/rapid", pyq: "/pyq", bitsat: "/catalogue?slug=bitsat&kind=mocks", bloodline: "/score200/bloodline",
  wingfire: "/score200/wingfire", chapters: "/catalogue?slug=jee-main&kind=chapters", comedk: "/catalogue?slug=comedk&kind=mocks", wb: null, advanced: null,
};

export const soonSlide = (story: Story): Slide => ({
  key: "soon", soon: true, eyebrow: story.name.toUpperCase(), title: "Jaldi aa raha hai",
  subtitle: "Is par kaam chal raha hai. Tayaar hote hi yahin se khulega.",
});

/** One plain slide that opens the story's own screen: before its numbers arrive, or when they cannot be read. */
export const plainSlide = (story: Story): Slide => {
  const to = HOME_OF[story.id];
  return to ? { key: "open", eyebrow: "JEELIVE", title: story.name, subtitle: "Ek tap mein seedha wahin.", action: { label: `${story.name} kholo`, to } }
    : soonSlide(story);
};

/** A story's slides from live data (src/stories/parts.ts). Until they arrive the page waits (its bar does not run);
 *  after WAIT_MS, or if the read fails, the plain slide shows, and the live ones take its place when they come. */
export function useSlides(story: Story): { slides: Slide[]; ready: boolean } {
  const { user } = useAuth();
  const soon = story.state === "soon";
  const live = PARTS[story.id](story, soon ? "" : user?.id ?? "");
  const [late, setLate] = useState(false);
  useEffect(() => { const t = setTimeout(() => setLate(true), WAIT_MS); return () => clearTimeout(t); }, []);
  // The same slides (the same objects) until something in them changes: the page and the viewer compare them.
  const plain = useMemo(() => [soon ? soonSlide(story) : plainSlide(story)], [story, soon]);
  if (soon || (live && !live.length)) return { slides: plain, ready: true };
  return live ? { slides: live, ready: true } : { slides: plain, ready: late };
}
