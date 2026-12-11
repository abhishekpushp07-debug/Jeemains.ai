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
CONTRACTS = {'guides.public_list': _READ, 'guides.public_sitemap': _READ, 'guides.public_one': _READ,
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
    words = len(re.findall(r'\w+', ' '.join([h1] + [plain(b['x']) if 'x' in b else ' '.join(plain(it) for it in b['items']) for b in blocks])))
    return {'slug': slug, 'h1': h1[:200], 'title': title[:120], 'description': desc[:300], 'kicker': (meta.get('kicker') or 'NEET GUIDES')[:60],
            'practice': links[:4] or DEFAULT_PRACTICE, 'words': words}, blocks


def docx_markdown(data):
    """A Word file -> the same text format (Heading 1/2/3, List Bullet / List Number, bold runs)."""
    import docx
    out = []
    for p in docx.Document(io.BytesIO(data)).paragraphs:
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
        return hit[1]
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
    rows = await cached(('rows',), live_list)
    ORIGIN = site.origin()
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
    """A Word file -> its text in the article format; nothing is saved here (the desk saves it with POST /admin/guides)."""
    data = await file.read(3 * 1024 * 1024 + 1)
    if len(data) > 3 * 1024 * 1024:
        raise HTTPException(413, 'Word file 3 MB se chhoti honi chahiye.')
    try:
        return {'text': docx_markdown(data), 'name': file.filename}
    except Exception:  # noqa: BLE001 — any unreadable file gets the same plain answer
        raise HTTPException(422, 'Ye Word (.docx) file padhi nahi ja saki.')
