// Phase 34f: Chapter Stories data. One ring per subtopic (in the chapter's order); the cards of a ring are its slides.
// The chapter page remembers what it loaded so the viewer opens from memory (no network wait on a tap).
import { Chapter, loadChapterCards, loadSyllabus, WitCard } from "@/src/witcards/data";
import type { Glyphs } from "@/src/witcards/WitCardView";

export type Ring = { key: string; name: string; section: string | null; num: number; cards: WitCard[] };
export type Pack = { chapter: Chapter; cards: WitCard[]; glyphs: Glyphs; next: Chapter | null };

const mem = new Map<string, Pack>();
export const rememberPack = (p: Pack) => mem.set(p.chapter.id, p);
export const peekPack = (id: string) => mem.get(id) ?? null;

/** Cards outside the NMC NEET 2026 syllabus play last in their ring (stable: the rest keep the chapter's order). */
const lastIfOff = (cs: WitCard[]) => [...cs.filter((c) => !c.not_in_neet), ...cs.filter((c) => c.not_in_neet)];

export function ringsOf(chapter: Chapter, cards: WitCard[]): Ring[] {
  return chapter.subtopics.map((t, i) => {
    const key = t.id.split("-").pop() ?? "";
    return { key, name: t.name, section: t.section, num: i + 1, cards: lastIfOff(cards.filter((c) => c.subtopic_key === key)) };
  });
}

/** The chapter after this one in the subject's order (across classes; Biology within its Botany / Zoology group). */
export function nextChapter(syl: Awaited<ReturnType<typeof loadSyllabus>>, id: string): Chapter | null {
  for (const s of syl?.subjects ?? []) for (const g of s.groups ?? [{ classes: s.classes ?? [] }]) {
    const all = g.classes.flatMap((c) => c.chapters);
    const i = all.findIndex((c) => c.id === id);
    if (i >= 0) return all[i + 1] ?? null;
  }
  return null;
}

/** A link opened cold (no chapter page before it): load the chapter, its cards and the next chapter. */
export async function loadPack(id: string): Promise<Pack | null> {
  const exam = id.startsWith("neet-") ? "NEET" : "JEE";
  const [syl, r] = await Promise.all([loadSyllabus(exam), loadChapterCards(id)]);
  let chapter: Chapter | undefined;
  for (const s of syl?.subjects ?? []) for (const g of s.groups ?? [{ classes: s.classes ?? [] }]) for (const c of g.classes) chapter ??= c.chapters.find((x) => x.id === id);
  if (!chapter || !r) return null;
  const p = { chapter, cards: r.cards, glyphs: r.glyphs ?? {}, next: nextChapter(syl, id) };
  rememberPack(p);
  return p;
}
