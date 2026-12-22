// Phase 98b (REQ-9809..9811): the results rows' shared kit: a set's source cards (resolved by the batched /cards call),
// "Open card" (one card -> its route, 2-3 -> the chooser), and the Important star through the Wit Cards marks provider
// (fav_cards, account-synced; called, never changed). Used by the play screen and the dev traps story.
import type { SetDef } from "@/src/match/engine";
import { cardsOf, type CardRef } from "@/src/match/state/cards";
import { useMarks } from "@/src/witcards/data";
import type { ReportTile } from "./Learning";
import type { RowKit } from "./Results";

export const srcIdsOf = (byId: Map<string, SetDef>, set: string) => (byId.get(set) as { source_card_ids?: string[] } | undefined)?.source_card_ids ?? [];
/** A question-sourced set (mq-…: source_question_ids, no source_card_ids) has no card: its chapter's Stories instead. */
export const chapterOnly = (byId: Map<string, SetDef>, set: string): string | null => (srcIdsOf(byId, set).length ? null : (byId.get(set) as { chapter_id?: string } | undefined)?.chapter_id ?? null);
export const chapterRoute = (id: string) => ({ pathname: "/chapter-stories/[id]", params: { id } }); // the cards resolver's route, no card param

export function useRowKit(byId: Map<string, SetDef>, cardsN: number, open: (cs: CardRef[]) => void, report: (t: ReportTile) => void, openChapter: (id: string) => void): RowKit {
  const { fav_cards: favs, toggleCard } = useMarks();
  const live = (set: string) => cardsOf(srcIdsOf(byId, set)).map((c) => c.card_id);
  const on = (set: string) => { const c = live(set); return c.length > 0 && c.every((x) => favs.includes(x)); };
  return {
    rc: (set) => ({ ids: srcIdsOf(byId, set), cards: cardsN > 0 ? cardsOf(srcIdsOf(byId, set)) : [], resolved: cardsN > 0 || !!chapterOnly(byId, set), chapter: chapterOnly(byId, set) }),
    starred: on,
    star: (set) => { const all = on(set); for (const x of live(set)) if (all || !favs.includes(x)) toggleCard(x); }, // the Wit Cards star: on <-> off
    open: (set) => { const ch = chapterOnly(byId, set); if (ch) { openChapter(ch); return; } const cs = cardsOf(srcIdsOf(byId, set)); if (cs.length) open(cs); },
    report,
  };
}
