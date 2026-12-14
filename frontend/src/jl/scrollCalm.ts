// Web only (Q-174): while a long arena list scrolls, its glitter rings and sparkles hold still, and they run again a
// moment after it stops. Browsers repaint every turning ring under a moving list; phones run them on the UI thread
// and keep the motion as before.
import { useCallback, useRef } from "react";
import { Platform } from "react-native";

let ready = false;
function addRule() {
  if (ready || typeof document === "undefined") return;
  ready = true;
  const tag = document.createElement("style");
  tag.textContent = "[data-scroll-calm] * { animation-play-state: paused !important; }";
  document.head.appendChild(tag);
}

/** Spread onto a ScrollView: `<ScrollView {...useScrollCalm()} />`. */
export function useScrollCalm() {
  const node = useRef<any>(null), timer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const onScroll = useCallback(() => {
    const el = node.current?.getScrollableNode?.() ?? node.current;
    if (Platform.OS !== "web" || !el?.setAttribute) return;
    addRule();
    if (!timer.current) el.setAttribute("data-scroll-calm", "");
    else clearTimeout(timer.current);
    timer.current = setTimeout(() => { timer.current = null; el.removeAttribute("data-scroll-calm"); }, 180);
  }, []);
  return Platform.OS === "web" ? { ref: node, onScroll, scrollEventThrottle: 16 } : {};
}
