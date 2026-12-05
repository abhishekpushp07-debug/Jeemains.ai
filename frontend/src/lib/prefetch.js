// Speed plan (5 Dec): while a student is on any page, the browser quietly keeps the next screen ready in its cache at idle priority
// (rel=prefetch): the paper player from every student page, the result screen while a paper is open. Uses the route map that
// scripts/route-preload.js puts in the HTML head; without it (dev server) nothing happens. Nothing on the page changes.
const done = new Set();

function warm(path) {
  const m = window.__jlRoutes;
  if (!m || done.has(path)) return;
  done.add(path);
  const row = m.r.find(([re]) => new RegExp(re).test(path));
  if (!row) return;
  for (const k of m.n[row[1]].split(',')) {
    const href = '/' + m.f[k];
    if (document.querySelector(`link[href="${href}"],script[src="${href}"]`)) continue;
    const l = document.createElement('link');
    l.rel = 'prefetch';
    l.href = href;
    document.head.appendChild(l);
  }
}

export function prefetchNext(pathname) {
  const next = pathname.startsWith('/attempts/') ? '/results/next' : '/attempts/next';
  const later = () => (window.requestIdleCallback ? window.requestIdleCallback(() => warm(next), {timeout: 8000}) : setTimeout(() => warm(next), 3000));
  if (document.readyState === 'complete') later();
  else window.addEventListener('load', later, {once: true});
}
