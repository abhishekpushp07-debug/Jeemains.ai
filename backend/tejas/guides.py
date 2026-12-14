"""JEE Guides (owner, 5 Dec): the owner uploads articles in Super Admin (a .md / .txt / .docx file, or pasted text); a published one
is public at /guides/<slug> for everyone, signed out too. Text is cut into plain blocks (headings, paragraphs, lists; inside them
only bold and links to /paths or https) and never stored or served as HTML. Deleting only hides (deleted_at); nothing is dropped.

Article text, top to bottom (only the "# " heading is required):
  slug: jee-main-mock-score-leak          <- optional lines first: slug, title, description, kicker, practice (one per line)
  practice: Free JEE Main mock tests | /jee-main/free-mock-tests
  # The H1 of the article
  A paragraph. **bold** and [a link](/jee-main/pyq) work.
  ## A section            ### a smaller heading            - a bullet            1. a numbered step
"""
import io
import re
import time
from .live_counters import HITS
from typing import Literal

from fastapi import APIRouter, Depends, File, HTTPException, Path, Response, UploadFile
from pydantic import Field

from . import site
from .auth import owner
from .db import audit, db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['Guides'])
guides = db.tejas_guides
SLUG_RE = r'^[a-z0-9][a-z0-9-]{2,79}$'
SLUG = Path(pattern=SLUG_RE)
_READ = ('public_published_guides_only', 'normal', 'read')
_OWN = ('owner_only_guides', 'control', 'idempotent_set_audited')
CONTRACTS = {'guides.public_list': _READ, 'guides.public_sitemap': _READ, 'guides.public_one': _READ, 'guides.html_index': _READ, 'guides.html_one': _READ,
             'guides.public_picture': ('public_immutable_guide_picture_by_hash', 'normal', 'read'),
             'guides.owner_list': _OWN, 'guides.owner_one': _OWN, 'guides.save': _OWN, 'guides.set_status': _OWN,
             'guides.remove': _OWN, 'guides.docx_text': _OWN}
DEFAULT_PRACTICE = [{'text': 'Free NEET UG mock tests', 'href': '/neet-ug/free-mock-tests'},   # Phase 31: NeetLive's public pages
                    {'text': 'NEET UG previous year papers', 'href': '/neet-ug/pyq'}]
LIVE = {'status': 'published', 'deleted_at': None}
_cache = {}


class Save(Payload):
    text: str = Field(min_length=20, max_length=120_000)
    publish: bool = False


class Status(Payload):
    status: Literal['published', 'draft']


MODELS = {'guides.save': Save, 'guides.set_status': Status}


# ---- the article text -> blocks ------------------------------------------------------------------------------------------------
INLINE = re.compile(r'(\*\*[^*\n]+\*\*|\[[^\]\n]+\]\([^)\s]+\))')


def safe_href(h):
    if '\\' in h:  # browsers read /\x as //x (another site)
        return None
    return h if (h.startswith('/') and not h.startswith('//')) or h.startswith('https://') else None


def inline(s):
    out = []
    for part in INLINE.split(s):
        if not part:
            continue
        if part.startswith('**') and part.endswith('**') and len(part) > 4:
            out.append({'t': 'b', 'v': part[2:-2]})
        elif part.startswith('[') and part.endswith(')') and '](' in part:
            text, href = part[1:].split('](', 1)
            href = safe_href(href[:-1])
            out.append({'t': 'a', 'v': text, 'href': href} if href else {'t': 's', 'v': text})
        else:
            out.append({'t': 's', 'v': part})
    return out


def plain(segs):
    return ''.join(x['v'] for x in segs)


def slugify(s):
    return re.sub(r'-{2,}', '-', re.sub(r'[^a-z0-9]+', '-', s.lower())).strip('-')[:80].strip('-')


META = re.compile(r'^(slug|title|description|kicker|practice)\s*:\s*(.+)$', re.I)
IMG = re.compile(r'!\[([^\]\n]*)\]\((/api/media/guides/[0-9a-f]{64}\.(?:png|jpg|gif|webp))\)')
PIC_TYPES = {'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'image/webp': 'webp'}
pics = db.tejas_guide_pics


def parse(text):
    """-> (meta, blocks) or HTTPException(422) with a message the owner can act on."""
    lines = text.replace('\r\n', '\n').replace('\r', '\n').replace('\u00a0', ' ').split('\n')
    meta, practice, i = {}, [], 0
    while i < len(lines):
        s = lines[i].strip()
        m = META.match(s) if s else None
        if s and not m:
            break
        if m:
            k, v = m.group(1).lower(), m.group(2).strip()
            practice.append(v) if k == 'practice' else meta.setdefault(k, v)
        i += 1
    h1, blocks, para, lst = None, [], [], None

    def flush():
        nonlocal para, lst
        if para:
            blocks.append({'t': 'p', 'x': inline(' '.join(para))})
        if lst:
            blocks.append(lst)
        para, lst = [], None
    for raw in lines[i:]:
        s = raw.strip()
        if not s or re.fullmatch(r'[-*_]{3,}', s):
            flush(); continue
        im = IMG.fullmatch(s)
        if im:   # Phase 87: a picture the .docx brought (stored under the site's own storage root, never in Mongo)
            flush(); blocks.append({'t': 'img', 'src': im.group(2), 'alt': im.group(1).strip()[:200]}); continue
        if s.startswith('|') and s.endswith('|') and len(s) > 2:
            if para or (lst and lst['t'] != 'table'):
                flush()
            cells = [c.strip() for c in s[1:-1].split('|')]
            if not lst:
                lst = {'t': 'table', 'rows': [], 'head': False}
            if all(re.fullmatch(r':?-{3,}:?', c) for c in cells):
                lst['head'] = len(lst['rows']) == 1
            else:
                lst['rows'].append([inline(c) for c in cells[:12]])
            continue
        if lst and lst['t'] == 'table':
            flush()
        if s.startswith('# ') and h1 is None:
            flush(); h1 = s[2:].strip(); continue
        hm = re.match(r'^(#{2,4})\s+(.+)$', s) or (re.match(r'^(#)\s+(.+)$', s) if h1 else None)
        if hm:
            flush(); blocks.append({'t': 'h2' if len(hm.group(1)) <= 2 else 'h3', 'x': inline(hm.group(2).strip().strip('#').strip())}); continue
        bm, om = re.match(r'^[-*•]\s+(.+)$', s), re.match(r'^\d{1,3}[.)]\s+(.+)$', s)
        if bm or om:
            kind = 'ul' if bm else 'ol'
            if para:
                blocks.append({'t': 'p', 'x': inline(' '.join(para))}); para = []
            if not lst or lst['t'] != kind:
                if lst:
                    blocks.append(lst)
                lst = {'t': kind, 'items': []}
            lst['items'].append(inline((bm or om).group(1).strip()))
            continue
        if lst:
            blocks.append(lst); lst = None
        para.append(s[2:].strip() if s.startswith('> ') else s)
    flush()
    if not h1:
        raise HTTPException(422, 'Article ke upar ek "# Heading" line chahiye (yahi page ka H1 banega).')
    if not any(b['t'] == 'p' for b in blocks):
        raise HTTPException(422, f'"{h1[:60]}": heading ke neeche kam se kam ek paragraph chahiye.')
    slug = slugify(meta.get('slug') or h1)
    if not re.match(SLUG_RE, slug):
        raise HTTPException(422, f'"{h1[:60]}": slug nahi ban paya. Upar "slug: neet-ug-xyz" likh do (a-z, 0-9, -).')
    first = next(plain(b['x']) for b in blocks if b['t'] == 'p')
    desc = meta.get('description') or (first if len(first) <= 155 else first[:152].rsplit(' ', 1)[0] + '…')
    title = meta.get('title') or h1
    if 'NEETLIVE' not in title.upper():
        title += ' | NeetLive.ai'
    links = []
    for v in practice:
        text_, _, href = v.partition('|')
        href = safe_href(href.strip())
        if href and href.startswith('/') and text_.strip():
            links.append({'text': text_.strip()[:80], 'href': href[:200]})
    words = len(re.findall(r'\w+', ' '.join([h1] + [block_text(b) for b in blocks])))
    return {'slug': slug, 'h1': h1[:200], 'title': title[:120], 'description': desc[:300], 'kicker': (meta.get('kicker') or 'NEET GUIDES')[:60],
            'practice': links[:4] or DEFAULT_PRACTICE, 'words': words}, blocks


def block_text(b):
    if 'x' in b:
        return plain(b['x'])
    if b['t'] == 'table':
        return ' '.join(plain(c) for r in b['rows'] for c in r)
    return ' '.join(plain(it) for it in b.get('items') or [])


def docx_markdown(data, keep=None):
    """A Word file -> the same text format (Heading 1/2/3, List Bullet / List Number, bold runs) in the document's own order, with its
    tables as | rows | and its pictures as ![alt](/api/media/guides/<sha>.<ext>); keep(sha, ext, bytes) stores each picture once."""
    import hashlib
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    doc, out = docx.Document(io.BytesIO(data)), []
    BLIP = '{http://schemas.openxmlformats.org/drawingml/2006/main}blip'
    EMBED = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed'

    def pictures(p):
        for el in p._p.iter(BLIP):
            part = doc.part.related_parts.get(el.get(EMBED))
            ext = PIC_TYPES.get(getattr(part, 'content_type', ''))
            if part is None or not ext:
                continue
            sha = hashlib.sha256(part.blob).hexdigest()
            if keep:
                keep(sha, ext, part.blob)
            out.append(f'![Picture](/api/media/guides/{sha}.{ext})'); out.append('')

    def cell(c):
        return ' '.join(x.text.strip() for x in c.paragraphs if x.text.strip()).replace('|', '/')
    for el in doc.element.body.iterchildren():
        if el.tag.endswith('}tbl'):
            rows = Table(el, doc).rows
            for i, r in enumerate(rows):
                out.append('| ' + ' | '.join(cell(c) for c in r.cells) + ' |')
                if i == 0:
                    out.append('|' + '---|' * len(r.cells))
            out.append(''); continue
        if not el.tag.endswith('}p'):
            continue
        p = Paragraph(el, doc)
        pictures(p)
        text = ''.join(f'**{r.text}**' if r.bold and r.text.strip() else r.text for r in p.runs).replace('****', '').strip()
        if not text:
            out.append(''); continue
        style = (p.style.name if p.style is not None else '').lower()
        if style.startswith('title') or style == 'heading 1':
            out.append('# ' + text.replace('**', ''))
        elif style.startswith('heading'):
            out.append(('## ' if style == 'heading 2' else '### ') + text.replace('**', ''))
        elif 'list number' in style:
            out.append('1. ' + text)
        elif 'list' in style:
            out.append('- ' + text)
        else:
            out.append(text)
        out.append('') if not style.startswith('list') else None
    return '\n'.join(out)


# ---- public reads (published only) -------------------------------------------------------------------------------------------
def card(d):
    return {k: d.get(k) for k in ('slug', 'h1', 'title', 'description', 'kicker', 'words', 'published_at', 'updated_at')}


async def cached(key, make):
    hit = _cache.get(key)
    if hit and time.monotonic() - hit[0] < 30:
        HITS['public_hit'] += 1
        return hit[1]
    HITS['public_miss'] += 1
    data = await make()
    _cache[key] = (time.monotonic(), data)
    return data


async def live_list():
    return await guides.find(LIVE, {'_id': 0, 'blocks': 0, 'source': 0}).sort('published_at', -1).to_list(2000)


@router.get('/guides')
async def public_list(full: bool = False):
    """Published guides, newest first. full=1 also gives each one's blocks (the website build writes them as static HTML)."""
    async def make():
        rows = await (guides.find(LIVE, {'_id': 0, 'source': 0}).sort('published_at', -1).to_list(2000) if full else live_list())
        return {'items': [{**card(d), **({'blocks': d['blocks'], 'practice': d['practice']} if full else {})} for d in rows], 'total': len(rows)}
    return await cached(('list', full), make)


@router.get('/guides/sitemap.xml')
async def public_sitemap():
    def day(t):
        return time.strftime('%Y-%m-%d', time.gmtime(t or 0))
    rows = [r for r in await cached(('rows',), live_list) if not is_test(r)]   # Phase 89: a TEST guide is never offered to search
    ORIGIN = site.public_origin()
    urls = ([f'<url><loc>{ORIGIN}/guides</loc><lastmod>{day(max(r.get("updated_at") or 0 for r in rows))}</lastmod></url>'] if rows else []) + [
        f'<url><loc>{ORIGIN}/guides/{r["slug"]}</loc><lastmod>{day(r.get("updated_at"))}</lastmod></url>' for r in rows]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(urls) + '</urlset>\n'
    return Response(xml, media_type='application/xml', headers={'Cache-Control': 'public, max-age=300'})


@router.get('/guides/{slug}')
async def public_one(slug: str = SLUG):
    async def make():
        d = await guides.find_one({**LIVE, 'slug': slug}, {'_id': 0, 'source': 0})
        if not d:
            return None
        more = await guides.find({**LIVE, 'slug': {'$ne': slug}}, {'_id': 0, 'slug': 1, 'h1': 1}).sort('published_at', -1).to_list(3)
        return {**card(d), 'blocks': d['blocks'], 'practice': d['practice'], 'more': more}
    d = await cached(('one', slug), make)
    if not d:
        _cache.pop(('one', slug), None)  # misses are not kept: random slugs must not grow memory
        raise HTTPException(404, 'Ye guide abhi nahi hai.')
    return d


# ---- the owner's desk ---------------------------------------------------------------------------------------------------------
@router.get('/admin/guides')
async def owner_list(u=Depends(owner)):
    rows = await guides.find({'deleted_at': None}, {'_id': 0, 'blocks': 0, 'source': 0}).sort('updated_at', -1).to_list(5000)
    return {'items': [{**card(d), 'status': d['status']} for d in rows], 'total': len(rows),
            'published': sum(d['status'] == 'published' for d in rows)}


@router.get('/admin/guides/{slug}')
async def owner_one(slug: str = SLUG, u=Depends(owner)):
    d = await guides.find_one({'slug': slug, 'deleted_at': None}, {'_id': 0})
    if not d:
        raise HTTPException(404, 'Guide nahi mila.')
    return d


@router.post('/admin/guides')
async def save(body: Save, u=Depends(owner)):
    """Create or replace by slug (uploading the same article again updates it). A published one stays published."""
    meta, blocks = parse(body.text)
    old = await guides.find_one({'_id': meta['slug']}, {'status': 1, 'published_at': 1, 'created_at': 1, 'deleted_at': 1})
    alive = old and not old.get('deleted_at')
    status = 'published' if body.publish or (alive and old['status'] == 'published') else 'draft'
    t = now()
    doc = {**meta, 'blocks': blocks, 'source': body.text, 'status': status, 'updated_at': t, 'by': u['id'], 'deleted_at': None,
           'created_at': (old or {}).get('created_at') or t,
           'published_at': ((old or {}).get('published_at') if alive else None) or (t if status == 'published' else None)}
    await guides.update_one({'_id': meta['slug']}, {'$set': doc}, upsert=True)
    _cache.clear()
    await audit(u['id'], 'Guide saved', 'guide', f"{meta['slug']} {status}")
    return {'slug': meta['slug'], 'h1': meta['h1'], 'status': status, 'words': meta['words'], 'updated': bool(alive)}


@router.put('/admin/guides/{slug}/status')
async def set_status(body: Status, slug: str = SLUG, u=Depends(owner)):
    t = now()
    d = await guides.find_one({'_id': slug, 'deleted_at': None}, {'published_at': 1})
    if not d:
        raise HTTPException(404, 'Guide nahi mila.')
    change = {'status': body.status, 'updated_at': t}
    if body.status == 'published' and not d.get('published_at'):
        change['published_at'] = t
    await guides.update_one({'_id': slug}, {'$set': change})
    _cache.clear()
    await audit(u['id'], 'Guide status', 'guide', f'{slug} {body.status}')
    return {'slug': slug, 'status': body.status}


@router.delete('/admin/guides/{slug}')
async def remove(slug: str = SLUG, u=Depends(owner)):
    r = await guides.update_one({'_id': slug, 'deleted_at': None}, {'$set': {'deleted_at': now(), 'status': 'draft'}})
    if not r.matched_count:
        raise HTTPException(404, 'Guide nahi mila.')
    _cache.clear()
    await audit(u['id'], 'Guide hidden', 'guide', slug)
    return {'slug': slug, 'hidden': True}


@router.post('/admin/guides/docx')
async def docx_text(file: UploadFile = File(...), u=Depends(owner)):
    """A Word file -> its text in the article format; its pictures go to Emergent storage under the site's own root (never Mongo).
    Nothing else is saved here (the desk saves the article with POST /admin/guides)."""
    from starlette.concurrency import run_in_threadpool
    data = await file.read(MAX_DOCX + 1)
    if len(data) > MAX_DOCX:
        raise HTTPException(413, 'Word file 8 MB se chhoti honi chahiye.')
    found = {}
    try:
        text = await run_in_threadpool(docx_markdown, data, lambda sha, ext, raw: found.setdefault(sha, (ext, raw)))
    except Exception:  # noqa: BLE001 — any unreadable file gets the same plain answer
        raise HTTPException(422, 'Ye Word (.docx) file padhi nahi ja saki.')
    for sha, (ext, raw) in found.items():
        if not await pics.find_one({'_id': sha}, {'_id': 1}):
            try:
                await run_in_threadpool(put_pic, sha, ext, raw)
            except Exception:  # noqa: BLE001
                raise HTTPException(503, 'Word file ki tasveer save nahi hui (storage). Thodi der baad phir daalo.')
            await pics.update_one({'_id': sha}, {'$setOnInsert': {'path': pic_path(sha, ext), 'type': ext, 'size': len(raw), 'at': now(), 'by': u['id']}}, upsert=True)
    return {'text': text, 'name': file.filename, 'pictures': len(found)}


MAX_DOCX = 8 * 1024 * 1024
MIME = {v: k for k, v in PIC_TYPES.items()}
_pics = {}


def pic_path(sha, ext):
    return f'guides/pics/{sha}.{ext}'


def put_pic(sha, ext, raw):
    from tejas_storage import request
    request('PUT', pic_path(sha, ext), raw, MIME[ext])


@router.get('/media/guides/{name}')
async def public_picture(name: str = Path(pattern=r'^[0-9a-f]{64}\.(png|jpg|gif|webp)$')):
    """A guide picture by its content hash: public and immutable (a changed picture is a new hash)."""
    from starlette.concurrency import run_in_threadpool
    sha, ext = name.split('.')
    rec = await pics.find_one({'_id': sha}, {'path': 1, 'type': 1})
    if not rec or rec.get('type') != ext:
        raise HTTPException(404, 'Not found')
    raw = _pics.get(sha)
    if raw is None:
        from tejas_storage import request
        raw = (await run_in_threadpool(request, 'GET', rec['path'])).content
        if len(_pics) > 128:
            _pics.clear()
        _pics[sha] = raw
    return Response(raw, media_type=MIME[ext], headers={'Cache-Control': 'public, max-age=31536000, immutable', 'ETag': f'"{sha}"'})


# ---- Phase 87: the no-JS HTML of /guides and each published guide (Article JSON-LD, canonical on the site's own address) ----------
def _e(v):
    import html
    return html.escape(str(v if v is not None else ''), quote=True)


def _line(x):
    return ''.join(f'<strong>{_e(s["v"])}</strong>' if s['t'] == 'b' else f'<a href="{_e(s["href"])}">{_e(s["v"])}</a>' if s['t'] == 'a' and s.get('href') else _e(s['v']) for s in x)


def html_block(b):
    if b['t'] in ('h2', 'h3', 'p'):
        return f'<{b["t"]}>{_line(b["x"])}</{b["t"]}>'
    if b['t'] == 'img':
        return f'<figure class="gd-figure"><img src="{_e(b["src"])}" alt="{_e(b["alt"])}" loading="lazy" decoding="async"/></figure>'
    if b['t'] == 'table':
        rows = b['rows']
        head = f'<thead><tr>{"".join(f"<th>{_line(c)}</th>" for c in rows[0])}</tr></thead>' if b.get('head') and rows else ''
        body = rows[1:] if head else rows
        return f'<div class="gd-table"><table>{head}<tbody>{"".join("<tr>" + "".join(f"<td>{_line(c)}</td>" for c in r) + "</tr>" for r in body)}</tbody></table></div>'
    tag = 'ol' if b['t'] == 'ol' else 'ul'
    return f'<{tag}>{"".join(f"<li>{_line(it)}</li>" for it in b["items"])}</{tag}>'


GUIDE_CSS = ('body{margin:0;font-family:system-ui,-apple-system,"Segoe UI","Noto Sans Devanagari",sans-serif;line-height:1.6;color:#14201c;background:#fbfaf6}'
             '.site-header{padding:14px 20px;border-bottom:1px solid #e3e0d6}.site-header a{font-weight:700;color:#0d5c4a;text-decoration:none}'
             '.container{max-width:760px;margin:0 auto;padding:16px 20px 48px;box-sizing:border-box;overflow-wrap:anywhere}h1{font-size:28px;line-height:1.25}'
             '.gd-figure{margin:16px 0}.gd-figure img{max-width:100%;height:auto}.gd-table{overflow-x:auto}table{border-collapse:collapse;width:100%}'
             'td,th{border:1px solid #e3e0d6;padding:6px;text-align:left}a{color:#0d5c4a}.gd-list{list-style:none;padding:0}.gd-list li{margin:12px 0}'
             '@media (max-width:420px){h1{font-size:22px}.container{padding:12px}}')


def _doc(path, title, description, body, lds, kind='article'):
    import json
    ORIGIN = site.public_origin()
    url = ORIGIN + path
    ld = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>' for x in lds)
    return ('<!doctype html><html lang="en-IN"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>'
            f'<title>{_e(title)}</title><meta name="description" content="{_e(description)}"/><link rel="canonical" href="{_e(url)}"/>'
            f'<meta property="og:title" content="{_e(title)}"/><meta property="og:url" content="{_e(url)}"/><meta property="og:type" content="{kind}"/>{ld}'
            f'<style>{GUIDE_CSS}</style></head><body><header class="site-header"><a href="/">NeetLive.ai</a></header><main class="container page seo-page gd-page">{body}</main></body></html>')


def article_ld(d, path):
    ORIGIN = site.public_origin()
    t = lambda s: time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(s))
    return {'@context': 'https://schema.org', '@type': 'Article', 'headline': d['h1'], 'description': d['description'], 'inLanguage': 'en-IN',
            'mainEntityOfPage': ORIGIN + path, 'author': {'@type': 'Organization', 'name': 'NeetLive.ai', 'url': ORIGIN + '/'},
            'publisher': {'@type': 'Organization', 'name': 'NeetLive.ai', 'url': ORIGIN + '/'},
            **({'datePublished': t(d['published_at'])} if d.get('published_at') else {}), **({'dateModified': t(d['updated_at'])} if d.get('updated_at') else {})}


def is_test(g):
    """A TEST fixture guide (slug test-…, or a heading starting "TEST"): shown on the preview, noindex, never in a sitemap."""
    return str(g.get('slug') or '').startswith('test-') or str(g.get('h1') or '').startswith('TEST')


def exam_key():
    from .exam_profile import profile
    return profile()['key']


def title_words():
    return exam_key().split()[0] + ' Guides'   # NeetLive: "NEET Guides" (JeeLive: "JEE Guides")


PAGE_CACHE = {'Cache-Control': 'public, max-age=300, s-maxage=300'}


@router.get('/pages/guides')
async def html_index():
    """REQ-452/459: /guides as full HTML: "NEET Guides", published guides only."""
    h1 = title_words()
    rows = await cached(('rows',), live_list)
    cards = ''.join(f'<li><a href="/guides/{_e(r["slug"])}"><strong>{_e(r["h1"])}</strong></a><br/><span>{_e(r["description"])}</span></li>' for r in rows)
    body = (f'<nav class="seo-crumbs"><a href="/">Home</a> / <span aria-current="page">{_e(h1)}</span></nav><h1>{_e(h1)}</h1>'
            + (f'<ul class="gd-list">{cards}</ul>' if rows else '<p>The first guides are on their way.</p>'))
    from fastapi.responses import HTMLResponse
    return HTMLResponse(_doc('/guides', f'{h1} | NeetLive.ai', f'Practical {exam_key()} guides, each with links to free practice on NeetLive.ai.', body, [], 'website'), headers=PAGE_CACHE)


@router.get('/pages/guides/{slug}')
async def html_one(slug: str = SLUG):
    """REQ-452/453: one published guide as full HTML with Article JSON-LD; 404 for a draft or a missing slug."""
    from fastapi.responses import HTMLResponse
    d = await guides.find_one({**LIVE, 'slug': slug}, {'_id': 0, 'source': 0})
    if not d:
        return HTMLResponse('<!doctype html><html><head><meta name="robots" content="noindex, nofollow"/><title>Guide not found | NeetLive.ai</title></head><body><h1>This guide is not here</h1><p><a href="/guides">All NEET Guides</a></p></body></html>',
                            status_code=404, headers={'Cache-Control': 'public, max-age=60'})
    path = '/guides/' + slug
    body = (f'<nav class="seo-crumbs"><a href="/">Home</a> / <a href="/guides">{_e(title_words())}</a> / <span aria-current="page">{_e(d["h1"])}</span></nav>'
            + f'<header><span class="eyebrow">{_e(d.get("kicker"))}</span><h1>{_e(d["h1"])}</h1></header><article class="gd-body">{"".join(html_block(b) for b in d["blocks"])}</article>'
            + '<section><h2>Practise it now, free</h2><ul>' + ''.join(f'<li><a href="{_e(x["href"])}">{_e(x["text"])}</a></li>' for x in d.get('practice') or DEFAULT_PRACTICE) + '</ul></section>')
    html = _doc(path, d['title'], d['description'], body, [article_ld(d, path)])
    if is_test(d):
        html = html.replace('<link rel="canonical"', '<meta name="robots" content="noindex, nofollow"/><link rel="canonical"', 1)
    return HTMLResponse(html, headers={**PAGE_CACHE, **({'X-Robots-Tag': 'noindex, nofollow'} if is_test(d) else {})})
