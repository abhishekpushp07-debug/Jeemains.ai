// SEO (seo2.pdf phase 1): the page's head tags in the browser, from the same list the build writes into each page's HTML.
// A path in the list is indexable; every other screen (signed-in, attempt, result, review, admin, unknown) says noindex.
// The list is loaded on its own (not in the first bundle); the page's own HTML already carries the right tags at first load.
import {SITE_ORIGIN} from './origin';
import {useEffect, useState} from 'react';
import {useLocation} from 'react-router-dom';

let SEO = null;
export const load = () => (SEO ? Promise.resolve(SEO) : import('./pages.json').then(m => (SEO = m.default || m)));
export const cleanPath = raw => raw.replace(/\/+$/, '') || '/';

/** The page list (one chunk, shared with RouteHead); null until it has come. */
export function useSeoData() {
  const [s, setS] = useState(SEO);
  useEffect(() => { let live = true; if (!s) load().then(x => { if (live) setS(x); }, () => {}); return () => { live = false; }; }, [s]);
  return s;
}

export const GUIDES = /^\/guides(\/|$)/;
const PYQ_PAGES = /^\/(jee-main|neet-ug)\/pyq\/./;   // features/PyqPublic.js sets their tags (from GET /api/public/pyq)

/** A /guides page's head: indexable only when `index` (a published article or the list); otherwise noindex and no canonical. */
export function guideHead({title, description, path, index, type = 'article', canon = null}) {
  load().then(({site}) => {
    const url = index ? SITE_ORIGIN + path : null;
    document.head.querySelectorAll('script[data-seo-path]').forEach(s => { if (s.dataset.seoPath !== path) s.remove(); });
    document.title = title || site.title;
    meta('name', 'description', description || site.description);
    meta('name', 'robots', index ? null : 'noindex, nofollow');
    canonical(url || canon);
    meta('property', 'og:title', index ? title : null);
    meta('property', 'og:description', index ? description : null);
    meta('property', 'og:url', url);
    meta('property', 'og:type', index ? type : null);
    meta('property', 'og:image', index ? SITE_ORIGIN + site.image : null);
    meta('property', 'og:image:alt', index ? site.imageAlt : null);
    meta('name', 'twitter:card', index ? 'summary_large_image' : null);
    meta('name', 'twitter:title', index ? title : null);
    meta('name', 'twitter:description', index ? description : null);
  }, () => {});
}

function meta(attr, key, content) {
  let m = document.head.querySelector(`meta[${attr}="${key}"]`);
  if (content == null) { if (m) m.remove(); return; }
  if (!m) { m = document.createElement('meta'); m.setAttribute(attr, key); document.head.appendChild(m); }
  m.setAttribute('content', content);
}

function canonical(href) {
  let l = document.head.querySelector('link[rel="canonical"]');
  if (!href) { if (l) l.remove(); return; }
  if (!l) { l = document.createElement('link'); l.setAttribute('rel', 'canonical'); document.head.appendChild(l); }
  l.setAttribute('href', href);
}

function apply({site, pages}, path) {
  if (GUIDES.test(path) || PYQ_PAGES.test(path)) return;   // /guides and PYQ pages set their own tags (features/Guides.js, features/PyqPublic.js)
  const p = pages.find(x => x.path === path), url = p ? SITE_ORIGIN + (path === '/' ? '/' : path) : null;
  document.head.querySelectorAll('script[data-seo-path]').forEach(s => { if (s.dataset.seoPath !== path) s.remove(); });
  if (p) document.title = p.title;
  else if (!/Super Admin/.test(document.title)) document.title = site.title;
  meta('name', 'description', p ? p.description : site.description);
  meta('name', 'robots', p ? null : 'noindex, nofollow');
  canonical(url);
  meta('property', 'og:title', p ? p.title : null);
  meta('property', 'og:description', p ? p.description : null);
  meta('property', 'og:url', url);
  meta('property', 'og:type', p ? 'website' : null);
  meta('property', 'og:image', p ? SITE_ORIGIN + site.image : null);
  meta('property', 'og:image:alt', p ? site.imageAlt : null);
  meta('name', 'twitter:card', p ? 'summary_large_image' : null);
  meta('name', 'twitter:title', p ? p.title : null);
  meta('name', 'twitter:description', p ? p.description : null);
}

export function RouteHead() {
  const {pathname} = useLocation();
  useEffect(() => {
    let live = true;
    const path = cleanPath(pathname), shell = document.getElementById('seo-shell');
    if (shell && shell.dataset.seoStatic !== path) shell.remove();   // the build's copy of another page never hides this one
    load().then(s => { if (live) apply(s, path); }, () => {});
    return () => { live = false; };
  }, [pathname]);
  return null;
}
