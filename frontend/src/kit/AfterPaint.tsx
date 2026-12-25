// Phase 105 (pocket 4): a heavy part of a screen mounts in the task after the screen's first frame has painted, so the
// tap that opened the screen paints at once and no single task holds both the shell and the heavy part. The final frame
// is the same; the part only arrives one frame later.
import { useEffect, useState } from "react";

export function AfterPaint({ children, fallback = null }: { children: React.ReactNode; fallback?: React.ReactNode }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    let t: ReturnType<typeof setTimeout> | undefined;
    const f = requestAnimationFrame(() => { t = setTimeout(() => setOn(true), 0); });
    return () => { cancelAnimationFrame(f); if (t) clearTimeout(t); };
  }, []);
  return <>{on ? children : fallback}</>;
}
