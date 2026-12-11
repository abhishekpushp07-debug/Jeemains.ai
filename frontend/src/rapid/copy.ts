// The old app's WeakSheet wording for Revision cards (REQ-262/263).
const plural = (n: number, w: string) => `${n} ${w}${n === 1 ? "" : "s"}`;

export const revLine = (r: { cards: number; chapters: number } | null) =>
  !r ? "Finding your missed cards…" : r.cards ? `${plural(r.cards, "card")} to recover · ${plural(r.chapters, "chapter")}` : "Nothing to recover right now";

export const WEAK_EMPTY_TITLE = "No weak subtopics yet";
export const WEAK_EMPTY_BODY = "Play a few sprints or matches first. The subtopics you keep missing will build your Weak Topic Sprint.";
