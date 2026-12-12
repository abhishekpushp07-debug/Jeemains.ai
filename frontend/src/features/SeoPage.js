// SEO public pages (seo2.pdf phase 3): drawn from src/seo/pages.json, the same text the build writes into the page's HTML.
import React, {useEffect, useLayoutEffect, useState} from 'react';
import {Link, useLocation} from 'react-router-dom';
import {ArrowUpRight} from 'lucide-react';
import {Button} from '../components/ui/button';
import HUBS from '../seo/hubs.json';
import {cleanPath, useSeoData} from '../seo/Head';
import {PlayBadge} from '../components/PlayBadge';
import {Crumbs} from '../components/Crumbs';
import {Loading} from '../components/Shared';
import {api} from '../lib/api';
import {HAS_SHIFTS} from '../lib/examProfile';

const HUB = '/neet-ug/pyq';   // the home exam's public PYQ hub (Phase 31)

/** On the PYQ hub only: a paper's name links to its public page once it has one (the same rule as scripts/prerender.js linkHub). */
function useHubLinks(p) {
  const [names, setNames] = useState(null);
  useEffect(() => {
    if (!p || p.path !== HUB) return undefined;
    let live = true;
    if (!HAS_SHIFTS) api('/public/neet-ug/pyq').then(d => { if (live) setNames({_years: (d.pages || []).filter(x => x.kind === 'year').map(x => x.path)}); }, () => {});   // Phase 87
    else api('/public/pyq').then(d => { if (live) setNames(Object.fromEntries((d.papers || []).map(x => [x.name, HUB + '/' + x.slug]))); }, () => {});
    return () => { live = false; };
  }, [p]);
  if (!p || !names) return p;
  if (names._years) return names._years.length ? {...p, sections: [...(p.sections || []), yearSection(names._years)]} : p;
  return {...p, sections: (p.sections || []).map(s => ({...s, items: s.items && s.items.map(it => (names[it.text] && !it.href ? {...it, href: names[it.text]} : it))}))};
}

export const yearSection = paths => ({h2: 'Papers with free question pages', items: paths.map(to => ({text: `NEET UG ${to.split('/').pop()} paper: questions and answer key`, href: to}))});

const id = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

export const To = ({to, children, testId, ...rest}) => (/^https?:/.test(to)
  ? <a {...rest} href={to} target="_blank" rel="noopener noreferrer" data-testid={testId}>{children}</a>
  : <Link {...rest} to={to} data-testid={testId}>{children}</Link>);

function Section({s}) {
  const List = s.ordered ? 'ol' : 'ul';
  return <section className="seo-section card" data-testid={'seo-section-' + id(s.h2)}><h2>{s.h2}</h2>
    {(s.p || []).map(t => <p key={t}>{t}</p>)}
    {s.items && <List className={s.items.length > 12 ? 'seo-list seo-list-cols' : 'seo-list'}>{s.items.map(it => <li key={it.text + (it.note || '')}>
      {it.href ? <To to={it.href}>{it.text}</To> : <span>{it.text}</span>}{it.note && <em> — {it.note}</em>}</li>)}</List>}
  </section>;
}

function Samples({samples}) {
  if (!samples || !samples.length) return null;
  return <section className="seo-section card" data-testid="seo-samples"><h2>Sample questions</h2>{samples.map((q, i) => <article className="seo-sample" key={q.q} data-testid={'seo-sample-' + i}>
    <h3>{i + 1}. {q.subject}</h3><p>{q.q}</p>
    {q.options && <ol type="A" className="seo-options">{q.options.map(o => <li key={o}>{o}</li>)}</ol>}
    <details data-testid={'seo-sample-answer-' + i}><summary>Answer and explanation</summary><p><b>Answer: {q.answer}.</b> {q.why}</p></details>
  </article>)}</section>;
}

function Faqs({faqs}) {
  if (!faqs || !faqs.length) return null;
  return <section className="seo-section card" data-testid="seo-faqs"><h2>Frequently asked questions</h2>{faqs.map(([q, a], i) => <div className="seo-faq" key={q}>
    <h3 data-testid={'seo-faq-' + i}>{q}</h3><p>{a}</p></div>)}</section>;
}

export default function SeoPage() {
  const path = cleanPath(useLocation().pathname), S = useSeoData();
  const p = useHubLinks(S && S.pages.find(x => x.path === path));
  // the build's own copy of this page (#seo-shell) stays on screen until this one is drawn, then goes in the same frame
  useLayoutEffect(() => { if (p) document.getElementById('seo-shell')?.remove(); }, [p]);
  if (!S) return <Loading text="Loading…"/>;
  if (!p) return null;
  return <div className={'container page seo-page' + (p.class ? ' ' + p.class : '')} data-testid="seo-page">
    <Crumbs crumbs={p.crumbs}/>
    <header className="seo-hero">{p.kicker && <span className="eyebrow" data-testid="seo-kicker">{p.kicker}</span>}
      <h1 data-testid="seo-h1">{p.h1}</h1>{(p.intro || []).map(t => <p key={t}>{t}</p>)}
      {p.cta && <div className="seo-cta">{p.cta.map((c, i) => <Button key={c.href} asChild variant={i ? 'outline' : 'default'} className={i ? '' : 'btn btn-primary'}>
        <To to={c.href} testId={'seo-cta-' + i}>{c.text}{!i && <ArrowUpRight size={17}/>}</To></Button>)}</div>}
    </header>
    {(p.sections || []).map(s => <Section key={s.h2} s={s}/>)}
    <Samples samples={p.samples}/>
    <Faqs faqs={p.faqs}/>
    <section className="seo-section seo-more card" data-testid="seo-more"><h2>More free practice</h2>
      <ul className="seo-hubs">{HUBS.hubs.filter(([, to]) => to !== p.path).map(([n, to]) => <li key={to}><Link to={to} data-testid={'seo-hub-' + id(n)}>{n}</Link></li>)}</ul>
      <PlayBadge testId="seo-play-badge"/></section>
  </div>;
}
