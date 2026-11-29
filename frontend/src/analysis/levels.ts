// The four levels of a question: Easy, Medium, Hard, Extremely hard.
// The website decides every question's level (its own limits, on the question's card) and sends it as `level` on each
// question of an analysis. The phone decides nothing: it writes the level's name, gives it its colour and counts the
// student's own right, wrong and left answers under each level, as it does for a tag's table.
// Until the website sends `level`, every screen draws the three levels it always has (easy / moderate / tough, under the
// website's own words), exactly as before: phones already in students' hands read only those.
// On the owner's preview our own server can lend sample levels through the tags answer (src/tags/api.ts, `levels`);
// they are used only for a paper on which the website itself sends none, and the screen then says PREVIEW.
import { useMemo } from "react";
import { colors } from "@/src/theme";
import { useTags } from "@/src/tags/api";
import { An, Q, TONE } from "./format";

export type Level = "easy" | "medium" | "hard" | "extreme";
export type LevelKey = Level | "unrated";
export const FOUR: Level[] = ["easy", "medium", "hard", "extreme"];
export const LEVEL_KEYS: LevelKey[] = [...FOUR, "unrated"];
/** Easy green, Medium amber, Hard red, Extremely hard deep maroon; a question without a level is grey. */
export const LEVEL_FILL: Record<LevelKey, string> = { easy: TONE.good.fill, medium: TONE.warn.fill, hard: TONE.bad.fill, extreme: colors.custom_burgundy, unrated: TONE.mute.fill };

const WORDS: Record<LevelKey, string> = { easy: "Easy", medium: "Medium", hard: "Hard", extreme: "Extremely hard", unrated: "Not rated" };
const SHORT = "Ext. hard"; // under a chart's bar, where the long name would run into its neighbours
// How the website may spell a level; anything else is no level.
const READ = new Map<string, Level>([["easy", "easy"], ["medium", "medium"], ["moderate", "medium"], ["hard", "hard"], ["tough", "hard"], ["extreme", "extreme"], ["extremelyhard", "extreme"]]);
// A question that came without `level` on a paper that has them keeps the level its old key says.
const OLD = new Map<string, LevelKey>([["easy", "easy"], ["moderate", "medium"], ["tough", "hard"]]);

export const readLevel = (v: unknown): Level | null => (typeof v === "string" ? READ.get(v.toLowerCase().replace(/[^a-z]/g, "")) || null : null);

export type Levels = {
  /** This paper is drawn with the four levels (else with the three old keys, as always). */
  four: boolean;
  /** ... and they are our own server's sample, not the website's (the owner's preview). */
  look: boolean;
  /** A question's level (four only). */
  of: (q: Q) => LevelKey;
  /** The word written for a question's level, whichever way the paper is drawn. */
  name: (q: Q) => string;
  word: (k: LevelKey) => string;
  /** The word under a chart's bar. */
  short: (k: LevelKey) => string;
};

export function levelsOf(an: An, lent?: Record<string, string> | null, sample = false): Levels {
  const questions: Q[] = Array.isArray(an?.questions) ? an.questions : [];
  const said: Record<string, unknown> = an?.copy?.levels && typeof an.copy.levels === "object" ? an.copy.levels : {};
  const sent = questions.some(q => readLevel(q?.level));
  const lends = !sent && !!lent && questions.some(q => readLevel(lent[q?.id]));
  const of = (q: Q): LevelKey => (sent ? readLevel(q?.level) : lends ? readLevel(lent![q?.id]) : null) || OLD.get(q?.difficulty) || "unrated";
  // The website may give its own word for a level (copy.levels.extreme = "Very hard"); else these.
  const word = (k: LevelKey) => { const w = said[k]; return typeof w === "string" && w.trim() ? w.trim().slice(0, 24) : WORDS[k]; };
  const four = sent || lends;
  return { four, look: lends && sample, of, word, short: k => (k === "extreme" && word(k).length > 9 ? SHORT : word(k)),
    name: q => (four ? word(of(q)) : (said[q?.difficulty] as string) || "—") };
}

/** The open result's levels. Asked once by each part that writes a level. */
export function useLevels(an: An): Levels {
  const tags = useTags(), lent = tags?.levels, sample = !!tags?.levelsLook;
  return useMemo(() => levelsOf(an, lent, sample), [an, lent, sample]);
}

export type LevelCount = { count: number; correct: number; incorrect: number; skipped: number };
/** The student's own answers under each level; `subject` = only that subject's questions. */
export function countLevels(an: An, lv: Levels, subject?: string): Record<LevelKey, LevelCount> {
  const out = Object.fromEntries(LEVEL_KEYS.map(k => [k, { count: 0, correct: 0, incorrect: 0, skipped: 0 }])) as Record<LevelKey, LevelCount>;
  for (const q of an.questions as Q[]) {
    if (subject && q.subject !== subject) continue;
    const row = out[lv.of(q)];
    row.count += 1;
    if (q.outcome === "correct" || q.outcome === "incorrect" || q.outcome === "skipped") row[q.outcome as "correct" | "incorrect" | "skipped"] += 1;
  }
  return out;
}

export type CompareRow = { key: string; name: string; you?: number | null; them?: number | null };
/** Accuracy by level, you against them: the website's four rows (compare.by_level) when the paper has four levels and
 *  it sent them, else its three old rows under its own words. */
export function compareRows(an: An, lv: Levels): CompareRow[] {
  const c = an.compare || {};
  const four: CompareRow[] = lv.four && Array.isArray(c.by_level)
    ? c.by_level.map((d: any) => ({ key: readLevel(d?.level), you: d?.you, them: d?.them })).filter((d: any) => d.key).map((d: any) => ({ ...d, name: lv.word(d.key) })) : [];
  if (four.length) return FOUR.map(k => four.find(d => d.key === k)).filter((d): d is CompareRow => !!d);
  return (Array.isArray(c.by_difficulty) ? c.by_difficulty : []).map((d: any) => ({ key: d.level, name: an.copy.levels[d.level], you: d.you, them: d.them }));
}
