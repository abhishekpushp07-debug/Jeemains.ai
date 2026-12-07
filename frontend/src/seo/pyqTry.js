// Try It Free (SEO Phase 1 · pocket 6, owner 6 Dec 2026): on a PYQ question page a student taps an option (or types a number) and sees
// right or wrong at once; then the solution opens. Works on the built page and on the app's copy. Nothing is sent or saved.
const num = v => Number(String(v).trim().replace(/,/g, ''));
const keysOf = q => (q.dataset.answer || '').split(',').map(k => k.trim()).filter(Boolean);
const RANGE = /^(-?\d*\.?\d+)\s*(?:to|–|—|-)\s*(-?\d*\.?\d+)$/;

export function isRight(type, keys, given) {
  if (type === 'mcq') return keys.includes(given);
  const g = num(given);
  if (!Number.isFinite(g)) return false;
  return keys.some(k => {
    const r = k.match(RANGE);
    if (r) return g >= Math.min(+r[1], +r[2]) - 1e-9 && g <= Math.max(+r[1], +r[2]) + 1e-9;
    const n = num(k);
    return Number.isFinite(n) && Math.abs(g - n) <= 1e-6 * Math.max(1, Math.abs(n));
  });
}

/** Marks the question with the student's answer, says right or wrong, and opens the solution. */
export function show(q, given) {
  const keys = keysOf(q), mcq = q.dataset.type === 'mcq', ok = isRight(q.dataset.type, keys, given);
  q.dataset.tried = ok ? 'right' : 'wrong';
  q.querySelectorAll('.pyq-opt').forEach(b => {
    b.disabled = true;
    b.setAttribute('aria-pressed', String(b.dataset.key === given));
    if (keys.includes(b.dataset.key)) b.classList.add('is-key');
    else if (b.dataset.key === given) b.classList.add('is-wrong');
  });
  const input = q.querySelector('.pyq-try-num input');
  if (input && !input.value) input.value = given;
  q.querySelectorAll('.pyq-try-num input, .pyq-try-num button').forEach(x => { x.disabled = true; });
  const v = q.querySelector('.pyq-verdict'), key = mcq ? keys.map(k => `(${k})`).join(' or ') : keys.join(' or ');
  if (v) {
    v.className = 'pyq-verdict ' + (ok ? 'is-right' : 'is-wrong');
    v.textContent = ok ? `Correct! The answer is ${key}.` : `Not this one. The answer is ${key}.`;
  }
  const d = q.closest('#seo-shell, .pyq-page')?.querySelector('.pyq-reveal');
  if (d) d.open = true;
}

/** A click or submit anywhere on the page: the student's answer if it was a try (after showing it), else null. */
export function tryFrom(e) {
  const q = e.target && e.target.closest && e.target.closest('.pyq-q');
  if (!q) return null;
  if (e.type === 'submit') e.preventDefault();
  if (q.dataset.tried) return null;
  if (e.type === 'submit') {
    const val = (q.querySelector('.pyq-try-num input')?.value || '').trim(), v = q.querySelector('.pyq-verdict');
    if (!val || !Number.isFinite(num(val))) {
      if (v) { v.className = 'pyq-verdict is-hint'; v.textContent = 'Type a number, like 12 or 2.5.'; }
      return null;
    }
    show(q, val);
    return val;
  }
  const b = e.target.closest('.pyq-opt');
  if (!b || b.disabled) return null;
  show(q, b.dataset.key);
  return b.dataset.key;
}

// pocket 6c: after 3 tries in this browser, a signed-out student gets one quiet card under the answer (no wall, no pop-up)
const TRIES = 'jl_pyq_tries', OFF = 'jl_pyq_invite_off', NEXT = encodeURIComponent('/exams/jee-main/pyq');
export const tries = () => { try { return parseInt(localStorage.getItem(TRIES), 10) || 0; } catch (e) { return 0; } };

export function countTry() {
  const n = Math.min(999, tries() + 1);
  try { localStorage.setItem(TRIES, String(n)); } catch (e) { /* private mode: count stays 0 */ }
  return n;
}

export function invite(q, n) {
  try { if (sessionStorage.getItem(OFF)) return; } catch (e) { /* private mode */ }
  if (!q || n < 3 || q.querySelector('.pyq-invite')) return;
  q.querySelector('.pyq-verdict')?.insertAdjacentHTML('afterend', `<aside class="pyq-invite" data-testid="pyq-invite"><p><b>${n} questions tried.</b> `
    + 'Sit a full JEE Main PYQ paper as a real timed test, with your score and every solution. Free.</p><div class="pyq-invite-go">'
    + `<a class="btn btn-primary" href="/signup?next=${NEXT}" data-testid="pyq-invite-signup">Sign up free</a>`
    + `<a class="pyq-invite-login" href="/login?next=${NEXT}" data-testid="pyq-invite-login">Sign in</a>`
    + '<button type="button" class="pyq-invite-off" data-testid="pyq-invite-dismiss">Not now</button></div></aside>');
}

/** "Not now" on the card: gone, and no card again in this visit. True when the click was that. */
export function dismiss(e) {
  const b = e.type === 'click' && e.target.closest && e.target.closest('.pyq-invite-off');
  if (!b) return false;
  try { sessionStorage.setItem(OFF, '1'); } catch (err) { /* private mode */ }
  b.closest('.pyq-invite')?.remove();
  return true;
}
