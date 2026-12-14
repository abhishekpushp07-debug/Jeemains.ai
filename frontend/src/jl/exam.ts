// Phase 23: the student's exam (JEE or NEET) for the ported arena. useAuth (src/jl/auth.tsx) keeps it current from
// the app's prefs, so every arena read asks for the right exam's cards, boards and cups.
export type Exam = "JEE" | "NEET";
let exam: Exam = "JEE";
export const setExam = (next: Exam) => { exam = next; };
export const EXAM = () => exam;
/** "PCM" for JEE, "PCB" for NEET. */
export const TRIO = () => (exam === "NEET" ? "PCB" : "PCM");
