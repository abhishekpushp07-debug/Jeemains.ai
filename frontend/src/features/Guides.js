// NEET Guides (was JEE Guides, owner 5 Dec): /guides and /guides/:slug for everyone, signed out too. The owner uploads the articles in
// Super Admin › Guides; a draft opens here only for the owner (marked, noindex). scripts/prerender.js writes the same markup as
// static HTML for every article published when the site was built; this page then takes over without a flash.
import React, {useEffect, useLayoutEffect, useState} from 'react';
import {Link, useParams} from 'react-router-dom';
import {ArrowUpRight, Clock3} from 'lucide-react';
import {api} from '../lib/api';
import {useAuth} from '../lib/auth';
import {guideHead} from '../seo/Head';
import G from '../seo/guides.json';
import {Crumbs} from '../components/Crumbs';
import {PlayBadge} from '../components/PlayBadge';
import {Loading} from '../components/Shared';

const SLUG = /^[a-z0-9][a-z0-9-]{2,79}$/;
const PRACTICE = [{text: 'Free NEET UG mock tests', href: '/neet-ug/free-mock-tests'}, {text: 'NEET UG previous year papers', href: '/neet-ug/pyq'}];
export const readTime = w => `${Math.max(1, Math.round((w || 0) / 200))} min read`;
const day = t => (t ? new Date(t * 1000).toLocaleDateString('en-IN', {day: 'numeric', month: 'short', year: 'numeric'}) : '');
const shell = () => document.getElementById('seo-shell');

const Seg = ({s}) => (s.t === 'b' ? <strong>{s.v}</strong> : s.t === 'a'
  ? (s.href.startsWith('/') ? <Link to={s.href}>{s.v}</Link> : <a href={s.href} target="_blank" rel="noopener noreferrer">{s.v}</a>) : s.v);
const Line = ({x}) => x.map((s, i) => <Seg key={i} s={s}/>);

function Block({b}) {
  if (b.t === 'h2') return <h2><Line x={b.x}/></h2>;
  if (b.t === 'h3') return <h3><Line x={b.x}/></h3>;
  if (b.t === 'p') return <p><Line x={b.x}/></p>;
  if (b.t === 'img') return <figure className="gd-figure"><img src={(process.env.REACT_APP_BACKEND_URL || '') + b.src} alt={b.alt} loading="lazy" decoding="async"/></figure>;
  if (b.t === 'table') {
    const [head, ...rest] = b.head ? b.rows : [null, ...b.rows];
    return <div className="gd-table" data-testid="guide-table"><table>{head && <thead><tr>{head.map((c, i) => <th key={i}><Line x={c}/></th>)}</tr></thead>}
      <tbody>{rest.map((r, i) => <tr key={i}>{r.map((c, j) => <td key={j}><Line x={c}/></td>)}</tr>)}</tbody></table></div>;
  }
  const L = b.t === 'ol' ? 'ol' : 'ul';
  return <L>{b.items.map((it, i) => <li key={i}><Line x={it}/></li>)}</L>;
}

function Practice({links}) {
  return <section className="seo-section card gd-practice" data-testid="guide-practice"><h2>Practise it now, free</h2>
    <div className="seo-cta">{(links && links.length ? links : PRACTICE).map((l, i) => <Link key={l.href} to={l.href}
      className={'gd-go' + (i ? '' : ' is-main')} data-testid={'guide-practice-' + i}>{l.text}<ArrowUpRight size={16}/></Link>)}</div></section>;
}

const More = () => <section className="seo-section seo-more card" data-testid="guide-more-practice"><h2>More free practice</h2>
  <ul className="seo-hubs"><li><Link to="/guides" data-testid="guide-all-guides">All NEET Guides</Link></li>
    {PRACTICE.map(l => <li key={l.href}><Link to={l.href}>{l.text}</Link></li>)}</ul><PlayBadge testId="guide-play-badge"/></section>;

function Missing({path}) {
  useEffect(() => { guideHead({title: 'Guide not found | NeetLive.ai', path, index: false}); }, [path]);
  return <div className="container page seo-page" data-testid="guide-missing"><Crumbs crumbs={[['Home', '/'], ['NEET Guides', '/guides'], ['Not found', null]]}/>
    <header className="seo-hero"><h1>This guide is not here</h1><p>It may have moved. All published guides are on the guides page.</p>
      <div className="seo-cta"><Link className="gd-go is-main" to="/guides" data-testid="guide-missing-all">All NEET Guides<ArrowUpRight size={16}/></Link></div></header></div>;
}

export function GuideIndex() {
  const [d, setD] = useState(null), [failed, setFailed] = useState(false);
  useEffect(() => { api('/guides').then(setD, () => setFailed(true)); }, []);
  useEffect(() => { if (d) guideHead({title: G.title, description: G.description, path: G.path, index: d.total > 0, type: 'website'}); }, [d]);
  useLayoutEffect(() => { if (d) shell()?.remove(); }, [d]);
  if (failed && shell()) return null;   // the build's copy of this page stays on screen
  if (!d && !failed) return <Loading text="Loading…"/>;
  const items = d ? d.items : [];
  return <div className="container page seo-page gd-page" data-testid="guides-index">
    <Crumbs crumbs={[['Home', '/'], ['NEET Guides', null]]}/>
    <header className="seo-hero"><span className="eyebrow">{G.kicker}</span><h1 data-testid="guides-h1">{G.h1}</h1><p>{G.intro}</p></header>
    {items.length ? <ul className="gd-list" data-testid="guides-list">{items.map(g => <li key={g.slug}><Link to={'/guides/' + g.slug} className="gd-card" data-testid={'guide-card-' + g.slug}>
      <span className="gd-kicker">{g.kicker}</span><strong>{g.h1}</strong><span className="gd-desc">{g.description}</span>
      <span className="gd-meta"><Clock3 size={14}/>{readTime(g.words)}</span></Link></li>)}</ul>
      : <section className="seo-section card" data-testid="guides-empty"><p>{failed ? 'Guides could not load just now. Meanwhile, practise for free:' : G.empty}</p>
        <div className="seo-cta">{PRACTICE.map((l, i) => <Link key={l.href} to={l.href} className={'gd-go' + (i ? '' : ' is-main')}>{l.text}<ArrowUpRight size={16}/></Link>)}</div></section>}
    <More/>
  </div>;
}

export function GuideArticle() {
  const {slug} = useParams(), {user} = useAuth(), path = '/guides/' + slug;
  const [d, setD] = useState(null), [state, setState] = useState('load');
  useEffect(() => {
    let live = true; setD(null); setState('load');
    if (!SLUG.test(slug)) { setState('missing'); return undefined; }
    api('/guides/' + slug).then(x => { if (live) { setD(x); setState('live'); } }, e => {
      if (!live) return;
      if (e.status === 404 && user && user.role === 'owner') {
        api('/admin/guides/' + slug).then(x => { if (live) { setD(x); setState('draft'); } }, () => live && setState('missing'));
      } else setState(e.status === 404 ? 'missing' : 'failed');
    });
    return () => { live = false; };
  }, [slug, user]);
  useEffect(() => { if (d) guideHead({title: d.title, description: d.description, path, index: state === 'live'}); }, [d, state, path]);
  useLayoutEffect(() => { if (d || state === 'missing') shell()?.remove(); }, [d, state]);
  if (state === 'missing') return <Missing path={path}/>;
  if (state === 'failed' && shell()) return null;
  if (state === 'failed') return <div className="container page seo-page" data-testid="guide-failed"><p>This guide could not load just now. Please try again.</p></div>;
  if (!d) return <Loading text="Loading…"/>;
  return <div className="container page seo-page gd-page" data-testid="guide-article">
    <Crumbs crumbs={[['Home', '/'], ['NEET Guides', '/guides'], [d.h1, null]]}/>
    {state === 'draft' && <p className="gd-draft" role="status" data-testid="guide-draft-banner">Draft preview: only you can see this. Publish it in Super Admin › Guides.</p>}
    <header className="seo-hero"><span className="eyebrow">{d.kicker}</span><h1 data-testid="guide-h1">{d.h1}</h1>
      <p className="gd-meta"><Clock3 size={14}/>{readTime(d.words)}{d.updated_at ? ` · Updated ${day(d.updated_at)}` : ''}</p></header>
    <article className="gd-body" data-testid="guide-body">{d.blocks.map((b, i) => <Block key={i} b={b}/>)}</article>
    <Practice links={d.practice}/>
    {d.more && d.more.length > 0 && <section className="seo-section card" data-testid="guide-more"><h2>More NEET Guides</h2>
      <ul className="seo-list">{d.more.map(m => <li key={m.slug}><Link to={'/guides/' + m.slug}>{m.h1}</Link></li>)}</ul></section>}
    <More/>
  </div>;
}
