// Phase 106 part 2 (REQ-10608): phones gate their decorative loops through MotionProvider; this web hook is a no-op here.
export function markBusy(_ms?: number) {}
export function installBusy() {}
export function whenCalm(f: () => void, ms: number): () => void { const t = setTimeout(f, ms); return () => clearTimeout(t); }
