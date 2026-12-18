// Witcircle's mark on the calls to our own server (backend/witcircle.py): a call without it is an old JEELIVE build, which
// keeps getting today's answers. X-WC-Type says the student's exam and class once they are chosen. The website relay
// (/api/jl) sends neither on to jeelive.ai: backend/jl_proxy.py makes its own list of headers.
import { ARENA_NEET, ARENA_NEET_CLASS } from "./arenaExam";
import { loadType, typeCode } from "./type";

export const WC_BUILD = "1";
void loadType(); // as early as the first call: the kept type is read once, then kept in memory
// The browser arena (/api/arena, jeelive.ai's own Rapid Fire) is not Witcircle: its calls stay unmarked, as JEELIVE's.
// Opened for NEET (./arenaExam.ts) its calls carry the mark and NEET's type, so the server answers them for NEET.
const ARENA_PAGE = typeof window !== "undefined" && !!window.location?.pathname && /^\/api\/arena(\/|$)/.test(window.location.pathname);

export function wcHeaders(): Record<string, string> {
  if (ARENA_PAGE) return ARENA_NEET ? { "X-WC-Build": WC_BUILD, "X-WC-Type": `neet.${ARENA_NEET_CLASS}` } : {};
  const t = typeCode();
  return t ? { "X-WC-Build": WC_BUILD, "X-WC-Type": t } : { "X-WC-Build": WC_BUILD };
}
