// Witcircle part 3, the web preview: the paint as ./paint.ts, kept in localStorage (read at once as the page starts).
export type Paint = "JEE" | "NEET";

const KEY = "wc.paint.v1";

export function readPaint(): Paint {
  try {
    // The browser arena (/api/arena) is jeelive.ai's own Rapid Fire: always JEE's colours, whatever this browser kept.
    if (/^\/api\/arena(\/|$)/.test(globalThis.location?.pathname ?? "")) return "JEE";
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
