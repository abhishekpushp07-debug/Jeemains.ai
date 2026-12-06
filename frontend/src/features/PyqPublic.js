// JEE Main PYQ Google pages inside the app (SEO Phase 1 · pocket 3, owner, 6 Dec 2026): /jee-main/pyq/<year>, /<paper>, /<paper>/q<n>.
// The same markup the build writes (src/seo/pyqMarkup.js), from GET /api/public/pyq. The build's copy stays on screen until this one is drawn.
import React, {useEffect, useLayoutEffect, useState} from 'react';
import {Link, useLocation} from 'react-router-dom';
import 'katex/dist/katex.min.css';
import {api} from '../lib/api';
import {cleanPath, guideHead} from '../seo/Head';
import {pagesOf, PYQ} from '../seo/pyqMarkup';
import {Loading} from '../components/Shared';

const shell = path => document.querySelector(`#seo-shell[data-seo-static="${path}"]`);

function Missing({path}) {
  useEffect(() => { guideHead({title: 'Page not found | JEELIVE.AI', path, index: false}); }, [path]);
  return <div className="container page seo-page" data-testid="pyq-missing"><header className="seo-hero"><h1>This page is not here</h1>
    <p>It may not be ready yet. Every JEE Main previous year paper is on the PYQ page.</p>
    <div className="seo-cta"><Link className="gd-go is-main" to="/jee-main/pyq" data-testid="pyq-missing-all">JEE Main PYQ papers</Link></div></header></div>;
}

export default function PyqPublic() {
  const path = cleanPath(useLocation().pathname);
  const [p, setP] = useState(null), [state, setState] = useState('load');
  useEffect(() => {
    let live = true;
    setP(null); setState('load');
    const m = path.match(PYQ);
    if (!m) { setState('missing'); return undefined; }
    const year = /^\d{4}$/.test(m[1]);
    api(year ? '/public/pyq' : '/public/pyq/' + m[1]).then(d => {
      if (!live) return;
      const found = pagesOf(year ? d.papers || [] : [d]).find(x => x.path === path);
      if (found) { setP(found); setState('live'); } else setState('missing');
    }, e => live && setState(e.status === 404 ? 'missing' : 'failed'));
    return () => { live = false; };
  }, [path]);
  useEffect(() => { if (p) guideHead({title: p.title, description: p.description, path, index: true, type: 'website'}); }, [p, path]);
  useLayoutEffect(() => { if (p) document.getElementById('seo-shell')?.remove(); }, [p]);
  if (state !== 'live' && state !== 'load' && shell(path)) return null;   // the page as built stays
  if (state === 'missing') return <Missing path={path}/>;
  if (state === 'failed') return <div className="container page seo-page" data-testid="pyq-failed"><p>This page could not load just now. Please try again.</p></div>;
  if (!p) return shell(path) ? null : <Loading text="Loading…"/>;
  return <div className="container page seo-page pyq-page" data-testid={'pyq-' + p.kind + '-page'} dangerouslySetInnerHTML={{__html: p.inner}}/>;
}
