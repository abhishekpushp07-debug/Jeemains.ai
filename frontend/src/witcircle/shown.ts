// Witcircle part 4: the exam this run of the app plays and shows — the one it was painted in as it started
// (./paint.ts). ./Painter.tsx restarts the app whenever the exam to show changes, so every screen, every call and every
// copy kept on this phone agree from the first frame. JEE until NEET is chosen and open.
import type { Exam } from "./type";
import { PAINT } from "./paint";

export const WC_EXAM: Exam = PAINT;
/** Who made it, as the app says it (the owner, 19 Dec 2026): IITians for JEE, AIIMSonians for NEET. */
export const MAKERS = WC_EXAM === "NEET" ? "AIIMSonians" : "IITians";
