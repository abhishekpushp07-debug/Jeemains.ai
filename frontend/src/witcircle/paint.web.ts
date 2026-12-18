// Witcircle part 3, the web preview: the paint as ./paint.ts, kept in localStorage (read at once as the page starts).
import { ARENA_NEET } from "./arenaExam";

export type Paint = "JEE" | "NEET";

const KEY = "wc.paint.v1";

export function readPaint(): Paint {
  try {
    // The browser arena (/api/arena) is jeelive.ai's own Rapid Fire: JEE's colours, whatever this browser kept, unless
    // it was opened for NEET (./arenaExam.ts: neetlive.ai's Quiz button).
    if (/^\/api\/arena(\/|$)/.test(globalThis.location?.pathname ?? "")) return ARENA_NEET ? "NEET" : "JEE";
    return globalThis.localStorage?.getItem(KEY) === "NEET" ? "NEET" : "JEE";
  } catch {
    return "JEE";
  }
}

export const PAINT: Paint = readPaint();

export async function keepPaint(p: Paint): Promise<boolean> {
  try {
    globalThis.localStorage.setItem(KEY, p);
    return readPaint() === p;
  } catch {
    return false;
  }
}
