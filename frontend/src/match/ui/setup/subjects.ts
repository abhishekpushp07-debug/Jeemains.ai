// Phase 94a (REQ-9402..9408): Match setup's subjects, their chapters (from the app's own syllabus, NEET Biology split
// into the Botany / Zoology groups it already carries), the level tiers and the default level of a selection.
import type { OrbTone } from "@/src/glass/liquid";
import type { IconName } from "@/src/icons/Icon";
import type { Levels } from "@/src/match/state/levels";
import type { Exam } from "@/src/prefs/PrefsProvider";
import { type Chapter, loadSyllabus, subjectChapters } from "@/src/witcards/data";

export type MatchSubjectId = "physics" | "chemistry" | "maths" | "botany" | "zoology";
export type Syllabus = NonNullable<Awaited<ReturnType<typeof loadSyllabus>>>;
type Cls = "Class 11" | "Class 12";

export const EXAM_SUBJECTS: Record<Exam, MatchSubjectId[]> = {
  JEE: ["physics", "chemistry", "maths"],
  NEET: ["physics", "chemistry", "botany", "zoology"],
};

/** name, the syllabus subject (and group), icon and orb liquid (Home's tones; Botany leaf, Zoology coral as in PLAN §5) */
export const SUBJECT: Record<MatchSubjectId, { name: string; syllabus: string; group?: string; icon: IconName; tone: OrbTone; color?: [string, string] }> = {
  physics: { name: "Physics", syllabus: "Physics", icon: "atom", tone: "cyan" },
  chemistry: { name: "Chemistry", syllabus: "Chemistry", icon: "flask", tone: "emerald" },
  maths: { name: "Maths", syllabus: "Mathematics", icon: "pi", tone: "violet" },
  botany: { name: "Botany", syllabus: "Biology", group: "Botany", icon: "leaf", tone: "emerald", color: ["#A6E85A", "#2F7A12"] },
  zoology: { name: "Zoology", syllabus: "Biology", group: "Zoology", icon: "paw", tone: "ruby", color: ["#FF9A84", "#B23A30"] },
};

/** `?subject=` → the exam's subjects it names ("mathematics" = maths, "biology" = Botany + Zoology); unknown → none. */
export function parseSubjects(param: string | string[] | undefined, exam: Exam): MatchSubjectId[] {
  const ids = (Array.isArray(param) ? param.join(",") : param ?? "").toLowerCase().split(",").map((s) => s.trim()).filter(Boolean);
  const want = new Set(ids.flatMap((s) => (s === "mathematics" || s === "math" ? ["maths"] : s === "biology" ? ["botany", "zoology"] : [s])));
  return EXAM_SUBJECTS[exam].filter((id) => want.has(id));
}

/** One subject's chapters per class, in syllabus order. */
export function chaptersOf(syl: Syllabus | null, id: MatchSubjectId): { cls: Cls; chapters: Chapter[] }[] {
  const s = SUBJECT[id];
  return (["Class 11", "Class 12"] as const).map((cls) => ({
    cls,
    chapters: subjectChapters(syl, s.syllabus, cls).filter((b) => !s.group || b.group === s.group).flatMap((b) => b.chapters),
  }));
}

export const TIERS = [
  { name: "Basics", from: 1, to: 20 },
  { name: "Core", from: 21, to: 40 },
  { name: "Exam", from: 41, to: 60 },
  { name: "Advanced", from: 61, to: 80 },
  { name: "Elite", from: 81, to: 100 },
] as const;
export const tierOf = (level: number) => TIERS.find((t) => level <= t.to) ?? TIERS[TIERS.length - 1];

/** The level a selection starts at, and the one short line that says why. One chapter: its remembered level, or 1 when
 *  new. Several: the lowest of them (a new chapter counts as level 1), so nothing starts above what you have shown. */
export function defaultLevel(ids: string[], levels: Levels, names: Record<string, string>): { level: number; note: string } | null {
  if (!ids.length) return null;
  if (ids.length === 1) {
    const l = levels[ids[0]]?.level;
    return l ? { level: l, note: `Your level in ${names[ids[0]] ?? "this chapter"}` } : { level: 1, note: "New chapter, so it starts at level 1" };
  }
  let low = ids[0];
  for (const id of ids) if ((levels[id]?.level ?? 1) < (levels[low]?.level ?? 1)) low = id;
  const l = levels[low]?.level;
  return { level: l ?? 1, note: l ? `Starting from your lowest level: L ${l} in ${names[low] ?? "a chapter"}` : `Starting from your lowest level: ${names[low] ?? "a chapter"} is new (L 1)` };
}
