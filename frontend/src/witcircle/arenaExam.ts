// The browser arena (/api/arena) is jeelive.ai's JEE Rapid Fire. Opened with ?exam=neet (neetlive.ai's Quiz button;
// the owner, 18 Dec 2026) it is NEET's: NEET cards and colours, Witcircle's mark on its calls, and guests only, since the
// neetlive.ai sign-in is not joined to it yet. ?class=11|12|dropper picks the class (12 when not given). This tab keeps
// the choice (sessionStorage), so arena screens and reloads stay NEET; ?exam=jee takes it back. Never in the app.
export type ArenaClass = "11" | "12" | "dropper";

const KEY = "wc.arena.exam.v1";
const CLASSES: readonly string[] = ["11", "12", "dropper"];

function read(): { neet: boolean; cls: ArenaClass } {
  const jee = { neet: false, cls: "12" as ArenaClass };
  try {
    const loc = globalThis.location;
    if (!loc?.pathname || !/^\/api\/arena(\/|$)/.test(loc.pathname)) return jee;
    const q = new URLSearchParams(loc.search || "");
    const exam = (q.get("exam") || "").toLowerCase();
    const store = globalThis.sessionStorage;
    if (exam === "jee") { store?.removeItem(KEY); return jee; }
    if (exam === "neet") {
      const asked = (q.get("class") || "").toLowerCase();
      const cls = (CLASSES.includes(asked) ? asked : "12") as ArenaClass;
      store?.setItem(KEY, cls);
      return { neet: true, cls };
    }
    const kept = store?.getItem(KEY) || "";
    return CLASSES.includes(kept) ? { neet: true, cls: kept as ArenaClass } : jee;
  } catch {
    return jee;
  }
}

const chosen = read();
/** This page is the browser arena opened for NEET. */
export const ARENA_NEET = chosen.neet;
export const ARENA_NEET_CLASS = chosen.cls;
