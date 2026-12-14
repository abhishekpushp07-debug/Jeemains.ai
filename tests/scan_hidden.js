() => {
  const root = document.querySelector('[data-testid="college-story-viewer"]');
  if (!root) return { err: 'no viewer' };
  const hiddenAnc = (el) => { for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.opacity === '0' || cs.visibility === 'hidden') return true; } return false; };
  const desc = (el) => { const t = el.closest('[data-testid]'); return (t ? t.getAttribute('data-testid') : el.tagName) + '|' + (el.textContent || '').slice(0, 30); };
  const all = [...root.querySelectorAll('*')];
  const inter = all.filter((e) => ['button', 'link'].includes(e.getAttribute('role')) || e.tabIndex >= 0);
  const hiddenInter = inter.filter(hiddenAnc);
  const W = innerWidth, H = innerHeight;
  const leaks = [], peAuto = [];
  for (const e of hiddenInter) {
    if (getComputedStyle(e).pointerEvents !== 'none') peAuto.push(desc(e));
    const r = e.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (cx < 0 || cy < 0 || cx > W || cy > H) continue;
    const hit = document.elementFromPoint(cx, cy);
    if (hit && hiddenAnc(hit)) leaks.push(desc(e) + ' -> ' + desc(hit));
  }
  const grid = [];
  for (let y = 10; y < H; y += 20) for (let x = 10; x < W; x += 30) {
    const hit = document.elementFromPoint(x, y);
    if (hit && hiddenAnc(hit)) grid.push(`${x},${y}:${desc(hit)}`);
  }
  const place = document.querySelector('[data-testid="college-story-place"]');
  const kind = document.querySelector('[data-testid^="college-tab-"]');
  return { place: place && place.textContent, kind: kind && kind.getAttribute('data-testid'), hiddenInter: hiddenInter.length, peAuto: peAuto.slice(0, 5), peAutoN: peAuto.length, leaks: leaks.slice(0, 5), leaksN: leaks.length, grid: grid.slice(0, 5), gridN: grid.length };
}
