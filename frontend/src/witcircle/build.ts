// Witcircle's mark on the calls to our own server (backend/witcircle.py): a call without it is an old JEELIVE build, which
// keeps getting today's answers. X-WC-Type says the student's exam and class once they are chosen. The website relay
// (/api/jl) sends neither on to jeelive.ai: backend/jl_proxy.py makes its own list of headers.
import { loadType, typeCode } from "./type";

export const WC_BUILD = "1";
void loadType(); // as early as the first call: the kept type is read once, then kept in memory

export function wcHeaders(): Record<string, string> {
  const t = typeCode();
  return t ? { "X-WC-Build": WC_BUILD, "X-WC-Type": t } : { "X-WC-Build": WC_BUILD };
}
