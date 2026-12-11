// Explore grid content (Revision 2, pocket r2-d): the 2×2 grid under the Stories row, by exam.
// Subject pages live at /subject/<id> and Colleges at /colleges, so later phases fill those routes without touching Home.
import type { IconName } from "@/src/icons/Icon";
import type { Exam } from "@/src/prefs/PrefsProvider";

export type SubjectId = "physics" | "chemistry" | "mathematics" | "biology";

export const SUBJECTS: Record<SubjectId, { name: string; icon: IconName }> = {
  physics: { name: "Physics", icon: "atom" },
  chemistry: { name: "Chemistry", icon: "flask" },
  mathematics: { name: "Mathematics", icon: "pi" },
  biology: { name: "Biology", icon: "dna" },
};

export const isSubjectId = (v: unknown): v is SubjectId => typeof v === "string" && v in SUBJECTS;

export const CLASS_LINE = "Class 11 · Class 12";
export const COLLEGES_LINE: Record<Exam, string> = { JEE: "IIT · NIT · IIIT", NEET: "AIIMS · MBBS · BDS" };

const EXAM_SUBJECTS: Record<Exam, SubjectId[]> = {
  JEE: ["physics", "chemistry", "mathematics"],
  NEET: ["physics", "chemistry", "biology"],
};

export type GridTile = { id: string; title: string; line: string; icon: IconName; href: `/subject/${SubjectId}` | "/colleges" };

export function gridFor(exam: Exam): GridTile[] {
  return [
    ...EXAM_SUBJECTS[exam].map((id) => ({ id, title: SUBJECTS[id].name, line: CLASS_LINE, icon: SUBJECTS[id].icon, href: `/subject/${id}` as const })),
    { id: "colleges", title: "Colleges", line: COLLEGES_LINE[exam], icon: "college", href: "/colleges" },
  ];
}
