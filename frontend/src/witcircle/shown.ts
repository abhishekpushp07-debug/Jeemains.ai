// Witcircle part 4: the exam this run of the app plays and shows — the one it was painted in as it started
// (./paint.ts). ./Painter.tsx restarts the app whenever the exam to show changes, so every screen, every call and every
// copy kept on this phone agree from the first frame. JEE until NEET is chosen and open.
import type { Exam } from "./type";
import { PAINT } from "./paint";

export const WC_EXAM: Exam = PAINT;
