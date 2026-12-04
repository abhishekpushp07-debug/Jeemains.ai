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

const BUILD = path.join(__dirname, '..', 'build');
const SEO = require('../src/seo/pages.json');
const HUBS = require('../src/seo/hubs.json');
const {site} = SEO;
const PLAY = HUBS.play + '&utm_source=website&utm_medium=badge';
const BTN = 'jeelive-button inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-md text-sm font-medium transition-colors h-9 px-4 py-2';

const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const abs = p => site.origin + (p === '/' ? '/' : p);
const ext = h => /^https?:/.test(h);
const a = (to, text, cls) => `<a${cls ? ` class="${cls}"` : ''} href="${esc(to)}"${ext(to) ? ' target="_blank" rel="noopener noreferrer"' : ''}>${text}</a>`;
const ld = (obj, p) => `<script type="application/ld+json" data-seo-path="${esc(p.path)}">${JSON.stringify(obj).replace(/</g, '\\u003c')}</script>`;

function structured(p) {
  const out = [];
  if (p.path === '/') {
    out.push({'@context': 'https://schema.org', '@type': 'Organization', name: site.name, url: abs('/'), logo: site.origin + site.logo, sameAs: [HUBS.play]});
    out.push({'@context': 'https://schema.org', '@type': 'WebSite', name: site.name, url: abs('/'), inLanguage: 'en-IN'});
    out.push({'@context': 'https://schema.org', '@type': 'MobileApplication', name: site.name, operatingSystem: 'ANDROID',
      applicationCategory: 'EducationalApplication', url: HUBS.play, offers: {'@type': 'Offer', price: '0', priceCurrency: 'INR'}});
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
  return out.map(o => ld(o, p)).join('');
}

function head(p) {
  const url = abs(p.path);
  return [
    `<link rel="canonical" href="${esc(url)}"/>`,
    `<meta property="og:title" content="${esc(p.title)}"/>`,
    `<meta property="og:description" content="${esc(p.description)}"/>`,
    `<meta property="og:type" content="website"/>`,
    `<meta property="og:url" content="${esc(url)}"/>`,
    `<meta property="og:image" content="${esc(site.origin + site.image)}"/>`,
    `<meta property="og:image:width" content="1200"/><meta property="og:image:height" content="630"/>`,
    `<meta property="og:image:alt" content="${esc(site.imageAlt)}"/>`,
    `<meta property="og:site_name" content="${esc(site.name)}"/>`,
    `<meta property="og:locale" content="en_IN"/>`,
    `<meta name="twitter:card" content="summary_large_image"/>`,
    `<meta name="twitter:title" content="${esc(p.title)}"/>`,
    `<meta name="twitter:description" content="${esc(p.description)}"/>`,
    `<meta name="twitter:image" content="${esc(site.origin + site.image)}"/>`,
    structured(p),
  ].join('');
}

const crumbs = p => (p.crumbs && p.crumbs.length > 1
  ? `<nav class="seo-crumbs" aria-label="Breadcrumb"><ol>${p.crumbs.map(([n, to], i) => `<li>${i < p.crumbs.length - 1 ? a(to, esc(n)) : `<span aria-current="page">${esc(n)}</span>`}</li>`).join('')}</ol></nav>`
  : '');
const hubs = p => `<ul class="seo-hubs">${HUBS.hubs.filter(([, to]) => to !== p.path).map(([n, to]) => `<li>${a(to, esc(n))}</li>`).join('')}</ul>`;
const badge = `<a class="play-badge" href="${esc(PLAY)}" target="_blank" rel="noopener noreferrer"><img src="/brand/google-play-badge.png" alt="Get it on Google Play" width="564" height="168" decoding="async"/></a>`;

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
  const logo = `<a class="logo simple-brand official-brand" href="/" aria-label="JEELIVE.AI home"><img class="official-logo seo-logo-l" src="/brand/jeelive-vector-light.svg" alt="JEELIVE.AI — Score 200+ with AI" width="1415" height="565"/><img class="official-logo seo-logo-d" src="/brand/jeelive-vector.svg" alt="" width="1415" height="565"/></a>`;
  return `<div id="seo-shell" data-seo-static="${esc(p.path)}"><header class="site-header simple-header"><div class="container header-inner">${logo}</div></header>`
    + `<main><div class="container page seo-page">${h.join('')}</div></main></div>`;
}

// a page with its own screen: plain text for crawlers without JavaScript, hidden as soon as JavaScript runs
function plain(p) {
  const h = [crumbs(p), `<h1>${esc(p.h1)}</h1>`];
  (p.intro || []).forEach(t => h.push(`<p>${esc(t)}</p>`));
  (p.sections || []).forEach(s => h.push(`<section><h2>${esc(s.h2)}</h2><ul>${(s.items || []).map(it => `<li>${it.href ? a(it.href, esc(it.text)) : esc(it.text)}</li>`).join('')}</ul></section>`));
  h.push(`<nav aria-label="Free practice">${hubs(p)}</nav><p>${a(PLAY, 'Get it on Google Play')}</p>`);
  return `<div class="seo-static" data-seo-static="${esc(p.path)}">${h.join('')}</div>`;
}

// only in build/index.html, which also answers unknown addresses: off a listed page, no canonical / og:url and noindex (as RouteHead)
const guard = () => `<script>(function(){var k=${JSON.stringify(SEO.pages.map(x => x.path))},p=location.pathname.replace(/\\/+$/,'')||'/';`
  + `if(k.indexOf(p)>-1)return;var h=document.head;['link[rel="canonical"]','meta[property="og:url"]'].forEach(function(s){var e=h.querySelector(s);if(e)e.remove()});`
  + `var m=document.createElement('meta');m.name='robots';m.content='noindex, nofollow';h.appendChild(m)})();</script>`;

function render(base, p) {
  let html = base.replace(/<title>[^<]*<\/title>/, `<title>${esc(p.title)}</title>`);
  html = html.replace(/<meta name="description"[^>]*>/, `<meta name="description" content="${esc(p.description)}"/>`);
  html = html.replace('</head>', head(p) + (p.path === '/' ? guard() : '') + '</head>');
  return p.component ? html.replace('<div id="root"></div>', `<div id="root">${plain(p)}</div>`)
    : html.replace('<div id="root"></div>', `${shell(p)}<div id="root"></div>`);
}

function sitemap(day) {
  const urls = SEO.pages.map(p => `<url><loc>${esc(abs(p.path))}</loc><lastmod>${esc(p.updated || day)}</lastmod></url>`);
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.join('')}</urlset>\n`;
}

function main() {
  const indexPath = path.join(BUILD, 'index.html');
  const base = fs.readFileSync(indexPath, 'utf8');
  if (!base.includes('<div id="root"></div>') || !/<title>/.test(base)) throw new Error('index.html has no empty #root or <title>');
  let n = 0;
  for (const p of SEO.pages) {
    const html = render(base, p), parts = p.path.split('/').filter(Boolean);
    // the host's rule is not known: write both /x/y.html and /x/y/index.html (a clean URL meets one of them)
    const outs = p.path === '/' ? [indexPath] : [path.join(BUILD, ...parts) + '.html', path.join(BUILD, ...parts, 'index.html')];
    for (const out of outs) {
      fs.mkdirSync(path.dirname(out), {recursive: true});
      fs.writeFileSync(out, html);
    }
    n += 1;
  }
  fs.writeFileSync(path.join(BUILD, 'sitemap.xml'), sitemap(new Date().toISOString().slice(0, 10)));
  console.log(`prerender: ${n} pages + sitemap.xml written`);
}

try {
  main();
} catch (e) {
  console.error('PRERENDER FAILED (the site ships without the SEO pages):', e && e.message);
}
