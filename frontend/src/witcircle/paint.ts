// Witcircle part 3: the exam the app is painted in, read at once as the app starts, before any screen makes its styles,
// so theme.ts can lay NEET Blue over its palettes (./neetPalette.ts). Kept by ./Painter.tsx when the exam shown changes;
// the app then restarts in the new colours. No file, an unreadable one, or anything but "NEET" = JEE, today's colours.
// (The web preview keeps it in localStorage: ./paint.web.ts.)
import { File, Paths } from "expo-file-system";

export type Paint = "JEE" | "NEET";

const file = () => new File(Paths.document, "witcircle-paint.txt");

export function readPaint(): Paint {
  try {
    const f = file();
    return f.exists && f.textSync().trim() === "NEET" ? "NEET" : "JEE";
  } catch {
    return "JEE";
  }
}

export const PAINT: Paint = readPaint();

/** Keeps the paint for the next start; true only when it reads back as kept (else the app is never restarted for it). */
export async function keepPaint(p: Paint): Promise<boolean> {
  try {
    const f = file();
    if (!f.exists) f.create();
    await f.write(p);
    return readPaint() === p;
  } catch {
    return false;
  }
}
