// Phase 133c (REQ-13344, profiling-driven): on web, react-native-web answers every onLayout with its own setTimeout that
// reads offsetWidth/offsetTop up the offsetParent chain. React commits land between those timers, so each read forced a
// fresh page layout — the single biggest self-time item in the India-mid profile (≈270–420 ms per screen open).
// Same numbers, same setTimeout(0) timing: we only batch the reads of one tick together before any callback runs.
import { UIManager } from "react-native";

type Cb = (x: number, y: number, width: number, height: number, left: number, top: number) => void;
type Rect = { width: number; height: number; top: number; left: number };

// identical to react-native-web's getRect
function rect(node: HTMLElement): Rect {
  const height = node.offsetHeight;
  const width = node.offsetWidth;
  let left = node.offsetLeft;
  let top = node.offsetTop;
  let n = node.offsetParent as HTMLElement | null;
  while (n && n.nodeType === 1) {
    left += n.offsetLeft + n.clientLeft - n.scrollLeft;
    top += n.offsetTop + n.clientTop - n.scrollTop;
    n = n.offsetParent as HTMLElement | null;
  }
  top -= window.scrollY;
  left -= window.scrollX;
  return { width, height, top, left };
}

let queue: { node: HTMLElement; parent: HTMLElement; cb: Cb }[] = [];

function flush() {
  const jobs = queue;
  queue = [];
  const out = jobs.map((j) => (j.node.isConnected && j.parent.isConnected ? [rect(j.parent), rect(j.node)] : null));
  jobs.forEach((j, i) => {
    const r = out[i];
    if (!r) return;
    const [p, e] = r;
    j.cb(e.left - p.left, e.top - p.top, e.width, e.height, e.left, e.top);
  });
}

const ui = UIManager as unknown as { measure: (node: HTMLElement, cb: Cb) => void };
ui.measure = (node, cb) => {
  const parent = node && (node.parentNode as HTMLElement | null);
  if (!node || !parent) return;
  if (queue.length === 0) setTimeout(flush, 0);
  queue.push({ node, parent, cb });
};
