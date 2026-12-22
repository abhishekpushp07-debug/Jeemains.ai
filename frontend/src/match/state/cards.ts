// Phase 95 part 2 (REQ-9507): "Open card". A learned set's source_card_ids -> the live Wit Card + its Chapter Stories
// route, with one batched GET /api/match/v1/cards?ids= (1-20 per call) per results screen. Retired ids come back as
// their live replacement; unknown ids are "missing" (no entry -> the action hides).
import { call, V1 } from "./api";

export type CardRef = { requested_card_id: string; card_id: string; chapter_id: string; chapter_title: string; title: string; route: { pathname: string; params: Record<string, string> } };

const known = new Map<string, CardRef | null>(); // requested id -> its card (null = missing)

export function cardsOf(ids: string[]): CardRef[] {
  const seen = new Set<string>(), out: CardRef[] = [];
  for (const id of ids) { const c = known.get(id); if (c && !seen.has(c.card_id)) { seen.add(c.card_id); out.push(c); } }
  return out;
}

/** Resolves every id not known yet (20 per call; usually one call). A failed call leaves those ids unknown (hidden). */
export async function resolveCards(ids: string[]): Promise<void> {
  const want = [...new Set(ids)].filter((id) => id && !known.has(id));
  for (let i = 0; i < want.length; i += 20) {
    const part = want.slice(i, i + 20);
    try {
      const r = await call(`${V1}/cards?ids=${part.map(encodeURIComponent).join(",")}`, { headers: { Accept: "application/json" } }, 8000);
      if (!r.ok) continue;
      const j = await r.json() as { cards?: CardRef[]; missing?: string[] };
      for (const c of j.cards ?? []) if (c?.route?.pathname) known.set(c.requested_card_id, c);
      for (const m of j.missing ?? []) known.set(m, null);
    } catch { /* offline: the action stays hidden */ }
  }
}
