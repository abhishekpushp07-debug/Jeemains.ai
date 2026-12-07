import type { IconName } from "@/src/components/ui";
import type { Tool } from "@/src/rank/ToolGrid";
import type { StoryId } from "./config";
import type { Slide, SlideAction } from "./slides";

// Stories 2.0, pocket 3 (plan/plan.md §4): each story's Rank slide and Rank button, one tool per 12-hour edition, from
// the tools the Rank tab really has for the story's exam. The tool comes from the edition and the story's place in the
// row: two stories side by side of the same exam never show the same tool, and no story shows the same tool in two
// editions running (when its exam has more than one).
export type RankExam = "jee" | "bitsat" | "comedk" | "adv" | "wb";
export const EXAM_OF: Record<StoryId, RankExam> = {
  friends: "jee", pyq: "jee", bitsat: "bitsat", bloodline: "jee", wingfire: "jee", chapters: "jee", comedk: "comedk", wb: "wb", advanced: "adv",
};
export const EXAM_NAME: Record<RankExam, string> = { jee: "JEE Main", bitsat: "BITSAT", comedk: "COMEDK", adv: "JEE Advanced", wb: "WBJEE" };
/** What the Rank tab has for each exam today (src/rank: Rank predictor, Cut off, Target marks, College predictor, ...). */
const TOOLS_OF: Record<RankExam, Tool[]> = {
  jee: ["rank", "cutoff", "target", "college", "compare", "dream"],
  bitsat: ["cutoff", "target", "college"],
  comedk: ["rank", "cutoff", "target", "college"],
  adv: ["rank", "cutoff", "target", "college"],
  wb: ["rank", "cutoff", "target", "college"],
};
/** The tools whose form has an exam switch; College compare and Dream college are JEE Main's. */
const TAKES_EXAM = new Set<Tool>(["rank", "cutoff", "target", "college"]);

type Copy = { name: string; icon: IconName; label: string; title: string; sub: (exam: string) => string };
export const RANK_COPY: Record<Tool, Copy> = {
  rank: { name: "RANK PREDICTOR", icon: "podium", label: "Rank predict karo", title: "Marks se rank jaano", sub: e => `${e} ke marks daalo, expected rank turant.` },
  cutoff: { name: "CUT OFF", icon: "format-list-checks", label: "Cut off dekho", title: "Kis college ka kitna cut off?", sub: e => `${e} ke har round ka cut off, college ya branch se.` },
  target: { name: "TARGET MARKS", icon: "bullseye-arrow", label: "Target marks dekho", title: "Dream seat ke liye kitne marks?", sub: e => `College chuno, dekho ${e} mein kitne marks chahiye.` },
  college: { name: "COLLEGE PREDICTOR", icon: "school-outline", label: "Colleges dekho", title: "Apne score se colleges dekho", sub: e => `${e} score se Safe, Likely aur Borderline seats.` },
  compare: { name: "COLLEGE COMPARE", icon: "compare-horizontal", label: "Colleges compare karo", title: "Do colleges, side by side", sub: () => "Branch, cut off aur seats ek saath milao." },
  dream: { name: "DREAM COLLEGE", icon: "star-shooting-outline", label: "Dream college chuno", title: "Dream college kitna door?", sub: () => "Dream college chuno, dekho kitne marks door hai." },
};

const mod = (a: number, n: number) => ((a % n) + n) % n;

/** A coming-soon story's two Rank tools this edition: the edition's one and the next in its exam's list. */
export function soonTools(id: StoryId, edition: number, pos: number): [Tool, Tool] {
  const list = TOOLS_OF[EXAM_OF[id]], i = mod(edition + pos, list.length);
  return [list[i], list[(i + 1) % list.length]];
}

/** The edition's Rank tool for the story at this place in the row. */
export function rankTool(id: StoryId, edition: number, pos: number): Tool {
  const list = TOOLS_OF[EXAM_OF[id]];
  return list[mod(edition + pos, list.length)];
}

/** The button that opens the Rank tab on this tool and the story's exam. */
export function rankAction(id: StoryId, tool: Tool): SlideAction {
  return { label: RANK_COPY[tool].label, to: "/(tabs)/rank", params: TAKES_EXAM.has(tool) ? { tool, exam: EXAM_OF[id], src: "story" } : { tool, src: "story" }, rank: tool };
}

/** The story's last slide: the edition's Rank tool on top, the story's own feature below. */
export function rankSlide(id: StoryId, tool: Tool, home: SlideAction | null): Slide {
  const c = RANK_COPY[tool];
  return { key: "rank", kind: "rank", tool, icon: c.icon, eyebrow: `RANK · ${c.name}`, title: c.title, subtitle: c.sub(EXAM_NAME[EXAM_OF[id]]),
    action: rankAction(id, tool), second: home ?? undefined };
}
