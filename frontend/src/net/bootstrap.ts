// Phase 133b (REQ-13324): Home's public data in ONE round trip. The first caller starts GET /api/app/bootstrap; /app/home,
// /app/config and the Match catalog are then read from that one answer instead of three calls. If the bundle fails or lacks a
// part, the caller falls back to its own endpoint, so nothing depends on it. Only the app's first minute uses it (a later
// read, e.g. the catalog's 5-minute refresh, goes to its own endpoint).
const BASE = process.env.EXPO_PUBLIC_BACKEND_URL;
type Boot = { home?: unknown; config?: unknown; catalog?: unknown };
let boot: Promise<Boot | null> | null = null;
const born = Date.now();

function load(): Promise<Boot | null> {
  boot ??= (async () => {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), 6000);
    try {
      const r = await fetch(`${BASE}/api/app/bootstrap`, { signal: ctrl.signal, headers: { Accept: "application/json" } });
      return r.ok ? ((await r.json()) as Boot) : null;
    } catch {
      return null;
    } finally {
      clearTimeout(timer);
    }
  })();
  return boot;
}

/** One part of the bootstrap bundle, or null (then use the part's own endpoint). */
export async function bootPart<T>(part: keyof Boot): Promise<T | null> {
  if (Date.now() - born > 60_000) return null;
  const b = await load();
  return (b?.[part] as T | undefined) ?? null;
}
