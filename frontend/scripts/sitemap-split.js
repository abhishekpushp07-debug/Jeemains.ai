/* Phase 89 (REQ-463): the sitemap's split rule. One <urlset> while it holds at most 50,000 URLs and 50 MB; past either limit, parts
 * sitemap-1.xml, sitemap-2.xml … under a <sitemapindex> at sitemap.xml. Pure: (origin, day, [{loc, lastmod}]) in, {file: xml} out. */
const MAX_URLS = 50000;
const MAX_BYTES = 50 * 1024 * 1024;
const HEAD = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">';
const TAIL = '</urlset>\n';
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function split(origin, day, urls, limits = {urls: MAX_URLS, bytes: MAX_BYTES}) {
  const lines = urls.map(u => `<url><loc>${esc(u.loc)}</loc><lastmod>${esc(u.lastmod || day)}</lastmod></url>`);
  const parts = [];
  let cur = [], size = Buffer.byteLength(HEAD + TAIL);
  for (const l of lines) {
    const n = Buffer.byteLength(l);
    if (cur.length && (cur.length >= limits.urls || size + n > limits.bytes)) { parts.push(cur); cur = []; size = Buffer.byteLength(HEAD + TAIL); }
    cur.push(l); size += n;
  }
  parts.push(cur);
  if (parts.length === 1) return {'sitemap.xml': HEAD + parts[0].join('') + TAIL};
  const out = {};
  parts.forEach((p, i) => { out[`sitemap-${i + 1}.xml`] = HEAD + p.join('') + TAIL; });
  out['sitemap.xml'] = '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
    + parts.map((p, i) => `<sitemap><loc>${esc(origin)}/sitemap-${i + 1}.xml</loc><lastmod>${esc(day)}</lastmod></sitemap>`).join('') + '</sitemapindex>\n';
  return out;
}

module.exports = {split, MAX_URLS, MAX_BYTES};
