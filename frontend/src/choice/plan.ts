// "Random sawaal", chapter by chapter: the student's marks (marks.ts) read against the bank's ticked chapters.
// A ticked chapter is in one of three states:
//   random       its questions come by chance, in the subject's count that is left after the fixed chapters;
//   "Zyada ×2"   random, and every question of it comes with twice the chance of a question of the subject's other
//                random chapters (the count is not promised);
//   a count of its own (fixed)   exactly so many questions from this chapter; it gives none of the random ones.
// A subject's count = its fixed chapters' counts + its random questions. Only the reading, the limits and the words
// for door C are here: jeelive.ai does the picking.
import { Bank, Counts, NONE, PaperAsk, SUBJECTS, Subject, totalOf } from "./api";
import { Marks } from "./marks";
import { Pool, poolOf, shuffleAsk } from "./shuffle";

/** A ticked chapter. `fixed` = its own count (0 = random); `canMore` = the "Zyada ×2" chip stands on it (the website
 *  takes it, the chapter is random, and its subject has another random chapter to be weighed against); `more` = the chip is on. */
export type Row = { id: string; title: string; count: number; fixed: number; canMore: boolean; more: boolean };
/** `pool` = what the ticked chapters can give with these fixed counts (a subject: its fixed counts + what its random
 *  chapters hold); `floor` = each subject's fixed counts added up: its count never goes below that. */
export type Plan = { pool: Pool; rows: Record<Subject, Row[]>; floor: Counts };

/** `open` = what the bank says the website takes: "Zyada ×2" (bank.shuffle_more), a chapter's own count (bank.shuffle_exact).
 *  A saved count that no longer fits (a smaller chapter, a lower top) comes down; the last chapters give way first. */
export function planOf(bank: Pick<Bank, "subjects" | "max_questions" | "max_per_subject">, ticked: readonly string[], marks: Marks, open: { more?: boolean; exact?: boolean }): Plan {
  const base = poolOf(bank, ticked);
  const on = new Set(ticked), marked = new Set(marks.more);
  const rows: Record<Subject, Row[]> = { Physics: [], Chemistry: [], Mathematics: [] };
  const floor = { ...NONE }, room = { ...NONE };
  let left = base.most; // what the paper can still hold
  for (const s of bank.subjects) {
    if (!rows[s.name]) continue;
    const mine = s.chapters.filter(c => on.has(c.id));
    let free = 0; // what the subject's random chapters hold
    const fixed = mine.map(c => {
      const want = open.exact ? marks.fixed[c.id] : 0;
      const n = typeof want === "number" ? Math.max(0, Math.min(Math.floor(want) || 0, c.count, base.room[s.name] - floor[s.name], left)) : 0;
      floor[s.name] += n; left -= n;
      if (!n) free += c.count;
      return n;
    });
    const canMore = !!open.more && fixed.filter(n => !n).length > 1; // one random chapter alone has nothing to be weighed against
    rows[s.name] = mine.map((c, i) => ({ id: c.id, title: c.title, count: c.count, fixed: fixed[i], canMore: canMore && !fixed[i], more: canMore && !fixed[i] && marked.has(c.id) }));
    room[s.name] = Math.min(base.room[s.name], floor[s.name] + free);
  }
  return { pool: { ids: base.ids, room, most: Math.min(bank.max_questions, totalOf(room)) }, rows, floor };
}

/** The most a chapter's own count can be right now: what the chapter holds; what the paper can still take (the
 *  subject's random questions become the chapter's first, then the paper grows); the website's top for a subject. */
export function fixedTop(row: Row, subject: Subject, counts: Counts, plan: Plan, bank: Pick<Bank, "max_questions" | "max_per_subject">): number {
  const spare = Math.max(0, counts[subject] - plan.floor[subject]) + Math.max(0, bank.max_questions - totalOf(counts));
  const cap = bank.max_per_subject ? Math.max(0, bank.max_per_subject - plan.floor[subject]) : spare;
  return Math.min(row.count, row.fixed + Math.min(spare, cap));
}

/** The marks that count for these counts, by subject: the chapters with a count of their own, and the "Zyada ×2"
 *  chapters of every subject that has a random question to give. */
export function marksFor(counts: Counts, plan: Plan): { exact: Partial<Record<Subject, Row[]>>; more: Partial<Record<Subject, Row[]>> } {
  const exact: Partial<Record<Subject, Row[]>> = {}, more: Partial<Record<Subject, Row[]>> = {};
  for (const s of SUBJECTS) {
    const fixed = counts[s] > 0 ? plan.rows[s].filter(r => r.fixed) : [];
    const zyada = counts[s] > plan.floor[s] ? plan.rows[s].filter(r => r.more) : [];
    if (fixed.length) exact[s] = fixed;
    if (zyada.length) more[s] = zyada;
  }
  return { exact, more };
}

/** What door C is asked: the counts and the chapters as ever (shuffle.ts); under `more` the "Zyada ×2" chapters, under
 *  `exact` each fixed chapter's count. With nothing marked the words are exactly the ones asked before. */
export function planAsk(counts: Counts, plan: Plan): Extract<PaperAsk, { mode: "shuffle" }> {
  const ask = shuffleAsk(counts, plan.pool);
  const said = marksFor(counts, plan);
  const more: Partial<Record<Subject, string[]>> = {}, exact: Partial<Record<Subject, Record<string, number>>> = {};
  for (const s of SUBJECTS) {
    if (said.more[s]) more[s] = said.more[s]!.map(r => r.id);
    if (said.exact[s]) exact[s] = Object.fromEntries(said.exact[s]!.map(r => [r.id, r.fixed]));
  }
  return { ...ask, ...(Object.keys(more).length ? { more } : {}), ...(Object.keys(exact).length ? { exact } : {}) };
}
