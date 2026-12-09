// JEE Main PYQ Google pages inside the app (SEO Phase 1 · pocket 3, owner, 6 Dec 2026): /jee-main/pyq/<year>, /<paper>, /<paper>/q<n>.
// The same markup the build writes (src/seo/pyqMarkup.js), from GET /api/public/pyq. The build's copy stays on screen until this one is drawn.
import React, {useEffect, useLayoutEffect, useState} from 'react';
import {Link, useLocation, useNavigate} from 'react-router-dom';
import 'katex/dist/katex.min.css';
import {api} from '../lib/api';
import {cleanPath, guideHead} from '../seo/Head';
import {ORIGIN, pagesOf, PYQ, subjectPagesOf} from '../seo/pyqMarkup';
import {countTry, dismiss, invite, show, tries, tryFrom} from '../seo/pyqTry';
import {printPaper} from '../seo/pyqPrint';
import {useAuth} from '../lib/auth';
import {Loading} from '../components/Shared';

const shell = path => document.querySelector(`#seo-shell[data-seo-static="${path}"]`);
let tried = null;   // {path, given}: a try made on the built page stays when the app draws its copy

function Missing({path}) {
  useEffect(() => { guideHead({title: 'Page not found | NeetLive.ai', path, index: false}); }, [path]);
  return <div className="container page seo-page" data-testid="pyq-missing"><header className="seo-hero"><h1>This page is not here</h1>
    <p>It may not be ready yet. Every JEE Main previous year paper is on the PYQ page.</p>
    <div className="seo-cta"><Link className="gd-go is-main" to="/jee-main/pyq" data-testid="pyq-missing-all">JEE Main PYQ papers</Link></div></header></div>;
}

export default function PyqPublic() {
  const path = cleanPath(useLocation().pathname), nav = useNavigate(), {user, checking} = useAuth(), guest = !checking && !user;
  const [p, setP] = useState(null), [state, setState] = useState('load');
  useEffect(() => {
    let live = true;
    setP(null); setState('load');
    const m = path.match(PYQ);
    if (!m) { setState('missing'); return undefined; }
    const [, pp, , , sub, chapter] = m, year = /^\d{4}$/.test(pp || '');
    const url = sub ? `/public/pyq/subject/${sub}${chapter ? '/' + chapter : ''}` : year ? '/public/pyq' : '/public/pyq/' + pp;
    api(url).then(d => {
      if (!live) return;
      const found = (sub ? subjectPagesOf([d]) : pagesOf(year ? d.papers || [] : [d])).find(x => x.path === path);
      if (found) { setP(found.kind === 'paper' ? {...found, paper: d} : found); setState('live'); } else setState('missing');
    }, e => live && setState(e.status === 404 ? 'missing' : 'failed'));
    return () => { live = false; };
  }, [path]);
  useEffect(() => { if (p) guideHead({title: p.title, description: p.description, path, index: true, type: 'website'}); }, [p, path]);
  useEffect(() => {
    const on = e => {
      if (dismiss(e)) return;
      const given = tryFrom(e);
      if (given == null) return;
      tried = {path, given};
      const n = countTry();
      if (guest) invite(e.target.closest('.pyq-q'), n);
    };
    document.addEventListener('click', on);
    document.addEventListener('submit', on);
    return () => { document.removeEventListener('click', on); document.removeEventListener('submit', on); };
  }, [path, guest]);
  useLayoutEffect(() => {
    if (!p) return;
    document.title = p.title;   // in the same frame as the page (guideHead then sets the rest)
    const c = document.head.querySelector('link[rel="canonical"]');
    if (c) c.setAttribute('href', ORIGIN + path);
    document.getElementById('seo-shell')?.remove();
    const q = tried && tried.path === path && document.querySelector('.pyq-page .pyq-q');
    if (q && !q.dataset.tried) {
      show(q, tried.given);
      if (guest) invite(q, tries());
    }
    const pdf = user && document.querySelector('.pyq-page [data-pyq-pdf]');
    if (pdf) pdf.textContent = 'Save as PDF';
  }, [p, path, guest, user]);
  if (state !== 'live' && state !== 'load' && shell(path)) return null;   // the page as built stays
  if (state === 'missing') return <Missing path={path}/>;
  if (state === 'failed') return <div className="container page seo-page" data-testid="pyq-failed"><p>This page could not load just now. Please try again.</p></div>;
  if (!p) return shell(path) ? null : <Loading text="Loading…"/>;
  // links inside the markup move within the app (no full reload); new-tab, modified and outside links behave as usual
  const inApp = e => {
    if (user && p.paper && e.target.closest && e.target.closest('[data-pyq-pdf]')) {   // pocket 11: signed in -> the paper as PDF
      e.preventDefault();
      printPaper(p.paper);
      return;
    }
    const el = e.target.closest && e.target.closest('a[href]');
    if (!el || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || el.target) return;
    const href = el.getAttribute('href');
    if (!href || !href.startsWith('/') || href.startsWith('//') || href.startsWith('/api/')) return;
    e.preventDefault();
    nav(href);
    window.scrollTo(0, 0);
  };
  return <div className="container page seo-page pyq-page" data-testid={'pyq-' + p.kind + '-page'} onClick={inApp} dangerouslySetInnerHTML={{__html: p.inner}}/>;
}
