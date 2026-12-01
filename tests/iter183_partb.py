# iter183 PART B helper snippet (used inside browser_automation): reads one question of the open attempt.
QINFO_JS = """() => {
  const q = s => document.querySelector(`[data-testid="${s}"]`);
  const txt = s => (q(s) ? q(s).innerText.replace(/\\n/g,' ') : null);
  const imgs = Array.from(document.querySelectorAll('[data-testid^="player-piece-"], [data-testid^="question-image-"]'))
     .filter(e => /piece-\\d+$|question-image-\\d+-\\d+$|piece-\\d+-loading$|-retry$/.test(e.dataset.testid))
     .map(e => { const im = e.tagName === 'IMG' ? e : e.querySelector('img');
       const bg = getComputedStyle(e).backgroundImage;
       return e.dataset.testid + ':' + (im ? (im.complete && im.naturalWidth > 0 ? ('ok' + im.naturalWidth + 'x' + im.naturalHeight + ' shown' + Math.round(im.getBoundingClientRect().width) + 'x' + Math.round(im.getBoundingClientRect().height)) : 'BROKEN') : (bg && bg !== 'none' ? 'bg' : 'noimg')); });
  const opts = Array.from(document.querySelectorAll('[data-testid^="player-option-"]'))
     .filter(e => /^player-option-[A-Z0-9]+$/.test(e.dataset.testid)).map(e => e.getAttribute('aria-label'));
  const inp = q('player-integer-input');
  return { pos: txt('player-subject-position'), timer: txt('player-timer'), save: txt('player-save-status'),
     mark: q('player-mark-button') ? q('player-mark-button').getAttribute('aria-label') : null,
     integer: inp ? inp.value : null, opts, imgs,
     cards: document.querySelectorAll('[data-testid^="player-option-paper-"]').length,
     counts: [txt('player-count-answered'), txt('player-count-marked'), txt('player-count-left')] };
}"""
