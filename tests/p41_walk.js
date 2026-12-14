() => {
  const vis = (e) => { const b = e.getBoundingClientRect(); return b.width > 0 && b.height > 0 && b.right > 0 && b.left < innerWidth; };
  const q = (id) => [...document.querySelectorAll(`[data-testid="${id}"]`)].filter(vis);
  const place = q('college-story-place')[0];
  const front = [...document.querySelectorAll('[data-testid^="college-tab-"]')].filter(e => /^college-tab-(photo|band|text|points|tiles|ranks|list|route|big|chips|seats|links|end)$/.test(e.dataset.testid) && vis(e))[0];
  const kind = front ? front.dataset.testid.replace('college-tab-', '') : 'NONE';
  const bad = [];
  // header
  let hb = 0;
  for (const id of ['college-story-segments', 'college-story-topic', 'college-story-chapter', 'college-story-place', 'college-story-pause', 'college-story-close']) {
    const e = q(id)[0];
    if (!e) { bad.push('hdr-missing:' + id); continue; }
    const b = e.getBoundingClientRect();
    if (b.top < 0 || b.bottom > innerHeight) bad.push('hdr-off:' + id);
    hb = Math.max(hb, b.bottom);
    const anc = []; for (let n = e; n && n !== document.body; n = n.parentElement) { anc.push([n, n.style.pointerEvents]); n.style.pointerEvents = 'auto'; }
    const h = document.elementFromPoint(b.left + b.width / 2, b.top + b.height / 2);
    anc.forEach(([n, v]) => n.style.pointerEvents = v);
    if (!h || !(e === h || e.contains(h) || (id === 'college-story-segments' && h.closest('[data-testid="college-story-segments"]')))) bad.push('hdr-covered:' + id);
  }
  // scrollables anywhere
  const scr = [...document.querySelectorAll('*')].filter(e => { const s = getComputedStyle(e); return /(auto|scroll)/.test(s.overflowY) && e.scrollHeight > e.clientHeight + 1 && vis(e); });
  if (scr.length) bad.push('scrollable:' + scr.length);
  if (document.scrollingElement.scrollHeight > innerHeight + 1) bad.push('doc-scroll');
  if (front) {
    // glass / band / end off-screen or under header
    const boxes = [...front.querySelectorAll('[data-testid="college-story-info"],[data-testid="college-tab-band"],[data-testid="college-story-photo-text"],[data-testid^="college-story-dream"],[data-testid="college-story-compare"],[data-testid="college-story-cutoff"],[data-testid="college-story-next"]')];
    boxes.forEach(e => { const b = e.getBoundingClientRect(); if (b.bottom > innerHeight + 0.5 || b.left < -0.5 || b.right > innerWidth + 0.5) bad.push('off:' + e.dataset.testid + `(${Math.round(b.top)}-${Math.round(b.bottom)})`); if (kind !== 'photo' && kind !== 'band' && b.top < hb - 0.5) bad.push('underhdr:' + e.dataset.testid + `(${Math.round(b.top)}<${Math.round(hb)})`); if (kind === 'band' && b.top < hb - 0.5) bad.push('band-underhdr'); });
    // all text nodes inside front fully on screen and not clipped
    front.querySelectorAll('div[dir="auto"], [dir="auto"]').forEach(e => {
      if (!e.textContent.trim()) return; const b = e.getBoundingClientRect(); if (!b.width) return;
      if (b.bottom > innerHeight + 0.5 || b.top < -0.5 || b.right > innerWidth + 0.5 || b.left < -0.5) bad.push('text-off:' + e.textContent.slice(0, 30));
      if (e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 2) bad.push('text-clip:' + e.textContent.slice(0, 30));
      if (kind !== 'photo' && kind !== 'band' && kind !== 'end' && b.top < hb - 0.5) bad.push('text-underhdr:' + e.textContent.slice(0, 20));
    });
  }
  const src = front ? front.querySelectorAll('[data-testid="college-story-source"]').length : 0;
  const ids = front ? [...new Set([...front.querySelectorAll('[data-testid]')].map(e => e.dataset.testid).filter(t => /^college-(tab|story)-/.test(t)))] : [];
  const title = front ? (front.querySelector('[data-testid="college-tab-title"]') || front.querySelector('[data-testid="college-story-caption"]') || front.querySelector('[data-testid="college-tab-band"] [dir="auto"]') || {}).textContent : '';
  const text = front ? front.innerText.replace(/\s+/g, ' ').slice(0, 400) : '';
  return { place: place ? place.textContent : 'NOPLACE', kind, bad, src, ids, title, text, topic: (q('college-story-topic')[0] || {}).textContent };
}
