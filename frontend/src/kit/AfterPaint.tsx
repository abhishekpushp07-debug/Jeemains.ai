// Phase 105 (pocket 4): a heavy part of a screen mounts in the task after the screen's first frame has painted, so the
// tap that opened the screen paints at once and no single task holds both the shell and the heavy part. The final frame
// is the same; the part only arrives one frame later.
// Phase 106 part 2: rendered as a React transition (in time slices, so frames keep coming). `idle`: a part that sits below
// the fold waits for the first idle moment instead (at most `idle` ms).
import { startTransition, useEffect, useState } from "react";

type Idle = { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number; cancelIdleCallback?: (h: number) => void };

export function AfterPaint({ children, fallback = null, idle }: { children: React.ReactNode; fallback?: React.ReactNode; idle?: number }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    let t: ReturnType<typeof setTimeout> | undefined;
    let h: number | undefined;
    const g = globalThis as Idle;
    const show = () => startTransition(() => setOn(true));
    const f = requestAnimationFrame(() => {
      if (idle && g.requestIdleCallback) h = g.requestIdleCallback(show, { timeout: idle });
      else t = setTimeout(show, 0);
    });
    return () => { cancelAnimationFrame(f); if (t) clearTimeout(t); if (h !== undefined) g.cancelIdleCallback?.(h); };
  }, [idle]);
  return <>{on ? children : fallback}</>;
}
