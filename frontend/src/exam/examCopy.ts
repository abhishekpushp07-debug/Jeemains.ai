// Exam-specific words (pockets l, m, r, s). Exact copy from phase1/requirement.md.
import type { Exam } from "@/src/prefs/PrefsProvider";

export const EXAM_COPY: Record<Exam, { rapidFire: string; rank: string }> = {
  JEE: { rapidFire: "Physics · Chemistry · Maths", rank: "JEE Main · BITSAT · COMEDK" },
  NEET: { rapidFire: "Physics · Chemistry · Biology", rank: "NEET UG · MCC · State quotas" },
};

export const EXAM_OPTIONS: { value: Exam; label: string; testID: string }[] = [
  { value: "JEE", label: "JEE", testID: "me-exam-jee" },
  { value: "NEET", label: "NEET", testID: "me-exam-neet" },
];

export const BATTLES_EMPTY_NOTE = "Tumhare sab Rapid Fire aur Match rounds yahan dikhenge";

export const SOON_NOTE = "Jald aa raha hai";
export const STORIES_SOON_NOTE = "Stories jald aa rahi hain";
