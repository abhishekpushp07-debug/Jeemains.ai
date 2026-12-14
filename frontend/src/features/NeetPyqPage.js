// Phase 87 (G10 I): the NEET UG PYQ public pages inside the app: /neet-ug/pyq/<year> and /neet-ug/pyq/<year>/q<n>. The markup is the
// backend's (GET /api/public/neet-ug/pyq/page, the same as the no-JS HTML and the build); 404 while "PYQ pages" is Off or the question is held.
import React, {useEffect, useLayoutEffect, useState} from 'react';
import {Link, useLocation} from 'react-router-dom';
import 'katex/dist/katex.min.css';
import {api} from '../lib/api';
import {cleanPath, guideHead} from '../seo/Head';
import {drawTex} from '../seo/texSpans';
import {Loading} from '../components/Shared';

function Missing({path}) {
  useEffect(() => { guideHead({title: 'Page not found | NeetLive.ai', path, index: false}); }, [path]);
  return <div className="container page seo-page" data-testid="pyq-missing"><header className="seo-hero"><h1>This page is not here</h1>
    <p>It may not be ready yet. Every NEET UG previous year paper is on the PYQ page.</p>
    <div className="seo-cta"><Link className="gd-go is-main" to="/neet-ug/pyq" data-testid="pyq-missing-all">NEET UG PYQ papers</Link></div></header></div>;
}

function useLd(p, path) {
  useEffect(() => {
    if (!p) return undefined;
    const tags = p.ld.map(o => {
      const s = document.createElement('script');
      s.type = 'application/ld+json'; s.dataset.seoPath = path; s.text = JSON.stringify(o).replace(/</g, '\\u003c');
      document.head.appendChild(s); return s;
    });
    return () => tags.forEach(s => s.remove());
  }, [p, path]);
}

export default function NeetPyqPage() {
  const path = cleanPath(useLocation().pathname);
  const [p, setP] = useState(null), [state, setState] = useState('load');
  useEffect(() => {
    let live = true;
    setP(null); setState('load');
    api('/public/neet-ug/pyq/page?path=' + encodeURIComponent(path)).then(d => { if (live) { setP({...d, html: drawTex(d.inner)}); setState('live'); } },
      e => live && setState(e.status === 404 ? 'missing' : 'failed'));
    return () => { live = false; };
  }, [path]);
  useEffect(() => { if (p) guideHead({title: p.title, description: p.description, path, index: !!p.index, type: 'website', canon: p.canonical}); }, [p, path]);
  useLd(p, path);
  useLayoutEffect(() => { if (p || state === 'missing') document.getElementById('seo-shell')?.remove(); }, [p, state]);
  if (state === 'missing') return <Missing path={path}/>;
  if (state === 'failed') return <div className="container page seo-page" data-testid="pyq-failed"><p>This page could not load just now. Please try again.</p></div>;
  if (!p) return <Loading text="Loading…"/>;
  return <div className="container page seo-page pyq-page" data-testid={'pyq-page-' + p.kind} dangerouslySetInnerHTML={{__html: p.html}}/>;
}
