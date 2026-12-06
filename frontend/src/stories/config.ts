import { useMemo } from "react";
import { BACKEND } from "@/src/api/client";
import { useCached } from "@/src/useCached";
import type { IconName } from "@/src/components/ui";
import { arena, colors, fx } from "@/src/theme";

// Home's Stories row (plan/plan_contacts_stories.md). Our server (GET /api/app/stories, backend/stories.py) orders,
// names and switches the nine stories; the app knows what each one opens. Until the server has answered once, the
// built-in row is drawn, so Home never jumps; after that the last answer is kept on the phone.
export type StoryId = "friends" | "pyq" | "bitsat" | "bloodline" | "wingfire" | "chapters" | "comedk" | "wb" | "advanced";
export type StoryState = "live" | "soon" | "hidden";
export type Story = { id: StoryId; name: string; state: StoryState };

export const BUILT_IN: Story[] = [
  { id: "friends", name: "Friends", state: "live" }, { id: "pyq", name: "JEE PYQs", state: "live" },
  { id: "bitsat", name: "BITSAT", state: "live" }, { id: "bloodline", name: "Bloodline", state: "live" },
  { id: "wingfire", name: "Wing Fire", state: "live" }, { id: "chapters", name: "Chapter-wise", state: "live" },
  { id: "comedk", name: "COMEDK Mocks", state: "soon" }, { id: "wb", name: "WB Mocks", state: "soon" },
  { id: "advanced", name: "JEE Advanced Mock", state: "soon" },
];
const IDS = new Set<string>(BUILT_IN.map(s => s.id));

/** Each story's own world: its icon, the light it is drawn in, the two colours of its ring and its night sky. */
export type Look = { icon: IconName; accent: string; ink: string; ring: [string, string]; world: [string, string] };
const STEEL: Omit<Look, "icon"> = { accent: fx.smoke, ink: colors.custom_blNight, ring: [fx.smoke, colors.custom_blSteel], world: [colors.custom_blSteel, colors.custom_blNight] };
export const LOOK: Record<StoryId, Look> = {
  friends: { icon: "account-group", accent: arena.tealHi, ink: arena.badgeInk, ring: [arena.tealHi, arena.gold], world: [arena.bg, arena.vignette] },
  pyq: { icon: "file-document-check-outline", accent: arena.rimHi, ink: colors.custom_blNight, ring: [arena.rimHi, colors.custom_examJee], world: [colors.custom_warTop, colors.custom_warBottom] },
  bitsat: { icon: "school-outline", accent: colors.custom_btBright, ink: colors.custom_btInk, ring: [colors.custom_btAccent, colors.custom_btMid], world: [colors.custom_btDeep, colors.custom_btNight] },
  bloodline: { icon: "sword-cross", accent: colors.custom_blBright, ink: colors.custom_s2Ink, ring: [colors.custom_blBright, colors.custom_blMid], world: [colors.custom_blDeep, colors.custom_blNight] },
  wingfire: { icon: "fire", accent: colors.custom_wfBright, ink: colors.custom_wfInk, ring: [colors.custom_wfGold, colors.custom_wfMid], world: [colors.custom_wfDeep, colors.custom_wfNight] },
  chapters: { icon: "book-open-page-variant-outline", accent: arena.gold, ink: arena.badgeInk, ring: [arena.gold, colors.custom_wfMid], world: [arena.panelHi, arena.panelEdge] },
  comedk: { icon: "office-building-outline", ...STEEL },
  wb: { icon: "map-marker-radius-outline", ...STEEL },
  advanced: { icon: "rocket-launch-outline", ...STEEL },
};

const known = (s: any): s is Story => !!s && IDS.has(s.id) && ["live", "soon", "hidden"].includes(s.state) && typeof s.name === "string" && !!s.name.trim();
const readStories = (signal: AbortSignal) => fetch(`${BACKEND}/api/app/stories`, { signal })
  .then(r => (r.ok ? r.json() : Promise.reject(new Error(`stories ${r.status}`))));

/** The row in the owner's order, without the hidden ones. */
export function useStories(): Story[] {
  const res = useCached<{ version: string; items: Story[] }>(BACKEND ? "app.stories" : null, readStories);
  const items = res.data?.items;
  return useMemo(() => {
    const good = Array.isArray(items) ? items.filter(known) : [];
    return (good.length ? good : BUILT_IN).filter(s => s.state !== "hidden");
  }, [items]);
}
