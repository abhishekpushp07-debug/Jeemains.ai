// Student Choice's "Random sawaal": the student ticks chapters, then only says how many questions: a total, or so many
// of Physics, Chemistry and Maths. jeelive.ai picks them at random from those chapters and makes the paper (door C,
// mode "shuffle"). Open only while the bank says `shuffle` (the website's switch, read by our server).
// Only the counting is here: no screen, nothing kept.
import { Bank, Counts, NONE, PaperAsk, SUBJECTS, Subject, totalOf } from "./api";

/** The ticked chapters of each subject (in the bank's order), how many questions each subject can give (what those
 *  chapters hold, never more than the bank's top for one subject), and the most one paper can have. */
export type Pool = { ids: Record<Subject, string[]>; room: Counts; most: number };
export function poolOf(bank: Pick<Bank, "subjects" | "max_questions" | "max_per_subject">, ticked: readonly string[]): Pool {
  const on = new Set(ticked);
  const ids: Record<Subject, string[]> = { Physics: [], Chemistry: [], Mathematics: [] };
  const room = { ...NONE };
  for (const s of bank.subjects) for (const c of s.chapters) if (on.has(c.id) && ids[s.name]) { ids[s.name].push(c.id); room[s.name] += c.count; }
  if (bank.max_per_subject) for (const s of SUBJECTS) room[s] = Math.min(room[s], bank.max_per_subject);
  return { ids, room, most: Math.min(bank.max_questions, totalOf(room)) };
}

// `floor` (below) = the questions a subject must give whatever the total: the counts its chapters were given one by one
// (src/choice/plan.ts). Nothing by default: a subject may then go down to 0, as ever.

/** A total shared out equally over the subjects that have a ticked chapter, like a JEE Main paper: a question or two
 *  left over go to the first subjects (Physics, then Chemistry). A subject that cannot give its share gives what it
 *  has, and the others make up the rest. No subject gets less than its floor. Never more than the pool's most. */
export function spread(total: number, pool: Pool, floor: Counts = NONE): Counts {
  const out = { ...floor };
  let left = Math.max(0, Math.min(Math.floor(total) || 0, pool.most) - totalOf(floor));
  for (; left > 0; left -= 1) {
    // The next question goes to whoever has the fewest so far and can still give one (Physics, then Chemistry among equals).
    let next: Subject | null = null;
    for (const s of SUBJECTS) if (out[s] < pool.room[s] && (!next || out[s] < out[next])) next = s;
    if (!next) break;
    out[next] += 1;
  }
  return out;
}

/** One subject's count moved by `by` (±1, ±5): never below its floor, never past what its chapters can give, and the
 *  paper never past its most. */
export function bump(counts: Counts, subject: Subject, by: number, pool: Pool, floor: Counts = NONE): Counts {
  const top = Math.min(pool.room[subject], pool.most - (totalOf(counts) - counts[subject]));
  return { ...counts, [subject]: Math.max(floor[subject], Math.min(top, counts[subject] + by)) };
}

/** The counts that still fit after a chapter was unticked, a chapter's own count moved or the bank changed: each
 *  subject at least its floor and at most what it can give now, the paper at most its most (the last subjects give
 *  way first). */
export function fit(counts: Counts, pool: Pool, floor: Counts = NONE): Counts {
  const out = { ...floor };
  let left = pool.most - totalOf(floor);
  for (const s of SUBJECTS) { const take = Math.max(0, Math.min(counts[s] - floor[s], pool.room[s] - floor[s], left)); out[s] += take; left -= take; }
  return out;
}

/** The quick totals: 5, 10, 15, 20 and 25 questions a subject (JEE Main has 25), for the subjects that have a ticked
 *  chapter; only those this pool can give, and none below the floors' sum. */
export function quickTotals(pool: Pool, floor: Counts = NONE): number[] {
  const subjects = SUBJECTS.filter(s => pool.room[s] > 0).length;
  return [5, 10, 15, 20, 25].map(n => n * subjects).filter(n => n > 0 && n <= pool.most && n >= totalOf(floor));
}

/** What door C is asked: how many of each subject, and the ticked chapters (their chapter-wise test ids, in the
 *  bank's order) of every subject that gives a question. */
export function shuffleAsk(counts: Counts, pool: Pool): Extract<PaperAsk, { mode: "shuffle" }> {
  const chapters: Partial<Record<Subject, string[]>> = {};
  for (const s of SUBJECTS) if (counts[s] > 0) chapters[s] = pool.ids[s];
  return { mode: "shuffle", counts: { Physics: counts.Physics, Chemistry: counts.Chemistry, Mathematics: counts.Mathematics }, chapters };
}
