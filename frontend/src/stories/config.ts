import { useMemo } from "react";
import { BACKEND } from "@/src/api/client";
import { wcHeaders } from "@/src/witcircle/build";
import { useCached } from "@/src/useCached";
import type { IconName } from "@/src/components/ui";
import { JEWELS } from "@/src/rank/JewelFace";
import { arena, colors, fx, storyFx } from "@/src/theme";
import { learnClock } from "./edition";
import type { SlideAction } from "./slides";
import { WC_EXAM } from "@/src/witcircle/shown";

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
const NEET_STORIES = new Set<StoryId>(["friends"]);

/** A jewel tile's make-up (the Rank tab's tiles are made the same way: src/rank/JewelFace.tsx). */
export type Tile = { from: string; to: string; ink: string; soft: string; chip: string; line: string; edge: readonly [string, string, ...string[]]; gloss: string; glint: string };
/** Each story's own world: its icon, the light it is drawn in, the two colours of its ring, its face in the row (world),
 *  the deep world behind its slides (deep: two colours, never black) and its jewel tile (Stories 2.0, "jewel-box"). */
export type Look = { icon: IconName; accent: string; ink: string; ring: [string, string]; world: [string, string]; deep: [string, string]; tile: Tile };
const shine = { gloss: storyFx.gloss, glint: storyFx.glint };
const white = colors.custom_s2Ink;
export const LOOK: Record<StoryId, Look> = {
  friends: { icon: "account-group", accent: arena.tealHi, ink: arena.badgeInk, ring: [arena.tealHi, arena.gold], world: [arena.bg, arena.vignette],
    deep: [arena.bg, arena.bgDeep], tile: { ...JEWELS.teal, edge: [arena.tealHi, arena.gold, fx.white, arena.tealHi] } },
  pyq: { icon: "file-document-check-outline", accent: arena.rimHi, ink: colors.custom_blNight, ring: [arena.rimHi, colors.custom_examJee], world: [colors.custom_warTop, colors.custom_warBottom],
    deep: [storyFx.pyqWorld, storyFx.pyqNight],
    tile: { ...shine, from: colors.custom_examJee, to: storyFx.pyqDeep, ink: white, soft: colors.custom_blLight, chip: storyFx.pyqChip, line: arena.rimHi, edge: [arena.rimHi, arena.gold, fx.white, arena.rimHi] } },
  bitsat: { icon: "school-outline", accent: colors.custom_btBright, ink: colors.custom_btInk, ring: [colors.custom_btAccent, colors.custom_btMid], world: [colors.custom_btDeep, colors.custom_btNight],
    deep: [colors.custom_btDeep, storyFx.btNight],
    tile: { ...shine, from: colors.custom_btMid, to: colors.custom_btDeep, ink: white, soft: storyFx.btSoft, chip: storyFx.btChip, line: colors.custom_btAccent, edge: [colors.custom_btAccent, colors.custom_btBright, fx.white, colors.custom_btAccent] } },
  bloodline: { icon: "sword-cross", accent: colors.custom_blBright, ink: colors.custom_s2Ink, ring: [colors.custom_blBright, colors.custom_blMid], world: [colors.custom_blDeep, colors.custom_blNight],
    deep: [colors.custom_blDeep, storyFx.blNight],
    tile: { ...shine, from: colors.custom_blBright, to: colors.custom_blDeep, ink: white, soft: colors.custom_blLight, chip: storyFx.blChip, line: storyFx.blLine, edge: [colors.custom_blBright, colors.custom_blLight, fx.white, colors.custom_blBright] } },
  wingfire: { icon: "fire", accent: colors.custom_wfBright, ink: colors.custom_wfInk, ring: [colors.custom_wfGold, colors.custom_wfMid], world: [colors.custom_wfDeep, colors.custom_wfNight],
    deep: [colors.custom_wfDeep, storyFx.wfNight],
    tile: { ...shine, from: colors.custom_wfMid, to: colors.custom_wfDeep, ink: white, soft: colors.custom_wfLight, chip: storyFx.wfChip, line: colors.custom_wfGold, edge: [colors.custom_wfGold, colors.custom_wfBright, colors.custom_wfLight, colors.custom_wfGold] } },
  chapters: { icon: "book-open-page-variant-outline", accent: arena.gold, ink: arena.badgeInk, ring: [arena.gold, colors.custom_wfMid], world: [arena.panelHi, arena.panelEdge],
    deep: [storyFx.chWorld, storyFx.chNight], tile: { ...JEWELS.champ, edge: [arena.gold, colors.custom_wfMid, fx.white, arena.gold] } },
  // The coming-soon three (Stories 2.0, pocket 5): saffron → deep orange, emerald → deep green, royal violet → gold.
  comedk: { icon: "office-building-outline", accent: fx.white, ink: storyFx.ckNight, ring: [storyFx.ckSaffron, storyFx.ckDeep], world: [storyFx.ckSaffron, storyFx.ckDeep],
    deep: [storyFx.ckPage, storyFx.ckNight],
    tile: { ...shine, from: storyFx.ckSaffron, to: storyFx.ckDeep, ink: white, soft: storyFx.ckSoft, chip: storyFx.ckChip, line: storyFx.ckLine, edge: [storyFx.ckLine, storyFx.ckSaffron, fx.white, storyFx.ckLine] } },
  wb: { icon: "map-marker-radius-outline", accent: fx.white, ink: storyFx.wbNight, ring: [storyFx.wbEmerald, storyFx.wbDeep], world: [storyFx.wbEmerald, storyFx.wbDeep],
    deep: [storyFx.wbPage, storyFx.wbNight],
    tile: { ...shine, from: storyFx.wbEmerald, to: storyFx.wbDeep, ink: white, soft: storyFx.wbSoft, chip: storyFx.wbChip, line: storyFx.wbLine, edge: [storyFx.wbLine, storyFx.wbEmerald, fx.white, storyFx.wbLine] } },
  advanced: { icon: "rocket-launch-outline", accent: fx.white, ink: storyFx.advNight, ring: [storyFx.advViolet, storyFx.advGold], world: [storyFx.advViolet, storyFx.advGold],
    deep: [storyFx.advPage, storyFx.advNight],
    tile: { ...shine, from: storyFx.advViolet, to: storyFx.advGold, ink: white, soft: storyFx.advSoft, chip: storyFx.advChip, line: storyFx.advLine, edge: [storyFx.advLine, storyFx.advViolet, fx.white, storyFx.advLine] } },
};

/** What each story's main button opens (its feature's own screen); the labels fit one line on a 340-wide phone. */
export const HOME_ACTION: Record<StoryId, SlideAction | null> = {
  friends: { label: "Rapid Fire kholo", to: "/(tabs)/rapid", tab: "arena" },
  pyq: { label: "Papers dekho", to: "/pyq" },
  bitsat: { label: "Mocks kholo", to: "/catalogue?slug=bitsat&kind=mocks" },
  bloodline: { label: "Bloodline kholo", to: "/score200/bloodline" },
  wingfire: { label: "Wing Fire kholo", to: "/score200/wingfire" },
  chapters: { label: "Chapters kholo", to: "/catalogue?slug=jee-main&kind=chapters" },
  comedk: null, wb: null, advanced: null,
};

const known = (s: any): s is Story => !!s && IDS.has(s.id) && ["live", "soon", "hidden"].includes(s.state) && typeof s.name === "string" && !!s.name.trim();
const readStories = (signal: AbortSignal) => {
  const sent = Date.now();
  return fetch(`${BACKEND}/api/app/stories`, { signal, headers: wcHeaders() })
    .then(r => (r.ok ? r.json() : Promise.reject(new Error(`stories ${r.status}`))))
    // The same answer carries our server's time and the 12-hour edition (src/stories/edition.ts).
    .then(body => { learnClock(body?.now, body?.edition, sent, Date.now()); return body; });
};

/** The row in the owner's order, without the hidden ones. */
export function useStories(): Story[] {
  const res = useCached<{ version: string; items: Story[] }>(BACKEND ? "app.stories" : null, readStories);
  const items = res.data?.items;
  return useMemo(() => {
    const good = Array.isArray(items) ? items.filter(known) : [];
    // Witcircle part 6: NEET students see the stories that are theirs too (Friends); the JEE tests' stories stay JEE's.
    return (good.length ? good : BUILT_IN).filter(s => s.state !== "hidden" && (WC_EXAM !== "NEET" || NEET_STORIES.has(s.id)));
  }, [items]);
}

/** The coming-soon stories' exam dates ("YYYY-MM-DD" or null = not announced) and picture versions, from the same
 *  answer as the row (one request). Before our server has ever answered: the one official date the app ships with. */
export type StoryExtras = { dates: Partial<Record<StoryId, string | null>>; art: Partial<Record<StoryId, string>> };
const SHIPPED_DATES: StoryExtras["dates"] = { advanced: "2027-05-23" };
export function useStoryExtras(): StoryExtras {
  const res = useCached<{ dates?: StoryExtras["dates"]; art?: StoryExtras["art"] }>(BACKEND ? "app.stories" : null, readStories);
  const dates = res.data?.dates, art = res.data?.art;
  return useMemo(() => ({
    dates: dates && typeof dates === "object" ? dates : SHIPPED_DATES,
    art: art && typeof art === "object" ? art : {},
  }), [dates, art]);
}

/** The owner's own story cards (backend/stories.py, Stories 2.0 Phase 2), from the same answer as the row. In the
 *  editions a card is set for it takes the place of its story's spotlight; its button opens one of the app's screens. */
export type OwnerCard = { id: string; story: StoryId; title: string; line: string; label: string; to: string;
  when: "all" | "morning" | "evening"; start: string | null; end: string | null };
const DEST: Record<string, Omit<SlideAction, "label">> = {
  rank: { to: "/(tabs)/rank" }, pyq: { to: "/pyq" }, bitsat: { to: "/catalogue?slug=bitsat&kind=mocks" },
  bloodline: { to: "/score200/bloodline" }, wingfire: { to: "/score200/wingfire" }, chapters: { to: "/catalogue?slug=jee-main&kind=chapters" },
  rapid: { to: "/(tabs)/rapid", tab: "arena" }, gang: { to: "/(tabs)/rapid", tab: "gang" }, tests: { to: "/(tabs)/tests" }, mission: { to: "/(tabs)/mission" },
};
/** Where a card's button goes ("story" = its story's own screen); null when that story has none (a coming-soon one). */
export function cardAction(card: OwnerCard): SlideAction | null {
  const base = card.to === "story" ? HOME_ACTION[card.story] : DEST[card.to];
  return base ? { ...base, label: card.label } : null;
}
const goodCard = (c: any): c is OwnerCard => !!c && typeof c.id === "string" && IDS.has(c.story) && typeof c.title === "string" && !!c.title.trim()
  && typeof c.label === "string" && !!c.label.trim() && (c.to === "story" || c.to in DEST) && ["all", "morning", "evening"].includes(c.when);
const NO_CARDS: OwnerCard[] = [];
export function useStoryCards(): OwnerCard[] {
  const res = useCached<{ cards?: OwnerCard[] }>(BACKEND ? "app.stories" : null, readStories);
  const cards = res.data?.cards;
  return useMemo(() => (Array.isArray(cards) ? cards.filter(goodCard) : NO_CARDS), [cards]);
}

/** COMEDK, WB and JEE Advanced: the website catalogue their full mocks are in, and the button to that list. Read only
 *  once the owner puts the story live (backend/stories.py); until that list has a mock, the phone keeps showing the
 *  coming-soon story (src/stories/slides.ts). */
export const MOCK_EXAMS: Partial<Record<StoryId, { slug: string; name: string; action: SlideAction }>> = {
  comedk: { slug: "comedk", name: "COMEDK", action: { label: "Mocks kholo", to: "/catalogue?slug=comedk&kind=mocks" } },
  wb: { slug: "wbjee", name: "WBJEE", action: { label: "Mocks kholo", to: "/catalogue?slug=wbjee&kind=mocks" } },
  advanced: { slug: "jee-advanced", name: "JEE Advanced", action: { label: "Mocks kholo", to: "/catalogue?slug=jee-advanced&kind=mocks" } },
};
