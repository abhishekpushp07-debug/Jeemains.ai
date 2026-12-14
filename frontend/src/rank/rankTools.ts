// Rank's three most important tools, shown as big cards under Home's grid (Revision 3, REQ-90 to REQ-96).
// Names and lines are the old app's own. A tap opens the Rank tab with `tool`, so Phase 13 can open it directly.
import type { Exam } from "@/src/prefs/PrefsProvider";

export type RankToolId = "cutoff" | "world" | "target";

export const RANK_TOOLS: { id: RankToolId; title: string; line: (exam: Exam) => string }[] = [
  { id: "cutoff", title: "Cut off", line: (exam) => (exam === "NEET" ? "college / course" : "college / branch") },
  { id: "world", title: "Rank World", line: () => "marks se rank" },
  { id: "target", title: "Target marks", line: () => "college ke liye" },
];

export const isRankTool = (v: unknown): v is RankToolId => v === "cutoff" || v === "world" || v === "target";
