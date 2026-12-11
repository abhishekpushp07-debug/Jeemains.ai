import { useEffect, useMemo, useState } from "react";
import { BACKEND } from "@/src/api/client";
import { useAuth } from "@/src/auth";
import type { IconName } from "@/src/components/ui";
import type { ArenaTab } from "@/src/rapid/social";
import type { Tool } from "@/src/rank/ToolGrid";
import { cardAction, HOME_ACTION, MOCK_EXAMS, useStoryCards, useStoryExtras, type OwnerCard, type Story, type StoryExtras } from "./config";
import { serverNow } from "./edition";
import { dateState, type DateState } from "./examDate";
import { PARTS } from "./parts";
import { EXAM_NAME, EXAM_OF, rankAction, rankSlide, rankTool, soonTools } from "./rankSlide";
import { brandOn } from "@/src/witcircle/brand";

// What a story shows (Stories 2.0, plan/plan.md §2–3): up to four slides — its hero; "tumhara agla kadam" when
// something is left half-done (always before the rest); one spotlight from the story's own pool, a different one each
// 12-hour edition; and the edition's Rank slide. Every slide has two buttons: on top the slide's own feature, below
// the edition's Rank tool; the Rank slide turns them round.
export type Stat = { label: string; value: string };
export type Row = { title: string; sub?: string };
/** to = the screen; tab = for Rapid Fire, which of its tabs is in front; params = the screen's own (Rank: tool, exam);
 *  rank = the button opens this Rank tool (drawn in the tool's jewel colour). */
export type SlideAction = { label: string; to: string; tab?: ArenaTab; params?: Record<string, string>; rank?: Tool };
export type Slide = { key: string; kind?: "hero" | "next" | "spot" | "rank" | "soon"; eyebrow?: string; title: string; subtitle?: string;
  stats?: Stat[]; rows?: Row[]; icon?: IconName; tool?: Tool; action?: SlideAction; second?: SlideAction; soon?: boolean;
  /** A coming-soon story's slide: the exam's name, where its date stands, and its picture (null: the drawn scene only). */
  soonInfo?: { exam: string; state: DateState; art: string | null } };
/** A live story's content: its hero, the half-done thing if any, and its spotlight pool (only things with data). */
export type Parts = { hero: Slide; next?: Slide | null; pool: Slide[] };
/** null = nothing heard yet (the page waits a moment); false = the read failed. */
export type PartResult = Parts | null | false;

/** How long a story waits for its first numbers before it shows its plain slides instead. */
const WAIT_MS = 2500;
const mod = (a: number, n: number) => ((a % n) + n) % n;

export const soonSlide = (story: Story, edition: number, pos: number, extras: StoryExtras): Slide => {
  const exam = EXAM_NAME[EXAM_OF[story.id]], state = dateState(extras.dates[story.id], serverNow());
  const [one, two] = soonTools(story.id, edition, pos);
  const sha = extras.art[story.id];
  const said = state.kind === "days" ? `${state.days} din baaki` : state.kind === "today" ? "Aaj exam hai"
    : state.kind === "over" ? "Exam ho gaya" : "Tareekh abhi announce nahi hui";
  return {
    key: "soon", kind: "soon", soon: true, title: `${exam} · ${said}`,
    action: rankAction(story.id, one), second: rankAction(story.id, two),
    soonInfo: { exam, state, art: sha && BACKEND ? `${BACKEND}/api/app/stories/art/${story.id}?v=${encodeURIComponent(sha)}` : null },
  };
};

/** The plain hero, before the numbers arrive or when they cannot be read: it still opens the story's feature. */
const plainHero = (story: Story): Slide => ({
  key: "open", kind: "hero", eyebrow: brandOn() ? "WITCIRCLE" : "JEELIVE", title: story.name, subtitle: "Ek tap mein seedha wahin.", action: HOME_ACTION[story.id] ?? undefined,
});

/** The slides in order, both buttons on each. The owner's card for this edition, if any, is the spotlight. */
export function compose(story: Story, parts: Parts, edition: number, pos: number, card?: Slide | null, homeAction?: SlideAction | null): Slide[] {
  const home = homeAction ?? HOME_ACTION[story.id];
  const tool = rankTool(story.id, edition, pos), rank = rankAction(story.id, tool);
  const spot = card ?? (parts.pool.length ? parts.pool[mod(edition, parts.pool.length)] : null);
  const body = [parts.hero, parts.next, spot].filter((s): s is Slide => !!s)
    .map(s => ({ ...s, action: s.action ?? home ?? undefined, second: rank }));
  return [...body, rankSlide(story.id, tool, home)];
}

const IST_MS = 5.5 * 3600_000;
/** The owner's card for this story in this edition (Stories 2.0 Phase 2): the cards set for this half of the day
 *  (morning = the 00:00 edition) and within their days (India's date) take turns by edition. */
export function ownerCard(cards: OwnerCard[], story: Story, edition: number, now: number): Slide | null {
  const day = new Date(now + IST_MS).toISOString().slice(0, 10), half = mod(edition, 2) === 0 ? "morning" : "evening";
  const mine = cards.filter(c => c.story === story.id && (c.when === "all" || c.when === half) && (!c.start || c.start <= day) && (!c.end || day <= c.end));
  if (!mine.length) return null;
  const c = mine[mod(edition, mine.length)];
  return { key: `card-${c.id}`, kind: "spot", eyebrow: brandOn() ? "WITCIRCLE SE" : "JEELIVE SE", title: c.title, subtitle: c.line || undefined, action: cardAction(c) ?? undefined };
}

/** A story's slides from live data (src/stories/parts.ts) for this edition and its place in the row. Until they
 *  arrive the page waits (its bar does not run); after WAIT_MS, or if the read fails, the plain slides show, and the
 *  live ones take their place when they come. */
export function useSlides(story: Story, edition: number, pos: number): { slides: Slide[]; ready: boolean } {
  const { user } = useAuth();
  const extras = useStoryExtras();
  const cards = useStoryCards();
  const soon = story.state === "soon";
  const live = PARTS[story.id](story, soon ? "" : user?.id ?? "", edition);
  const [late, setLate] = useState(false);
  useEffect(() => { const t = setTimeout(() => setLate(true), WAIT_MS); return () => clearTimeout(t); }, []);
  const card = useMemo(() => ownerCard(cards, story, edition, serverNow()), [cards, story, edition]);
  // The same slides (the same objects) until something in them changes: the page and the viewer compare them.
  // COMEDK, WB and JEE Advanced show the coming-soon story until their mocks are read, even once live.
  const mockExam = MOCK_EXAMS[story.id];
  const plain = useMemo(() => {
    if (!soon && !mockExam) return compose(story, { hero: plainHero(story), pool: [] }, edition, pos, card);
    const s = soonSlide(story, edition, pos, extras);
    return card ? [s, { ...card, action: card.action ?? s.action, second: s.second }] : [s];
  }, [story, soon, mockExam, edition, pos, extras, card]);
  const full = useMemo(() => (live ? compose(story, live, edition, pos, card, mockExam?.action) : null), [live, story, edition, pos, card, mockExam]);
  if (soon || live === false) return { slides: plain, ready: true };
  return full ? { slides: full, ready: true } : { slides: plain, ready: late };
}
