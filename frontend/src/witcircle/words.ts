// Witcircle: how the student's exam and class are written on screen (app/choose.tsx, Home's chip, Account).
import type { Exam, Klass, StudentType } from "./type";

export const SUBJECTS: Record<Exam, string> = { JEE: "Physics · Chemistry · Maths", NEET: "Physics · Chemistry · Biology" };
export const CLASS_WORDS: Record<Klass, string> = { "11": "Class 11", "12": "Class 12", dropper: "Dropper" };

/** The year of the exam the student sits next: Class 12 and droppers this coming season, Class 11 the one after. The
 *  season turns in July, once both exams of the year are over. */
export function targetYear(cls: Klass, now = new Date()): number {
  const season = now.getFullYear() + (now.getMonth() >= 6 ? 1 : 0);
  return cls === "11" ? season + 1 : season;
}

/** "NEET · Class 11 · 2028" */
export const typeWords = (t: StudentType) => `${t.exam} · ${CLASS_WORDS[t.cls]} · ${targetYear(t.cls)}`;
/** "JEE · 12", "NEET · Dropper"; just the exam before a class is chosen. */
export const chipWords = (exam: Exam, t: StudentType | null) => (t ? `${exam} · ${t.cls === "dropper" ? "Dropper" : t.cls}` : exam);
