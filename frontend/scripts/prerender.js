/* SEO (seo2.pdf phases 1, 2, 4): after `craco build`, write real HTML for every public page and the sitemap. Plain Node, no browser.
 * For each page of src/seo/pages.json: build/<path>.html and build/<path>/index.html (home: build/index.html) = the app's own
 * index.html with that page's title, description, canonical, Open Graph / Twitter tags and JSON-LD, plus the page's text:
 * - a page drawn by SeoPage: the same markup as SeoPage in #seo-shell before #root; it shows at first paint and SeoPage removes it
 *   once React has drawn the same page (CSS keeps #root hidden while the shell is there, so nothing flashes);
 * - a page with its own screen (home, privacy, series, rank): a plain text block inside #root, hidden at once when JavaScript runs.
 * build/sitemap.xml lists only these pages. A failure here never fails the build: the site then ships exactly as before.
 * build/index.html (home) is also the host's answer to every unknown address: it carries home's canonical / og:url for clients
 * without JavaScript, and a tiny first script in <head> removes them and adds noindex on any address that is not one of these pages. */
const fs = require('fs');
const path = require('path');
// this runs as its own node process after craco: read frontend/.env like craco.config.js does (values already set win)
require('dotenv').config({path: path.join(__dirname, '..', '.env')});

const BUILD = path.join(__dirname, '..', 'build');
const {withRoutePreload} = require('./route-preload');
const {withEarlyReads} = require('./early-reads');
const SEO = require('../src/seo/pages.json');
const BRAND = require('../src/brand.json');
const {SITE_ORIGIN} = require('../src/seo/origin');
const HUBS = require('../src/seo/hubs.json');
const GUIDE = require('../src/seo/guides.json');
const PYQM = require('../src/seo/pyqMarkup');
const {drawTex} = require('../src/seo/texSpans');
const LOCAL_SITE = require('../src/exam-site.json');
const NEET_PYQ = LOCAL_SITE.shifts === false;
const NEET_SITE = (LOCAL_SITE.home || 'jee-main') !== 'jee-main';   // Phase 89: the redirect files and the 404 page words are NeetLive's
const {split} = require('./sitemap-split');
const REDIRECTS = NEET_SITE ? require('../src/seo/redirects.json').redirects : {};   // Phase 87: NeetLive's PYQ pages come ready-made from GET /api/public/neet-ug/pyq?full=1
const PRIVATE = ['login', 'signup', 'forgot-pin', 'owner-login', 'super-admin', 'studio', 'exams', 'exams/neet-ug', 'profile', 'home'];   // Phase 89: the catalogue and a student's own screens need sign-in  // never in search (5 Dec: Google had listed them)
const {site} = SEO;
const PLAY_STORE = process.env.REACT_APP_PLAY_STORE_URL || '';  // Phase 6: build configuration, empty = no app links
const PLAY = PLAY_STORE ? PLAY_STORE + '&utm_source=website&utm_medium=badge' : '';
const BTN = 'jeelive-button inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium transition-colors h-9 px-4 py-2';

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const abs = p => SITE_ORIGIN + (p === '/' ? '/' : p);
const ext = h => /^https?:/.test(h);
const a = (to, text, cls) => `<a${cls ? ` class="${cls}"` : ''} href="${esc(to)}"${ext(to) ? ' target="_blank" rel="noopener noreferrer"' : ''}>${text}</a>`;
const ld = (obj, p) => `<script type="application/ld+json" data-seo-path="${esc(p.path)}">${JSON.stringify(obj).replace(/</g, '\\u003c')}</script>`;

function structured(p) {
  const out = [];
  if (p.path === '/') {
    // Phase 89 (REQ-466): the site's own name and strapline where pages.json gives them (NeetLive: "neetlive.ai", "Crack NEET with Live Power")
    const name = site.ld_name || site.name, slogan = site.slogan ? {slogan: site.slogan} : {};
    out.push({'@context': 'https://schema.org', '@type': 'Organization', name, url: abs('/'), logo: SITE_ORIGIN + site.logo, ...slogan, ...(PLAY_STORE ? {sameAs: [PLAY_STORE]} : {})});
    out.push({'@context': 'https://schema.org', '@type': 'WebSite', name, url: abs('/'), inLanguage: 'en-IN', ...(site.slogan ? {description: site.slogan} : {})});
    if (PLAY_STORE) out.push({'@context': 'https://schema.org', '@type': 'MobileApplication', name: site.name, operatingSystem: 'ANDROID',
      applicationCategory: 'EducationalApplication', url: PLAY_STORE, offers: {'@type': 'Offer', price: '0', priceCurrency: 'INR'}});
  }
  if (p.crumbs && p.crumbs.length > 1) {
    out.push({'@context': 'https://schema.org', '@type': 'BreadcrumbList', itemListElement: p.crumbs.map(([name, to], i) => ({
      '@type': 'ListItem', position: i + 1, name, item: abs(to || p.path)}))});
  }
  const list = (p.sections || []).find(s => s.itemlist);
  if (list) {
    out.push({'@context': 'https://schema.org', '@type': 'ItemList', name: list.h2, itemListElement: list.items.map((it, i) => ({
      '@type': 'ListItem', position: i + 1, name: it.note ? `${it.text} (${it.note})` : it.text,
      ...(it.href && !ext(it.href) ? {url: abs(it.href.split('?')[0])} : {})}))});
  }
  if (p.faqs && p.faqs.length) {
    out.push({'@context': 'https://schema.org', '@type': 'FAQPage', mainEntity: p.faqs.map(([q, ans]) => ({
      '@type': 'Question', name: q, acceptedAnswer: {'@type': 'Answer', text: ans}}))});
  }
  if (p.contact) {   // the Contact page (6 Dec): who runs the site and how to reach them
    const c = p.contact;
    out.push({'@context': 'https://schema.org', '@type': 'ContactPage', name: p.title, url: abs(p.path)});
    out.push({'@context': 'https://schema.org', '@type': 'Organization', name: site.name, legalName: c.company, url: abs('/'), logo: SITE_ORIGIN + site.logo,
      email: c.email, contactPoint: {'@type': 'ContactPoint', email: c.email, contactType: 'customer support'}});
  }
  if (p.article) {
    const t = s => new Date(s * 1000).toISOString();
    out.push({'@context': 'https://schema.org', '@type': 'Article', headline: p.h1, description: p.description, inLanguage: 'en-IN',
      mainEntityOfPage: abs(p.path), image: SITE_ORIGIN + site.image, author: {'@type': 'Organization', name: site.name, url: abs('/')},
      publisher: {'@type': 'Organization', name: site.name, logo: {'@type': 'ImageObject', url: SITE_ORIGIN + site.logo}},
      ...(p.article.published_at ? {datePublished: t(p.article.published_at)} : {}), ...(p.article.updated_at ? {dateModified: t(p.article.updated_at)} : {})});
  }
  if (p.ld) p.ld.forEach(o => out.push(o));   // PYQ pages: Quiz / ItemList (src/seo/pyqMarkup.js)
  return out.map(o => ld(o, p)).join('');
}

function head(p) {
  const url = abs(p.path);
  return [
    `<link rel="canonical" href="${esc(url)}"/>`,
    `<meta property="og:title" content="${esc(p.title)}"/>`,
    `<meta property="og:description" content="${esc(p.description)}"/>`,
    `<meta property="og:type" content="${p.article ? 'article' : 'website'}"/>`,
    `<meta property="og:url" content="${esc(url)}"/>`,
    `<meta property="og:image" content="${esc(SITE_ORIGIN + site.image)}"/>`,
    `<meta property="og:image:width" content="1200"/><meta property="og:image:height" content="630"/>`,
    `<meta property="og:image:alt" content="${esc(site.imageAlt)}"/>`,
    `<meta property="og:site_name" content="${esc(site.name)}"/>`,
    `<meta property="og:locale" content="en_IN"/>`,
    `<meta name="twitter:card" content="summary_large_image"/>`,
    `<meta name="twitter:title" content="${esc(p.title)}"/>`,
    `<meta name="twitter:description" content="${esc(p.description)}"/>`,
    `<meta name="twitter:image" content="${esc(SITE_ORIGIN + site.image)}"/>`,
    structured(p),
    p.katex ? '<link rel="stylesheet" href="/katex/katex.min.css"/>' : '',
    p.noindex ? '<meta name="robots" content="noindex, nofollow"/>' : '',
    p.path === '/' && site.google_site_verification ? `<meta name="google-site-verification" content="${esc(site.google_site_verification)}"/>` : '',   // Search Console slot (owner)
  ].join('');
}

const crumbs = p => (p.crumbs && p.crumbs.length > 1
  ? `<nav class="seo-crumbs" aria-label="Breadcrumb"><ol>${p.crumbs.map(([n, to], i) => `<li>${i < p.crumbs.length - 1 ? a(to, esc(n)) : `<span aria-current="page">${esc(n)}</span>`}</li>`).join('')}</ol></nav>`
  : '');
const hubs = p => `<ul class="seo-hubs">${HUBS.hubs.filter(([, to]) => to !== p.path).map(([n, to]) => `<li>${a(to, esc(n))}</li>`).join('')}</ul>`;
const badge = !PLAY ? '' : `<a class="play-badge" href="${esc(PLAY)}" target="_blank" rel="noopener noreferrer"><img src="/brand/google-play-badge.png" alt="Get it on Google Play" width="564" height="168" decoding="async"/></a>`;

// the same markup as src/features/SeoPage.js
function shell(p) {
  const h = [crumbs(p), '<header class="seo-hero">'];
  if (p.kicker) h.push(`<span class="eyebrow">${esc(p.kicker)}</span>`);
  h.push(`<h1>${esc(p.h1)}</h1>`);
  (p.intro || []).forEach(t => h.push(`<p>${esc(t)}</p>`));
  if (p.cta) h.push(`<div class="seo-cta">${p.cta.map((c, i) => a(c.href, esc(c.text), i ? `${BTN} border border-input shadow-sm` : `${BTN} bg-primary text-primary-foreground shadow btn btn-primary`)).join('')}</div>`);
  h.push('</header>');
  (p.sections || []).forEach(s => {
    const tag = s.ordered ? 'ol' : 'ul';
    h.push(`<section class="seo-section card"><h2>${esc(s.h2)}</h2>${(s.p || []).map(t => `<p>${esc(t)}</p>`).join('')}`);
    if (s.items) h.push(`<${tag} class="${s.items.length > 12 ? 'seo-list seo-list-cols' : 'seo-list'}">${s.items.map(it => `<li>${it.href ? a(it.href, esc(it.text)) : `<span>${esc(it.text)}</span>`}${it.note ? `<em> — ${esc(it.note)}</em>` : ''}</li>`).join('')}</${tag}>`);
    h.push('</section>');
  });
  if (p.samples && p.samples.length) {
    h.push('<section class="seo-section card"><h2>Sample questions</h2>');
    p.samples.forEach((q, i) => h.push(`<article class="seo-sample"><h3>${i + 1}. ${esc(q.subject)}</h3><p>${esc(q.q)}</p>`
      + (q.options ? `<ol type="A" class="seo-options">${q.options.map(o => `<li>${esc(o)}</li>`).join('')}</ol>` : '')
      + `<details><summary>Answer and explanation</summary><p><b>Answer: ${esc(q.answer)}.</b> ${esc(q.why)}</p></details></article>`));
    h.push('</section>');
  }
  if (p.faqs && p.faqs.length) h.push(`<section class="seo-section card"><h2>Frequently asked questions</h2>${p.faqs.map(([q, ans]) => `<div class="seo-faq"><h3>${esc(q)}</h3><p>${esc(ans)}</p></div>`).join('')}</section>`);
  h.push(`<section class="seo-section seo-more card"><h2>More free practice</h2>${hubs(p)}${badge}</section>`);
  const logo = `<a class="logo simple-brand official-brand" href="/" aria-label="${esc(BRAND.name)} home"><img class="official-logo seo-logo-l" src="${BRAND.logoLight}" alt="${esc(BRAND.name)}" width="${BRAND.logoWidth}" height="${BRAND.logoHeight}"/><img class="official-logo seo-logo-d" src="${BRAND.logoDark}" alt="" width="${BRAND.logoWidth}" height="${BRAND.logoHeight}"/></a>`;
  return `<div id="seo-shell" data-seo-static="${esc(p.path)}"><header class="site-header simple-header"><div class="container header-inner">${logo}</div></header>`
    + `<main><div class="container page seo-page${p.class ? ' ' + esc(p.class) : ''}">${h.join('')}</div></main></div>`;
}

// a page with its own screen: plain text for crawlers without JavaScript, hidden as soon as JavaScript runs
function plain(p) {
  const h = [crumbs(p), `<h1>${esc(p.h1)}</h1>`];
  (p.intro || []).forEach(t => h.push(`<p>${esc(t)}</p>`));
  (p.sections || []).forEach(s => h.push(`<section><h2>${esc(s.h2)}</h2><ul>${(s.items || []).map(it => `<li>${it.href ? a(it.href, esc(it.text)) : esc(it.text)}</li>`).join('')}</ul></section>`));
  h.push(`<nav aria-label="Free practice">${hubs(p)}</nav>${PLAY ? `<p>${a(PLAY, 'Get it on Google Play')}</p>` : ''}`);
  return `<div class="seo-static" data-seo-static="${esc(p.path)}">${h.join('')}</div>`;
}

// only in build/index.html, which also answers unknown addresses: off a listed page, no canonical / og:url and noindex (as RouteHead).
// /guides addresses are left to features/Guides.js (an article published after this build is still a real page there).
const guard = known => `<script>(function(){var k=${JSON.stringify(known)},p=location.pathname.replace(/\\/+$/,'')||'/';`
  + `if(k.indexOf(p)>-1||/^\\/guides(\\/|$)/.test(p)||${PYQM.PYQ}.test(p)||/^\\/neet-ug\\/pyq\\/\\d{4}(\\/q\\d+)?$/.test(p))return;var h=document.head;['link[rel="canonical"]','meta[property="og:url"]'].forEach(function(s){var e=h.querySelector(s);if(e)e.remove()});`
  + `var m=document.createElement('meta');m.name='robots';m.content='noindex, nofollow';h.appendChild(m)})();</script>`;

// ---- JEE Guides: the articles published when the site is built (GET /api/guides?full=1), same markup as features/Guides.js ----
const PRACTICE = [{text: 'Free NEET UG mock tests', href: '/neet-ug/free-mock-tests'}, {text: 'NEET UG previous year papers', href: '/neet-ug/pyq'}];
const readTime = w => `${Math.max(1, Math.round((w || 0) / 200))} min read`;
const day = t => new Date(t * 1000).toLocaleDateString('en-IN', {day: 'numeric', month: 'short', year: 'numeric'});
const line = x => x.map(s => (s.t === 'b' ? `<strong>${esc(s.v)}</strong>` : s.t === 'a' && s.href ? a(s.href, esc(s.v)) : esc(s.v))).join('');
const API_BASE = (process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, '');
const table = b => { const [h, ...r] = b.head ? b.rows : [null, ...b.rows];
  return `<div class="gd-table"><table>${h ? `<thead><tr>${h.map(c => `<th>${line(c)}</th>`).join('')}</tr></thead>` : ''}<tbody>${r.map(x => `<tr>${x.map(c => `<td>${line(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`; };
const block = b => (b.t === 'h2' || b.t === 'h3' || b.t === 'p' ? `<${b.t}>${line(b.x)}</${b.t}>`
  : b.t === 'img' ? `<figure class="gd-figure"><img src="${esc(API_BASE + b.src)}" alt="${esc(b.alt)}" loading="lazy" decoding="async"/></figure>`
  : b.t === 'table' ? table(b)
  : `<${b.t === 'ol' ? 'ol' : 'ul'}>${b.items.map(it => `<li>${line(it)}</li>`).join('')}</${b.t === 'ol' ? 'ol' : 'ul'}>`);
const go = (l, i) => a(l.href, esc(l.text), 'gd-go' + (i ? '' : ' is-main'));
const moreFree = `<section class="seo-section seo-more card"><h2>More free practice</h2><ul class="seo-hubs"><li>${a('/guides', 'All ' + GUIDE.h1)}</li>`
  + `${PRACTICE.map(l => `<li>${a(l.href, esc(l.text))}</li>`).join('')}</ul>${badge}</section>`;
const page = (path, body, cls = 'gd-page') => `<div id="seo-shell" data-seo-static="${esc(path)}"><header class="site-header simple-header"><div class="container header-inner">`
  + `<a class="logo simple-brand official-brand" href="/" aria-label="${esc(BRAND.name)} home"><img class="official-logo seo-logo-l" src="${BRAND.logoLight}" alt="${esc(BRAND.name)}" width="${BRAND.logoWidth}" height="${BRAND.logoHeight}"/><img class="official-logo seo-logo-d" src="${BRAND.logoDark}" alt="" width="${BRAND.logoWidth}" height="${BRAND.logoHeight}"/></a>`
  + `</div></header><main><div class="container page seo-page ${cls}">${body}</div></main></div>`;

function guideShell(p) {
  const g = p.article, more = p.more.length ? `<section class="seo-section card"><h2>More ${esc(GUIDE.h1)}</h2><ul class="seo-list">${p.more.map(m => `<li>${a('/guides/' + m.slug, esc(m.h1))}</li>`).join('')}</ul></section>` : '';
  return page(p.path, crumbs(p) + `<header class="seo-hero"><span class="eyebrow">${esc(g.kicker)}</span><h1>${esc(g.h1)}</h1>`
    + `<p class="gd-meta">${readTime(g.words)}${g.updated_at ? ` · Updated ${day(g.updated_at)}` : ''}</p></header>`
    + `<article class="gd-body">${g.blocks.map(block).join('')}</article>`
    + `<section class="seo-section card gd-practice"><h2>Practise it now, free</h2><div class="seo-cta">${(g.practice && g.practice.length ? g.practice : PRACTICE).map(go).join('')}</div></section>`
    + more + moreFree);
}

function indexShell(p) {
  const cards = p.items.map(g => `<li><a class="gd-card" href="/guides/${esc(g.slug)}"><span class="gd-kicker">${esc(g.kicker)}</span><strong>${esc(g.h1)}</strong>`
    + `<span class="gd-desc">${esc(g.description)}</span><span class="gd-meta">${readTime(g.words)}</span></a></li>`).join('');
  return page(p.path, crumbs(p) + `<header class="seo-hero"><span class="eyebrow">${esc(GUIDE.kicker)}</span><h1>${esc(GUIDE.h1)}</h1><p>${esc(GUIDE.intro)}</p></header>`
    + `<ul class="gd-list">${cards}</ul>` + moreFree);
}

const SLUG = /^[a-z0-9][a-z0-9-]{2,79}$/;
async function publishedGuides() {
  const api = (process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, '');
  if (!api || typeof fetch !== 'function') { console.log('prerender: guides not added (' + (api ? 'no fetch in this node' : 'REACT_APP_BACKEND_URL not set') + ')'); return []; }
  try {
    const r = await fetch(api + '/api/guides?full=1', {signal: AbortSignal.timeout(15000), headers: {Accept: 'application/json'}});
    if (!r.ok) { console.log(`prerender: guides not added (GET /api/guides answered ${r.status})`); return []; }
    const j = await r.json(), body = j && typeof j === 'object' && 'data' in j && 'meta' in j ? j.data : j;   // the API's v1 envelope
    const items = ((body && body.items) || []).filter(g => g && SLUG.test(g.slug) && g.h1 && g.title && Array.isArray(g.blocks) && g.blocks.length);
    return items;
  } catch (e) {
    console.log('prerender: guides not added (' + (e && e.message) + ')');
    return [];
  }
}

// ---- JEE Main PYQ Google pages (SEO Phase 1 · pocket 3; chapter-wise pocket 7): GET /api/public/pyq?full=1, empty while the owner's switches are Off ----
async function publishedPyq() {
  const none = {papers: [], subjects: []};
  const api = (process.env.REACT_APP_BACKEND_URL || '').replace(/\/+$/, '');
  if (!api || typeof fetch !== 'function') { console.log('prerender: PYQ pages not added (' + (api ? 'no fetch in this node' : 'REACT_APP_BACKEND_URL not set') + ')'); return none; }
  try {
    const r = await fetch(api + '/api/public/pyq?full=1', {signal: AbortSignal.timeout(90000), headers: {Accept: 'application/json'}});
    if (!r.ok) { console.log(`prerender: PYQ pages not added (GET /api/public/pyq answered ${r.status})`); return none; }
    const j = await r.json(), body = j && typeof j === 'object' && 'data' in j && 'meta' in j ? j.data : j;
    return body && body.on && Array.isArray(body.papers) ? {papers: body.papers, subjects: Array.isArray(body.subjects) ? body.subjects : []} : none;
  } catch (e) {
    console.log('prerender: PYQ pages not added (' + (e && e.message) + ')');
    return none;
  }
}

// Phase 87: NeetLive's pages, markup and all, from the backend (tejas/seo_pyq_neet.py); `index` false = noindex and left out of sitemap.xml
async function neetPyq() {
  if (!API_BASE || typeof fetch !== 'function') { console.log('prerender: NEET PYQ pages not added (no API)'); return []; }
  try {
    const r = await fetch(API_BASE + '/api/public/neet-ug/pyq?full=1', {signal: AbortSignal.timeout(90000), headers: {Accept: 'application/json'}});
    if (!r.ok) { console.log(`prerender: NEET PYQ pages not added (answered ${r.status})`); return []; }
    const j = await r.json(), body = j && 'data' in j && 'meta' in j ? j.data : j;
    return (body && body.on && Array.isArray(body.pages) ? body.pages : []).map(p => ({...p, inner: drawTex(p.inner), katex: true, noindex: !p.index,
      render: x => page(x.path, x.inner, 'pyq-page')}));
  } catch (e) { console.log('prerender: NEET PYQ pages not added (' + (e && e.message) + ')'); return []; }
}

const pyqPages = (papers, subjects) => PYQM.pagesOf(papers).concat(PYQM.subjectPagesOf(subjects))
  .map(p => ({...p, katex: true, render: x => page(x.path, x.inner, 'pyq-page')}));

// the existing PYQ hub: a paper's name becomes a link once that paper has its public page (the same rule as features/SeoPage.js)
const linkHub = (pages, papers) => pages.map(p => (p.path !== '/jee-main/pyq' || !papers.length ? p : {...p, sections: (p.sections || []).map(s => ({...s,
  items: s.items && s.items.map(it => {
    const hit = papers.find(x => x.name === it.text);
    return hit && !it.href ? {...it, href: '/jee-main/pyq/' + hit.slug} : it;
  })}))}));

// Phase 87: NeetLive's hub lists the year pages built (the same section as features/SeoPage.js yearSection)
const neetHub = (pages, pyq) => { const years = pyq.filter(x => x.kind === 'year').map(x => x.path);
  return years.length ? pages.map(p => (p.path !== '/neet-ug/pyq' ? p : {...p, sections: [...(p.sections || []), {h2: 'Papers with free question pages',
    items: years.map(to => ({text: `NEET UG ${to.split('/').pop()} paper: questions and answer key`, href: to}))}]})) : pages; };

function copyKatex() {
  const dist = path.dirname(require.resolve('katex/dist/katex.min.css')), out = path.join(BUILD, 'katex');
  fs.mkdirSync(path.join(out, 'fonts'), {recursive: true});
  fs.copyFileSync(path.join(dist, 'katex.min.css'), path.join(out, 'katex.min.css'));
  fs.readdirSync(path.join(dist, 'fonts')).filter(f => f.endsWith('.woff2')).forEach(f => fs.copyFileSync(path.join(dist, 'fonts', f), path.join(out, 'fonts', f)));
}

// Phase 89: a TEST fixture guide (slug test-…, or a heading starting "TEST") is built for the preview but noindex and never in the sitemap
const isTestGuide = g => /^test-/.test(g.slug) || /^TEST\b/.test(g.h1 || '');

function guidePages(items) {
  if (!items.length) return [];
  const newest = Math.max(...items.map(g => g.updated_at || 0));
  const updated = t => (t ? new Date(t * 1000).toISOString().slice(0, 10) : undefined);
  return [{path: GUIDE.path, title: GUIDE.title, description: GUIDE.description, h1: GUIDE.h1, updated: updated(newest), items,
    crumbs: [['Home', '/'], [GUIDE.h1, null]], render: indexShell}].concat(items.map(g => ({
    path: '/guides/' + g.slug, title: g.title, description: g.description, h1: g.h1, updated: updated(g.updated_at), article: g, noindex: isTestGuide(g),
    more: items.filter(m => m.slug !== g.slug).slice(0, 3), crumbs: [['Home', '/'], [GUIDE.h1, '/guides'], [g.h1, null]], render: guideShell})));
}

// replacements are passed as functions: an article text with "$&" or "$'" must not be read as a String.replace pattern
function render(base, p, known) {
  let html = base.replace(/\s*<meta [^>]*data-static-og[^>]*>/g, '').replace(/<title>[^<]*<\/title>/, () => `<title>${esc(p.title)}</title>`);  // the page's own og / twitter tags replace index.html's
  html = html.replace(/<meta name="description"[^>]*>/, () => `<meta name="description" content="${esc(p.description)}"/>`);
  html = html.replace('</head>', () => head(p) + (p.path === '/' ? guard(known) : '') + '</head>');
  if (p.render) return html.replace('<div id="root"></div>', () => `${p.render(p)}<div id="root"></div>`);
  return p.component ? html.replace('<div id="root"></div>', () => `<div id="root">${plain(p)}</div>`)
    : html.replace('<div id="root"></div>', () => `${shell(p)}<div id="root"></div>`);
}

// REQ-463: one sitemap.xml, or a sitemap index over parts past 50,000 URLs / 50 MB (scripts/sitemap-split.js)
const sitemaps = (day, pages) => split(SITE_ORIGIN, day, pages.map(p => ({loc: abs(p.path), lastmod: p.updated || day})));

// Phase 89: the old JEE addresses as static redirect files (the host cannot answer 301): instant refresh, canonical on the NEET page, noindex
const moved = to => `<!doctype html><html lang="en-IN"><head><meta charset="utf-8"/><title>Moved to ${esc(abs(to))}</title>`
  + `<link rel="canonical" href="${esc(abs(to))}"/><meta name="robots" content="noindex, follow"/><meta http-equiv="refresh" content="0; url=${esc(to)}"/>`
  + `<script>location.replace(${JSON.stringify(to)}+location.search+location.hash)</script></head><body><p>This page has moved: <a href="${esc(to)}">${esc(abs(to))}</a></p></body></html>`;

// REQ-467: the NeetLive 404 page (build/404.html, for a host that answers unknown addresses with it; the app shows the same words)
const notFound = base => base.replace(/<title>[^<]*<\/title>/, () => '<title>Page not found | NeetLive.ai</title>')
  .replace(/\s*<meta [^>]*data-static-og[^>]*>/g, '').replace(/<meta name="description"[^>]*>/, '')
  .replace('</head>', () => '<meta name="robots" content="noindex, nofollow"/></head>')
  .replace('<div id="root"></div>', () => page('/404', '<header class="seo-hero"><h1>This page is not here</h1><p>The address may be old or mistyped.</p>'
    + `<div class="seo-cta">${a('/', 'NeetLive home', 'gd-go is-main')}${a('/neet-ug/free-mock-tests', 'Free NEET UG mock tests', 'gd-go')}${a('/neet-ug/pyq', 'NEET UG previous year papers', 'gd-go')}</div></header>`) + '<div id="root"></div>');

// REQ-469: the IndexNow key file at the site's root, only while INDEXNOW_KEY is set (GET /api/public/indexnow-key answers 404 otherwise)
async function indexNowKey() {
  if (!API_BASE || typeof fetch !== 'function') return '';
  try {
    const r = await fetch(API_BASE + '/api/public/indexnow-key', {signal: AbortSignal.timeout(15000), headers: {Accept: 'application/json'}});
    if (!r.ok) return '';
    const j = await r.json(), body = j && 'data' in j && 'meta' in j ? j.data : j;
    return body && /^[A-Za-z0-9-]{8,128}$/.test(body.key || '') ? body.key : '';
  } catch (e) { return ''; }
}

async function main() {
  const indexPath = path.join(BUILD, 'index.html');
  const base = withEarlyReads(withRoutePreload(fs.readFileSync(indexPath, 'utf8'), BUILD));
  if (!base.includes('<div id="root"></div>') || !/<title>/.test(base)) throw new Error('index.html has no empty #root or <title>');
  const guides = guidePages(await publishedGuides());
  const {papers, subjects} = NEET_PYQ ? {papers: [], subjects: []} : await publishedPyq(), pyq = NEET_PYQ ? await neetPyq() : pyqPages(papers, subjects);
  const hub = NEET_PYQ ? neetHub(SEO.pages, pyq) : linkHub(SEO.pages, papers);
  const pages = hub.concat(guides, pyq), known = SEO.pages.concat(guides).map(x => x.path);
  if (pyq.length) copyKatex();
  let n = 0;
  for (const p of pages) {
    const html = render(base, p, known), parts = p.path.split('/').filter(Boolean);
    // the host's rule is not known: write both /x/y.html and /x/y/index.html (a clean URL meets one of them)
    const outs = p.path === '/' ? [indexPath] : [path.join(BUILD, ...parts) + '.html', path.join(BUILD, ...parts, 'index.html')];
    for (const out of outs) {
      fs.mkdirSync(path.dirname(out), {recursive: true});
      fs.writeFileSync(out, html);
    }
    n += 1;
  }
  const maps = sitemaps(new Date().toISOString().slice(0, 10), pages.filter(p => !p.noindex));
  for (const [file, xml] of Object.entries(maps)) fs.writeFileSync(path.join(BUILD, file), xml);
  // REQ-464: robots.txt on the site's own address: public pages in, owner screens and the API out (the static host serves every public
  // page itself, so no /api/pages door is needed by crawlers); guide pictures stay readable; the guides are in sitemap.xml
  if (SITE_ORIGIN) fs.writeFileSync(path.join(BUILD, 'robots.txt'), ['User-agent: *', 'Allow: /', 'Disallow: /super-admin', 'Disallow: /studio', 'Disallow: /api/',
    'Allow: /api/media/guides/', `Sitemap: ${SITE_ORIGIN}/sitemap.xml`, ''].join('\n'));
  for (const [from, to] of Object.entries(REDIRECTS)) {
    const parts = from.split('/').filter(Boolean);
    for (const out of [path.join(BUILD, ...parts) + '.html', path.join(BUILD, ...parts, 'index.html')]) {
      fs.mkdirSync(path.dirname(out), {recursive: true});
      fs.writeFileSync(out, moved(to));
    }
  }
  fs.writeFileSync(path.join(BUILD, '404.html'), notFound(base));
  const key = await indexNowKey();
  if (key) fs.writeFileSync(path.join(BUILD, key + '.txt'), key);
  // sign-in and owner screens: the plain app shell with noindex in the HTML itself (robots.txt lets crawlers in to read it)
  const shell = base.replace(/(<meta [^>]*content=")https?:\/\/[^/"]+(\/brand\/[^"]*"[^>]*data-static-og)/g, (m, a, b) => a + SITE_ORIGIN + b)   // the site's public identity (site_url), as on every page
    .replace('</head>', () => '<meta name="robots" content="noindex, nofollow"/></head>');
  for (const p of PRIVATE) {
    for (const out of [path.join(BUILD, p) + '.html', path.join(BUILD, p, 'index.html')]) {
      fs.mkdirSync(path.dirname(out), {recursive: true});
      fs.writeFileSync(out, shell);
    }
  }
  console.log(`prerender: ${n} pages (${Math.max(0, guides.length - 1)} guides, ${pyq.length} PYQ) + ${Object.keys(maps).length} sitemap file(s) + ${PRIVATE.length} noindex sign-in pages`
    + ` + ${Object.keys(REDIRECTS).length} redirect files + 404.html${key ? ' + IndexNow key file' : ' (no IndexNow key: no key file)'} written`);
}

main().catch(e => {
  console.error('PRERENDER FAILED (the site ships without the SEO pages):', e && e.message);
});
