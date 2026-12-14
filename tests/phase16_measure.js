// Helper injected into the page: measures typed text colour vs the pixel behind it and reports layering.
window.__lum = (c) => { const m = c.match(/[\d.]+/g).map(Number); const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; return 0.2126 * f(m[0]) + 0.7152 * f(m[1]) + 0.0722 * f(m[2]); };
window.__cr = (a, b) => { const x = window.__lum(a), y = window.__lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
window.__inputInfo = (tid) => {
  const el = document.querySelector(`[data-testid="${tid}"]`); if (!el) return null;
  const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
  const top = document.elementFromPoint(r.left + 20, r.top + r.height / 2);
  return { color: cs.color, position: cs.position, zIndex: cs.zIndex, opacity: cs.opacity, bg: cs.backgroundColor, rect: [r.left, r.top, r.width, r.height], topIsInput: top === el, topTag: top ? top.tagName + "." + (top.getAttribute("data-testid") || "") : null };
};
