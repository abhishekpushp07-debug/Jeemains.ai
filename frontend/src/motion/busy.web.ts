// Phase 106 part 2 (REQ-10608): on the web every endless decorative loop is a CSS animation (Reanimated CSS keyframes,
// see src/jl/webLoop.ts). While the page scrolls, and for a moment after a navigation tap, they hold still. They are
// paused, not removed, so each one resumes from the same frame. Only endless animations are touched (their inline style
// says "infinite"), so entrance animations still play. When nothing is moving, a paused frame and a running one look
// the same, and the scroll or transition no longer shares its frames with the loops' style and layer updates.
let off: ReturnType<typeof setTimeout> | undefined;
let until = 0;
let lastBusyEnd = 0; // when the latest busy spell ends (kept after it ended, for whenCalm)
// Phase 106 part 3: loops written as StyleSheet keyframes (react-native-web atomic classes) don't carry "infinite" in
// their inline style, so the rule also lists the classes whose CSS says `animation-iteration-count: infinite`
// (rescanned only when the style sheets have grown).
let rule: HTMLStyleElement | null = null;
let seen = -1;
function refreshRule() {
  if (!rule) return;
  let n = 0;
  const sels: string[] = [];
  for (const sheet of Array.from(document.styleSheets)) {
    let rules: CSSRuleList;
    try { rules = sheet.cssRules; } catch { continue; }
    n += rules.length;
    for (const r of Array.from(rules)) {
      const st = (r as CSSStyleRule).style;
      if (st && st.animationIterationCount === "infinite" && /^\.[\w-]+$/.test((r as CSSStyleRule).selectorText)) sels.push(`html[data-busy] ${(r as CSSStyleRule).selectorText}`);
    }
  }
  if (n === seen) return;
  seen = n;
  rule.textContent = `html[data-busy] [style*="infinite"]${sels.length ? "," + sels.join(",") : ""}{animation-play-state:paused!important}`;
}

export function markBusy(ms = 200) {
  if (typeof document === "undefined") return;
  const root = document.documentElement;
  if (!root.hasAttribute("data-busy")) refreshRule();
  const end = performance.now() + ms;
  if (end <= until) return;
  until = end;
  lastBusyEnd = end;
  if (!root.hasAttribute("data-busy")) root.setAttribute("data-busy", "");
  if (off) clearTimeout(off);
  off = setTimeout(() => { off = undefined; until = 0; root.removeAttribute("data-busy"); }, ms);
}
let installed = false;
export function installBusy() {
  if (installed || typeof document === "undefined") return;
  installed = true;
  const s = document.createElement("style");
  s.textContent = 'html[data-busy] [style*="infinite"]{animation-play-state:paused!important}';
  document.head.appendChild(s);
  rule = s;
  const on = () => markBusy(200);
  addEventListener("scroll", on, { capture: true, passive: true });
  addEventListener("wheel", on, { passive: true });
  addEventListener("touchmove", on, { passive: true });
}

/** Phase 106 part 3: run `f` after `ms`, but only once the page has been calm (no scroll / wheel / touch) for 600 ms and
 *  the browser is idle, so background loads never land in the middle of a scroll. Returns a cancel function. */
export function whenCalm(f: () => void, ms: number): () => void {
  let t: ReturnType<typeof setTimeout> | undefined;
  let h: number | undefined;
  const g = globalThis as { requestIdleCallback?: (f: () => void, o?: { timeout: number }) => number; cancelIdleCallback?: (h: number) => void };
  const tryRun = () => {
    if (performance.now() - lastBusyEnd < 600 || document.documentElement.hasAttribute("data-busy")) { t = setTimeout(tryRun, 300); return; }
    if (g.requestIdleCallback) h = g.requestIdleCallback(f, { timeout: 2000 }); else f();
  };
  t = setTimeout(tryRun, ms);
  return () => { if (t) clearTimeout(t); if (h !== undefined) g.cancelIdleCallback?.(h); };
}
