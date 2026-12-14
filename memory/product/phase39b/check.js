// Phase 39b proof helper: every visible text (inside opt.root when given) with its box and colour, plus cut text.
// The background is read from the screenshot pixels around each box (shoot.py), so photos and gradients count.
(opt) => {
  const root = opt.root ? document.querySelector(`[data-testid="${opt.root}"]`) : document.querySelector("#root");
  const items = [], cuts = [];
  if (!root) return { items, cuts };
  root.querySelectorAll("div[dir='auto'], span").forEach((el) => {
    if (![...el.childNodes].some((x) => x.nodeType === 3 && x.textContent.trim())) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    let op = 1;
    for (let e = el; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.display === "none" || s.visibility === "hidden") return; op *= +s.opacity; }
    if (op < 0.5) return;
    const s = getComputedStyle(el);
    items.push({ t: el.textContent.trim().slice(0, 40), x: r.left, y: r.top, w: r.width, h: r.height, c: s.color, big: parseFloat(s.fontSize) >= 18 || (parseFloat(s.fontSize) >= 14 && +s.fontWeight >= 600) });
    const clip = s.overflow === "hidden" || s.textOverflow === "ellipsis" || s.webkitLineClamp !== "none";
    if (clip && (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 3)) cuts.push(`${el.textContent.trim().slice(0, 40)} (${el.scrollWidth}x${el.scrollHeight} in ${el.clientWidth}x${el.clientHeight})`);
    let scroller = false; for (let e = el.parentElement; e; e = e.parentElement) { const ox = getComputedStyle(e).overflowX; if (ox === "auto" || ox === "scroll") { scroller = true; break; } }
    if (!scroller && (r.right > innerWidth + 1 || r.left < -1)) cuts.push("offscreen: " + el.textContent.trim().slice(0, 30)); // a horizontal rail scrolls on purpose
  });
  return { items, cuts };
}
