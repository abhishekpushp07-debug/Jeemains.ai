"""Phase 87 (G10 I, 12 Dec 2026): the NEET UG PYQ public pages. JeeLive's JEE Main pages stay in seo_pyq.py unchanged; this is NeetLive's half.
Reads only published NEET PYQ papers (tejas_sets, catalog_section_id 'neet-ug:pyq'): question text, options A–D, the key as the paper holds it
now (the latest answer-key ledger version; older versions sit in tejas_set_versions) and the owner's own solution only while "Sirf mera hal"
is On. Addresses: /neet-ug/pyq/{year} and /neet-ug/pyq/{year}/q{n}; no shift. Switches (tejas_site_flags 'seo', shared with seo_pyq):
"PYQ pages" Off = 404; "Google pages" Off = noindex and no sitemap. TEST papers (title starting "TEST") never follow those two switches: only the
owner's TEST-scope switch ('seo_test') opens them, so a tester can see pages On while every real paper stays Off. The preview never sends IndexNow
(seo_indexnow.live). Writes only the owner's holds (tejas_seo_holds) and the TEST-scope switch."""
import html
import json
import re
import time

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from fastapi.responses import HTMLResponse, JSONResponse, Response

from . import exam_profile as EP
from . import seo_pyq as SP
from .auth import owner
from .db import audit, db
from pydantic import Field

from .request_contracts import Payload

router = APIRouter(tags=['SEO NEET PYQ'])
SECTION = 'neet-ug:pyq'
BASE = '/neet-ug/pyq'
LETTERS = 'ABCD'
holds = db.tejas_seo_holds
YEAR = Path(ge=1990, le=2100)
CACHE = 'public, max-age=300, s-maxage=300'
MISS_CACHE = 'public, max-age=60, s-maxage=60'
_READ = ('public_switched_on_released_neet_pyq_only', 'normal', 'read')
CONTRACTS = {'seo_pyq_neet.public_list': _READ, 'seo_pyq_neet.public_page': _READ, 'seo_pyq_neet.html_year': _READ,
             'seo_pyq_neet.html_question': _READ, 'seo_pyq_neet.sitemap': _READ,
             'seo_pyq_neet.owner_view': ('owner_only_neet_pyq_pages_state', 'normal', 'read'),
             'seo_pyq_neet.set_hold': ('owner_only_neet_pyq_hold', 'control', 'idempotent_set_audited'),
             'seo_pyq_neet.set_test_scope': ('owner_only_neet_pyq_test_scope', 'control', 'idempotent_set_audited')}
REASONS = {'held': 'Aapne roka (Roke gaye sawaal)', 'key': 'Answer key nahi hai (ya A–D mein nahi)', 'bonus': 'Bonus sawaal (sabko marks mile)',
           'dropped': 'Sawaal paper se hata diya gaya (dropped)', 'stem': 'Sawaal ka text nahi (sirf tasveer ya bahut chhota)',
           'options': 'Chaaron options (A–D) nahi', 'subject': 'Subject NEET ka nahi', 'words': 'Page par mana shabd (JEE / IIT / "Shift 1" / phone jaisa)'}
# REQ-460: words, phones and ids a public page must never carry (an id in the text would be an attempt or question id)
FORBIDDEN = re.compile(r'\b(JEE|IIT|JoSAA|BITSAT|Maths|Mathematics)\b', re.I)
# Root, Phase 87 resume: "shift" in its science sense (Doppler / phase shift, shift in equilibrium, the graph shifts) is fine on a public page;
# only the exam-structure uses are held: "Shift 1/2", "shift-n", "morning / evening shift", "January / April (8) shift". This page scan only.
MONTH = r'(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)'
UNIT = r'(?!\s*(?:cm|mm|nm|m|km|rad|radians?|°|deg|degrees?|units?|s|hz|%|times|mol|moles?|g|kg|j|ev|v|ohms?|places?|positions?)\b)'
EXAM_SHIFT = re.compile(r'\bshift[\s-]*(?:[1-9]|i{1,3}|iv|n)\b' + UNIT + r'|\b(?:morning|evening|afternoon)\s+shift\b'
                        r'|\b' + MONTH + r'(?:\s+\d{1,2}(?:st|nd|rd|th)?)?(?:,?\s+(?:19|20)\d\d)?\s*,?\s+shift\b', re.I)
PHONE = re.compile(r'(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)')
ID = re.compile(r'\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b', re.I)


class Hold(Payload):
    set_id: str = Field(min_length=1, max_length=80)
    question_id: str = Field('', max_length=80)
    number: int = Field(0, ge=0, le=200)
    held: bool


class TestScope(Payload):
    pyq: bool
    google_pages: bool


MODELS = {'seo_pyq_neet.set_hold': Hold, 'seo_pyq_neet.set_test_scope': TestScope}


def esc(v):
    return html.escape(str(v if v is not None else ''), quote=True)


def is_test(s):
    return any(str(s.get(k) or '').strip().upper().startswith('TEST') for k in ('title', 'display_title')) or s.get('source') == 'TEST'


def bad_words(text):
    """REQ-460: the forbidden words, phones and ids in one text ([] = clean)."""
    t = str(text or '')
    return [m.group(0) for rx in (FORBIDDEN, EXAM_SHIFT, PHONE, ID) for m in rx.finditer(t)]


async def test_scope():
    d = await SP.flags.find_one({'_id': 'seo_test'}) or {}
    return {'pyq': bool(d.get('pyq')), 'google_pages': bool(d.get('google_pages'))}


async def scope():
    """{real: {pyq, google}, test: {pyq, google}} — a paper follows only its own pair."""
    s, t = await SP.switches(), await test_scope()
    return {'real': {'pyq': s['pyq'], 'google': s['google_pages'] and s['pyq']}, 'test': {'pyq': t['pyq'], 'google': t['google_pages'] and t['pyq']}}


def _text(v, n=6000):
    return v.strip()[:n] if isinstance(v, str) else ''


def gate(q, held):
    """(public question, None) or (None, reason) for one NEET PYQ question as the paper holds it now."""
    if held:
        return None, 'held'
    disp = q.get('disposition') or 'standard'
    if disp == 'bonus_all':
        return None, 'bonus'
    if disp == 'dropped':
        return None, 'dropped'
    if q.get('subject') not in EP.profile()['subjects']:
        return None, 'subject'
    stem = _text(q.get('text'))
    if len(stem) < 15:
        return None, 'stem'
    raw = q.get('options') if isinstance(q.get('options'), dict) else {}
    opts = [_text(raw.get(k), 800) for k in LETTERS]
    if not all(opts):
        return None, 'options'
    keys = sorted({str(k).strip() for k in (q.get('accepted_answers') if disp == 'multiple_accepted' else [q.get('answer')]) or [] if str(k or '').strip()})
    if not keys or any(k not in LETTERS or len(k) != 1 for k in keys):
        return None, 'key'
    return {'n': int(str(q.get('number')).strip()), 'subject': q['subject'], 'stem': stem, 'options': opts, 'answer': keys}, None


def own_solution(q):
    from .one_solution import own
    return _text(q.get('solution') or q.get('solution_accessible_text'), 6000) if own(q) else ''


async def _signature():
    rows = await db.tejas_sets.find(QUERY, {'_id': 0, 'id': 1, 'version': 1, 'revision': 1, 'published_at': 1, 'updated_at': 1}).to_list(500)
    return tuple(sorted((r['id'], r.get('version'), r.get('revision'), r.get('updated_at')) for r in rows))


QUERY = {'exam': 'NEET UG', 'test_kind': 'pyq', 'status': 'published', 'archived': {'$ne': True}, 'owner_unlive': {'$ne': True},   # what students can open
         'audience': {'$in': ['all', None]}, 'catalog_section_id': SECTION, 'pyq_year': {'$type': 'number'}}


async def papers():
    """Every NEET PYQ paper (one a year, newest published wins) with each question's public form or its held reason, newest year first.
    One shared copy, rebuilt when any paper's version / revision changes (a key correction shows at once) or a switch / hold changes."""
    sig = await _signature()
    hit = SP._cache.get('neet')
    if hit and hit[0] == sig and time.monotonic() - hit[1] < 600:
        return hit[2]
    from .one_solution import on as one_on
    mine = await one_on()
    held = {h['_id'] async for h in holds.find({}, {'_id': 1})}
    by_year = {}
    async for s in db.tejas_sets.find(QUERY, {'_id': 0}).sort('published_at', 1):
        by_year[int(s['pyq_year'])] = s
    out = []
    for year, s in sorted(by_year.items(), reverse=True):
        qs, kept = [], []
        for q in sorted(s.get('questions') or [], key=lambda x: int(str(x.get('number') or 0)) if str(x.get('number') or '').isdigit() else 0):
            pub, why = gate(q, f"{s['id']}:{q.get('id')}" in held)
            if pub:
                sol = own_solution(q) if mine else ''
                pub['solution'] = sol
                if bad_words(' '.join([pub['stem'], sol] + pub['options'])):
                    pub, why = None, 'words'
            if pub:
                qs.append({**pub, '_qid': q.get('id')})
            else:
                kept.append({'n': q.get('number'), 'subject': q.get('subject'), 'reason': why, 'question_id': q.get('id')})
        out.append({'year': year, 'test': is_test(s), 'key_version': s.get('version', 1), 'total': len(s.get('questions') or []),
                    'questions': qs, 'held': kept, '_set': s['id'], '_title': s.get('display_title') or s.get('title') or ''})
    SP._cache['neet'] = (sig, time.monotonic(), out)
    return out


def open_for(p, sc):
    return sc['test' if p['test'] else 'real']


# ---- the page markup (one source: the HTML route, the app's JSON and the build all use it) ----------------------------------------
TEX = re.compile(r'(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)')


def rich(text):
    """Escaped text; $…$ maths stays as a span the app / build draws with KaTeX (without JavaScript the TeX reads as written)."""
    def one(p):
        if p.startswith('$') and len(p) > 1:
            display = ' data-display="1"' if p.startswith('$$') else ''
            return f'<span class="pyq-tex" data-tex="{esc(p.strip("$"))}"{display}>{esc(p)}</span>'
        return esc(p).replace('\n', '<br/>')
    return ''.join(one(p) for p in TEX.split(text or '') if p)


def plain(text):
    return re.sub(r'\s+', ' ', re.sub(r'[\\${}]', '', str(text or ''))).strip()


def cut(t, n):
    return t if len(t) <= n else t[:n - 1].rsplit(' ', 1)[0] + '…'


def qpath(year, n):
    return f'{BASE}/{year}/q{n}'


def crumbs(items):
    def one(n, to):
        return f'<a href="{esc(to)}">{esc(n)}</a>' if to else f'<span aria-current="page">{esc(n)}</span>'
    return '<nav class="seo-crumbs" aria-label="Breadcrumb"><ol>' + ''.join(f'<li>{one(n, to)}</li>' for n, to in items) + '</ol></nav>'


def crumb_ld(items, origin, here):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': origin + (to or here)} for i, (n, to) in enumerate(items)]}


def key_text(q):
    return ' or '.join(f'({k})' for k in q['answer'])


def more(year):
    links = [(f'NEET UG {year} paper: all questions with the answer key', f'{BASE}/{year}'), ('NEET UG previous year papers', BASE),
             ('Free NEET UG mock tests', '/neet-ug/free-mock-tests'), ('NEET UG 2027: dates, syllabus and practice plan', '/neet-ug/2027'),
             ('How we check every answer key', '/how-we-check')]
    return '<section class="seo-section seo-more card"><h2>Keep practising, free</h2><ul class="seo-hubs">' + ''.join(
        f'<li><a href="{esc(to)}">{esc(n)}</a></li>' for n, to in links) + '</ul></section>'


def question_page(p, i, origin):
    q, year, qs = p['questions'][i], p['year'], p['questions']
    prev, nxt = (qs[i - 1] if i else None), (qs[i + 1] if i + 1 < len(qs) else None)
    trail = [('Home', '/'), ('NEET UG PYQ', BASE), (str(year), f'{BASE}/{year}'), (f'Q{q["n"]}', None)]
    path = qpath(year, q['n'])
    opts = ''.join(f'<li data-key="{k}"><span class="pyq-opt-key">{k}</span><span class="pyq-opt-text">{rich(o)}</span></li>' for k, o in zip(LETTERS, q['options']))
    sol = (f'<h3>Solution</h3><div class="pyq-own" data-testid="pyq-own-solution">{rich(q["solution"])}</div>' if q['solution'] else '')
    nav = ('<nav class="pyq-nav" aria-label="Questions of this paper">'
           + (f'<a class="pyq-prev" href="{qpath(year, prev["n"])}">← Question {prev["n"]} ({esc(prev["subject"])})</a>' if prev else '<span></span>')
           + f'<a class="pyq-all" href="{BASE}/{year}">All questions of NEET UG {year}</a>'
           + (f'<a class="pyq-next" href="{qpath(year, nxt["n"])}">Question {nxt["n"]} ({esc(nxt["subject"])}) →</a>' if nxt else '<span></span>') + '</nav>')
    inner = (crumbs(trail) + f'<header class="seo-hero pyq-hero"><span class="eyebrow">NEET UG {year} · {esc(q["subject"].upper())}</span>'
             + f'<h1>NEET UG {year}, Question {q["n"]} ({esc(q["subject"])})</h1><p class="pyq-meta">Multiple choice · +4 for right, −1 for wrong</p></header>'
             + f'<article class="seo-section card pyq-q" data-answer="{esc(",".join(q["answer"]))}"><h2>Question</h2><div class="pyq-stem" data-testid="pyq-stem">{rich(q["stem"])}</div>'
             + f'<ol type="A" class="seo-options pyq-options" data-testid="pyq-options">{opts}</ol></article>'
             + f'<section class="seo-section card pyq-answer"><h2>Answer key</h2><p class="pyq-key" data-testid="pyq-key"><b>Answer: {esc(key_text(q))}</b> (the paper\'s current answer key)</p>{sol}</section>'
             + nav + more(year))
    text = plain(q['stem'])
    right = [{'@type': 'Answer', 'position': LETTERS.index(k) + 1, 'text': plain(q['options'][LETTERS.index(k)]) or k,
              **({'answerExplanation': {'@type': 'Comment', 'text': cut(plain(q['solution']), 1500)}} if q['solution'] else {})} for k in q['answer']]
    question = {'@type': 'Question', 'eduQuestionType': 'Multiple choice', 'learningResourceType': 'Practice problem', 'text': text,
                'acceptedAnswer': right[0] if len(right) == 1 else right,
                'suggestedAnswer': [{'@type': 'Answer', 'position': j + 1, 'text': plain(o)} for j, o in enumerate(q['options']) if LETTERS[j] not in q['answer']]}
    org = {'@type': 'Organization', 'name': 'NeetLive.ai', 'url': origin + '/'}
    ld = [{'@context': 'https://schema.org/', '@type': 'Quiz', 'name': f'NEET UG {year}, Question {q["n"]} ({q["subject"]})',
           'about': {'@type': 'Thing', 'name': q['subject']}, 'educationalLevel': 'NEET UG', 'inLanguage': 'en-IN', 'publisher': org,
           'educationalAlignment': [{'@type': 'AlignmentObject', 'alignmentType': 'educationalSubject', 'targetName': q['subject']}], 'hasPart': [question]},
          crumb_ld(trail, origin, path)]
    return {'path': path, 'kind': 'question', 'inner': inner, 'ld': ld, 'title': f'NEET UG {year} Q{q["n"]} {q["subject"]} with Answer Key | NeetLive.ai',
            'description': cut(f'{q["subject"]}: {text}', 120) + ' Options and the answer key, free.', 'key': q['answer'], 'subject': q['subject'], 'n': q['n']}


def year_page(p, origin):
    year, qs = p['year'], p['questions']
    trail = [('Home', '/'), ('NEET UG PYQ', BASE), (str(year), None)]
    lists = ''.join(f'<section class="seo-section card"><h2>{esc(sub)} ({len(rows)})</h2><ul class="seo-list pyq-list">'
                    + ''.join(f'<li><a href="{qpath(year, q["n"])}">Question {q["n"]}: {esc(cut(plain(q["stem"]), 90))}</a></li>' for q in rows) + '</ul></section>'
                    for sub, rows in ((s, [q for q in qs if q['subject'] == s]) for s in EP.profile()['subjects']) if rows)
    key = ('<section class="seo-section card"><h2>Answer key</h2><table class="pyq-keys" data-testid="pyq-key-table"><thead><tr><th>Question</th><th>Subject</th><th>Answer</th></tr></thead><tbody>'
           + ''.join(f'<tr><td><a href="{qpath(year, q["n"])}">Q{q["n"]}</a></td><td>{esc(q["subject"])}</td><td>{esc(key_text(q))}</td></tr>' for q in qs) + '</tbody></table></section>')
    inner = (crumbs(trail) + f'<header class="seo-hero"><span class="eyebrow">NEET UG · PREVIOUS YEAR PAPER</span><h1>NEET UG {year} paper: questions and answer key</h1>'
             + f'<p>{len(qs)} of the paper\'s {p["total"]} questions are here with their full text, the four options and the current answer key. Free, no sign-in.</p></header>'
             + lists + key + more(year))
    ld = [{'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'NEET UG {year} questions', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'url': origin + qpath(year, q['n']), 'name': f'Question {q["n"]} ({q["subject"]})'} for i, q in enumerate(qs)]},
          crumb_ld(trail, origin, f'{BASE}/{year}')]
    return {'path': f'{BASE}/{year}', 'kind': 'year', 'inner': inner, 'ld': ld, 'title': f'NEET UG {year} Paper with Answer Key | NeetLive.ai',
            'description': f'NEET UG {year}: {len(qs)} questions with options and the answer key, free on NeetLive.ai.'}


def origin():
    from .site import public_origin
    return public_origin()


async def find(path):
    """(page, paper, google) for a public address, or None (Off, held, not there)."""
    m = re.fullmatch(rf'{BASE}/(\d{{4}})(?:/q(\d{{1,3}}))?', path or '')
    if not m:
        return None
    sc = await scope()
    p = next((x for x in await papers() if x['year'] == int(m.group(1))), None)
    if not p or not p['questions'] or not open_for(p, sc)['pyq']:
        return None
    o = origin()
    if m.group(2) is None:
        return year_page(p, o), p, open_for(p, sc)['google']
    i = next((j for j, q in enumerate(p['questions']) if q['n'] == int(m.group(2))), None)
    return (question_page(p, i, o), p, open_for(p, sc)['google']) if i is not None else None


def document(page, google):
    """The full no-JS HTML page (REQ-452/453): canonical on the site's own address, JSON-LD, noindex while Google is Off."""
    url = origin() + page['path']
    lds = ''.join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>' for x in page['ld'])
    robots = '' if google else '<meta name="robots" content="noindex, nofollow"/>'
    return ('<!doctype html><html lang="en-IN"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>'
            + f'<title>{esc(page["title"])}</title><meta name="description" content="{esc(page["description"])}"/><link rel="canonical" href="{esc(url)}"/>{robots}'
            + f'<meta property="og:title" content="{esc(page["title"])}"/><meta property="og:url" content="{esc(url)}"/><meta property="og:type" content="website"/>'
            + f'<meta property="og:site_name" content="NeetLive.ai"/>{lds}<style>{CSS}</style></head><body><header class="site-header"><a href="/">NeetLive.ai</a></header>'
            + f'<main class="container page seo-page pyq-page" data-seo-static="{esc(page["path"])}">{page["inner"]}</main></body></html>')


CSS = ('body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",sans-serif;line-height:1.55;color:#14201c;background:#fbfaf6}'
       '.site-header{padding:14px 20px;border-bottom:1px solid #e3e0d6}.site-header a{font-weight:700;color:#0d5c4a;text-decoration:none}'
       '.container{max-width:860px;margin:0 auto;padding:16px 20px 48px;box-sizing:border-box}.card{background:#fff;border:1px solid #e3e0d6;border-radius:10px;padding:16px;margin:16px 0}'
       '.seo-crumbs ol{list-style:none;display:flex;flex-wrap:wrap;gap:6px;padding:0;margin:0;font-size:14px}.seo-crumbs li+li:before{content:"/";margin-right:6px;color:#8a8a80}'
       '.eyebrow{font-size:12px;letter-spacing:.08em;color:#0d5c4a;font-weight:600}h1{font-size:28px;line-height:1.25;margin:8px 0}'
       '.pyq-options{padding-left:0;list-style:none}.pyq-options li{display:flex;gap:10px;padding:8px 0;border-top:1px solid #eee;overflow-wrap:anywhere}'
       '.pyq-opt-key{font-weight:700;min-width:1.5em}.pyq-stem{overflow-wrap:anywhere}.pyq-nav{display:flex;flex-wrap:wrap;justify-content:space-between;gap:10px}'
       'table{width:100%;border-collapse:collapse}td,th{border-bottom:1px solid #eee;padding:6px;text-align:left}a{color:#0d5c4a}'
       '@media (max-width:420px){h1{font-size:22px}.container{padding:12px}}')


def _no(status=404):
    return HTMLResponse('<!doctype html><html lang="en-IN"><head><meta charset="utf-8"/><meta name="robots" content="noindex, nofollow"/><title>Page not found | NeetLive.ai</title></head>'
                        '<body><h1>This page is not here</h1><p><a href="/neet-ug/pyq">NEET UG previous year papers</a></p></body></html>',
                        status_code=status, headers={'Cache-Control': MISS_CACHE, 'X-Robots-Tag': 'noindex, nofollow'})


async def _html(path):
    hit = await find(path)
    if not hit:
        return _no()
    page, _, google = hit
    return HTMLResponse(document(page, google), headers={'Cache-Control': CACHE, **({} if google else {'X-Robots-Tag': 'noindex, nofollow'})})


@router.get('/api/pages/neet-ug/pyq/sitemap.xml')
async def sitemap():
    """REQ-450: only pages whose Google switch is On; empty while it is Off."""
    sc, o, day, urls = await scope(), origin(), time.strftime('%Y-%m-%d', time.gmtime()), []
    for p in await papers():
        if p['questions'] and open_for(p, sc)['google']:
            urls += [f'{BASE}/{p["year"]}'] + [qpath(p['year'], q['n']) for q in p['questions']]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(
        f'<url><loc>{esc(o + u)}</loc><lastmod>{day}</lastmod></url>' for u in urls) + '</urlset>\n'
    return Response(xml, media_type='application/xml', headers={'Cache-Control': 'public, max-age=300'})


@router.get('/api/pages/neet-ug/pyq/{year}')
async def html_year(year: int = YEAR):
    """REQ-452: the year page as full HTML, no JavaScript needed (404 while "PYQ pages" is Off)."""
    return await _html(f'{BASE}/{year}')


@router.get('/api/pages/neet-ug/pyq/{year}/q{n}')
async def html_question(year: int = YEAR, n: int = Path(ge=1, le=200)):
    return await _html(qpath(year, n))


@router.get('/api/public/neet-ug/pyq/page')
async def public_page(path: str = Query(max_length=60)):
    """The app's copy of one page (features/NeetPyqPage.js): the same markup, its head tags, 404 while Off."""
    hit = await find(path)
    if not hit:
        return JSONResponse({'error': 'not_found'}, status_code=404, headers={'Cache-Control': MISS_CACHE, 'X-Robots-Tag': 'noindex'})
    page, _, google = hit
    return JSONResponse({k: page[k] for k in ('path', 'kind', 'title', 'description', 'inner', 'ld')} | {'index': google, 'canonical': origin() + page['path']},
                        headers={'Cache-Control': CACHE, 'X-Robots-Tag': 'noindex'})


@router.get('/api/public/neet-ug/pyq')
async def public_list(full: bool = Query(False)):
    """Every open page (the build: full=1 adds markup). Only papers whose "PYQ pages" scope is On; `index` says whether Google may list it."""
    sc, o, out = await scope(), origin(), []
    for p in await papers():
        if not p['questions'] or not open_for(p, sc)['pyq']:
            continue
        g = open_for(p, sc)['google']
        pages = [year_page(p, o)] + [question_page(p, i, o) for i in range(len(p['questions']))]
        out += [({k: x[k] for k in ('path', 'kind', 'title', 'description', 'inner', 'ld')} if full else {'path': x['path'], 'kind': x['kind']}) | {'index': g} for x in pages]
    return JSONResponse({'on': bool(out), 'pages': out}, headers={'Cache-Control': 'public, max-age=60', 'X-Robots-Tag': 'noindex'})


def scan_pages(pages):
    """REQ-460 / Q-16: every built page's visible text and data, checked; [] = clean."""
    hits = []
    for x in pages:
        found = bad_words(re.sub(r'<[^>]+>', ' ', html.unescape(x['inner'])) + ' ' + x['title'] + ' ' + x['description'] + ' ' + json.dumps(x['ld'], ensure_ascii=False))
        if found:
            hits.append({'path': x['path'], 'found': sorted(set(found))[:5]})
    return hits


@router.get('/api/admin/seo/neet')
async def owner_view(u=Depends(owner)):
    """REQ-455: the ready count, "Roke gaye sawaal" with reasons, a sample of 10 pages (spread over the subjects) and the word scan."""
    sc, o, all_ = await scope(), origin(), await papers()
    held = [{'year': p['year'], 'test': p['test'], 'set_id': p['_set'], **h, 'why': REASONS.get(h['reason'], h['reason'])} for p in all_ for h in p['held']]
    counts = {}
    for h in held:
        counts[h['reason']] = counts.get(h['reason'], 0) + 1
    built = [pg for p in all_ for pg in ([year_page(p, o)] + [question_page(p, i, o) for i in range(len(p['questions']))]) if p['questions']]
    qpages = [pg for pg in built if pg['kind'] == 'question']
    rows = [[x for x in qpages if x['subject'] == s] for s in EP.profile()['subjects']]
    sample = [r[i] for i in range(max(map(len, rows), default=0)) for r in rows if i < len(r)][:10]   # round the subjects: Q1 of each, then the next
    test_of = {p['year']: p['test'] for p in all_}
    return {'switches': await SP.switches(), 'test_scope': await test_scope(), 'scope': sc, 'papers': [{'year': p['year'], 'title': p['_title'], 'test': p['test'], 'set_id': p['_set'],
            'key_version': p['key_version'], 'total': p['total'], 'ready': len(p['questions']), 'open': open_for(p, sc)['pyq'], 'google': open_for(p, sc)['google']} for p in all_],
            'total': sum(p['total'] for p in all_), 'ready': sum(len(p['questions']) for p in all_),
            'held_counts': [{'reason': k, 'why': REASONS.get(k, k), 'count': v} for k, v in counts.items()], 'held': held[:600],
            'sample': [{'path': x['path'], 'title': x['title'], 'subject': x['subject'], 'n': x['n'], 'key': x['key'],
                        'test': test_of.get(int(x['path'].split('/')[3]), False)} for x in sample],
            'scan': {'pages': len(built), 'hits': scan_pages(built)}}


@router.put('/api/admin/seo/neet/hold')
async def set_hold(body: Hold, u=Depends(owner)):
    """"Roke gaye sawaal": the owner holds a question back from its public page (or lets it go again)."""
    s = await db.tejas_sets.find_one({**QUERY, 'id': body.set_id}, {'_id': 0, 'questions.id': 1, 'questions.number': 1})
    q = next((x for x in (s or {}).get('questions') or [] if (body.question_id and x.get('id') == body.question_id)
              or (not body.question_id and str(x.get('number')).strip() == str(body.number))), None)
    if not q:
        raise HTTPException(404, 'Ye PYQ sawaal nahi mila.')
    key = f"{body.set_id}:{q['id']}"
    if body.held:
        await holds.update_one({'_id': key}, {'$set': {'by': u['id'], 'at': time.time()}}, upsert=True)
    else:
        await holds.delete_one({'_id': key})
    SP._cache.pop('neet', None)
    await audit(u['id'], 'SEO PYQ hold', key, 'held' if body.held else 'released')
    return {'held': body.held, 'message': 'Roka gaya: iska public page nahi banega.' if body.held else 'Chhod diya: jaanch paas ho to page wapas aayega.'}


@router.put('/api/admin/seo/test-scope')
async def set_test_scope(body: TestScope, u=Depends(owner)):
    """TEST papers only (title "TEST…"): lets a tester see the pages On while every real paper keeps the real switches (Off on preview)."""
    await SP.flags.update_one({'_id': 'seo_test'}, {'$set': {'pyq': body.pyq, 'google_pages': body.google_pages, 'by': u['id']}}, upsert=True)
    SP._cache.pop('neet', None)
    await audit(u['id'], 'SEO TEST scope', 'seo_test', f'pyq={body.pyq} google_pages={body.google_pages}')
    return {**await test_scope(), 'message': 'Sirf TEST papers ke liye. Asli papers par asar nahi.'}
