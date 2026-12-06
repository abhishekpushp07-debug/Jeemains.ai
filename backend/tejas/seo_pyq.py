"""SEO Phase 1 · pocket 2 (owner, 6 Dec 2026): the public data of the JEE Main PYQ Google pages. Reads only: the published PYQ papers and
the readings Matched › Real papers has already saved (tejas_matched_reals.read: stem, options, solution, chapter), so no question is read
twice. Writes only the owner's two switches (tejas_site_flags 'seo'). Both Off until the owner turns them On; then only questions that
pass the quality gate are public, and every held one is listed for the owner with its reason. No student, attempt or account is read."""
import io
import re
import time

from fastapi import APIRouter, Depends, HTTPException, Path, Query, Response

from .auth import owner
from .db import audit, db, files, get
from .request_contracts import Payload

router = APIRouter(prefix='/api', tags=['SEO PYQ'])
flags = db.tejas_site_flags
reals = db.tejas_matched_reals
_READ = ('public_switched_on_gated_pyq_only', 'normal', 'read')
CONTRACTS = {'seo_pyq.public_list': _READ, 'seo_pyq.public_paper': _READ, 'seo_pyq.public_picture': _READ,
             'seo_pyq.owner_state': ('owner_only_seo_switches_and_held_list', 'normal', 'read'),
             'seo_pyq.set_switches': ('owner_only_seo_switches', 'control', 'idempotent_set_audited')}
TITLE = re.compile(r'(\d{1,2}) (Jan|Apr) (20\d\d) · Shift ([12])\s*$')
SLUG = Path(pattern=r'^20\d\d-(jan|apr)-\d{2}-shift-[12]$')
REASONS = {'unread': 'AI ne abhi padha nahi (Matched › Real papers)', 'bonus': 'Bonus sawaal (sabko marks mile)',
           'stem': 'Sawaal ka text nahi', 'options': 'Chaaron options nahi', 'solution': 'Solution ke steps nahi',
           'key': 'Official key ya AI ka jawab theek nahi (AI ka jawab key se mel nahi khaata, ya key khaali hai)', 'problems': 'AI ne padhte waqt kami batayi'}


class Switches(Payload):
    google_pages: bool
    pyq: bool


MODELS = {'seo_pyq.set_switches': Switches}
_cache = {}
_pictures = {}


def _t(v, n=6000):
    return v.strip()[:n] if isinstance(v, str) else ''


async def switches():
    d = await flags.find_one({'_id': 'seo'}) or {}
    return {'google_pages': bool(d.get('google_pages')), 'pyq': bool(d.get('pyq'))}


async def is_on():
    s = await switches()
    return s['google_pages'] and s['pyq']


def paper_of(s):
    """'JEE Main PYQ · 22 Jan 2025 · Shift 1' -> its address and names; None for any other title."""
    m = TITLE.search(s.get('title') or '')
    if not m:
        return None
    d, mon, y, sh = m.groups()
    return {'slug': f'{y}-{mon.lower()}-{int(d):02d}-shift-{sh}', 'name': f'JEE Main {int(d):02d} {mon} {y} Shift {sh}', 'year': int(y),
            'date': f'{int(d):02d} {mon} {y}', 'shift': int(sh), 'session': 'January' if mon == 'Jan' else 'April'}


def gate(q, read):
    """(the public question, None) or (None, reason). Only what a careful teacher would put in front of everyone passes."""
    if q.get('disposition') == 'bonus_all':
        return None, 'bonus'
    if not read:
        return None, 'unread'
    mcq = q.get('type') == 'mcq'
    stem, opts = _t(read.get('stem')), [_t(o, 800) for o in (read.get('options') or [])[:4]]
    sol = read.get('solution') if isinstance(read.get('solution'), dict) else {}
    steps = [{'title': _t(s.get('title'), 200), 'work': _t(s.get('work'), 3000)} for s in (sol.get('steps') or [])[:8] if isinstance(s, dict) and _t(s.get('work'))]
    if len(stem) < 15:
        return None, 'stem'
    if mcq and (len(opts) != 4 or not all(opts)):
        return None, 'options'
    if not steps:
        return None, 'solution'
    if read.get('key_agrees') is not True:
        return None, 'key'
    if read.get('problems'):
        return None, 'problems'
    keys = [str(k).strip() for k in (q.get('accepted_answers') if q.get('disposition') == 'multiple_accepted' else [q.get('answer')]) or [] if str(k if k is not None else '').strip()]
    if not keys or (mcq and any(k not in 'ABCD' or len(k) != 1 for k in keys)):
        return None, 'key'
    path = (read.get('paths') or [{}])[0] or {}
    return {'n': int(q['number']), 'subject': q.get('subject') or '', 'type': 'mcq' if mcq else 'numerical', 'stem': stem,
            'options': opts if mcq else [], 'answer': keys,
            'visual': _t((read.get('visual') or {}).get('description') if isinstance(read.get('visual'), dict) else '', 3000),
            'solution': {'concept': _t(sol.get('concept'), 1500), 'steps': steps, 'insight': _t(sol.get('insight'), 1500),
                         'shortcut': _t(sol.get('shortcut'), 1500)},
            'chapter': _t(path.get('family'), 120), 'topic': _t(path.get('topic'), 200),
            'pictures': {'q': bool(q.get('q_refs')), 's': bool(q.get('s_refs'))}}, None


async def _all():
    """Every PYQ paper with each question's public form or held reason, newest paper first. One shared copy for 60 s."""
    hit = _cache.get('all')
    if hit and time.monotonic() - hit[0] < 60:
        return hit[1]
    sets = [s async for s in db.tejas_sets.find({'exam': 'JEE Main', 'test_kind': 'pyq', 'status': 'published', 'archived': {'$ne': True}},
                                                {'_id': 0, 'id': 1, 'title': 1, 'questions': 1})]
    sets = [(s, paper_of(s)) for s in sets]
    sets = [(s, p) for s, p in sets if p]
    seen = {}
    async for r in reals.find({'paper': {'$in': [s['id'] for s, _ in sets]}, 'stage': {'$ne': 'gone'}, 'read': {'$exists': True}}, {'paper': 1, 'qid': 1, 'read': 1}):
        seen[(r['paper'], r['qid'])] = r.get('read') or None
    out = []
    for s, p in sets:
        qs, held = [], []
        for q in sorted(s.get('questions') or [], key=lambda x: x.get('number') or 0):
            pub, why = gate(q, seen.get((s['id'], q.get('id'))))
            (qs.append({**pub, '_qid': q['id']}) if pub else held.append({'n': q.get('number'), 'subject': q.get('subject'), 'reason': why}))
        out.append({**p, '_set': s['id'], 'total': len(s.get('questions') or []), 'questions': qs, 'held': held})
    out.sort(key=lambda x: x['slug'], reverse=True)
    _cache['all'] = (time.monotonic(), out)
    return out


def _public(q):
    return {k: v for k, v in q.items() if not k.startswith('_')}


@router.get('/public/pyq')
async def public_list(full: bool = Query(False)):
    """The papers that have public questions (for the build: full=1 adds every public question). Empty while a switch is Off."""
    if not await is_on():
        return {'on': False, 'papers': []}
    papers = []
    for p in await _all():
        if not p['questions']:
            continue
        row = {k: p[k] for k in ('slug', 'name', 'year', 'date', 'shift', 'session', 'total')}
        row['ready'] = len(p['questions'])
        row['questions'] = [_public(q) for q in p['questions']] if full else [{'n': q['n'], 'subject': q['subject']} for q in p['questions']]
        papers.append(row)
    return {'on': True, 'papers': papers}


async def _paper(slug):
    if not await is_on():
        raise HTTPException(404, 'Not found')
    p = next((x for x in await _all() if x['slug'] == slug and x['questions']), None)
    if not p:
        raise HTTPException(404, 'Not found')
    return p


@router.get('/public/pyq/{slug}')
async def public_paper(slug: str = SLUG):
    p = await _paper(slug)
    return {**{k: p[k] for k in ('slug', 'name', 'year', 'date', 'shift', 'session', 'total')}, 'ready': len(p['questions']),
            'questions': [_public(q) for q in p['questions']]}


def _stack(images):
    from PIL import Image
    parts = [Image.open(io.BytesIO(b)).convert('RGB') for b in images]
    w = max(i.width for i in parts)
    out = Image.new('RGB', (w, sum(i.height for i in parts)), 'white')
    y = 0
    for i in parts:
        out.paste(i, (0, y))
        y += i.height
    buf = io.BytesIO()
    out.save(buf, 'WEBP', quality=80, method=4)
    return buf.getvalue()


@router.get('/media/pyq/{slug}/{n}/{part}.webp')
async def public_picture(slug: str = SLUG, n: int = Path(ge=1, le=90), part: str = Path(pattern='^(q|s)$')):
    """The original printed question (q) or supplied solution (s) of one public question, as one small WebP."""
    p = await _paper(slug)
    q = next((x for x in p['questions'] if x['n'] == n), None)
    if not q or not q['pictures'][part]:
        raise HTTPException(404, 'Not found')
    key = (p['_set'], q['_qid'], part)
    if key not in _pictures:
        from starlette.concurrency import run_in_threadpool
        from .derivatives import render_crop
        s = await db.tejas_sets.find_one({'id': p['_set'], 'questions.id': q['_qid']}, {'_id': 0, 'questions.$': 1})
        refs = ((s or {}).get('questions') or [{}])[0].get('q_refs' if part == 'q' else 's_refs') or []
        shots = [await run_in_threadpool(render_crop, await get(files, r['file_id']), r, 1.6) for r in refs[:6]]
        if not shots:
            raise HTTPException(404, 'Not found')
        if len(_pictures) > 400:
            _pictures.clear()
        _pictures[key] = await run_in_threadpool(_stack, shots)
    return Response(_pictures[key], media_type='image/webp', headers={'Cache-Control': 'public, max-age=86400, s-maxage=86400'})


@router.get('/admin/seo')
async def owner_state(u=Depends(owner)):
    papers = await _all()
    held = [{'paper': p['name'], 'slug': p['slug'], **h, 'why': REASONS.get(h['reason'], h['reason'])} for p in papers for h in p['held']]
    counts = {}
    for h in held:
        counts[h['reason']] = counts.get(h['reason'], 0) + 1
    return {**await switches(), 'papers': len(papers), 'total': sum(p['total'] for p in papers),
            'ready': sum(len(p['questions']) for p in papers), 'held_counts': [{'reason': k, 'why': REASONS.get(k, k), 'count': v} for k, v in counts.items()],
            'held': held[:600]}


@router.put('/admin/seo')
async def set_switches(body: Switches, u=Depends(owner)):
    await flags.update_one({'_id': 'seo'}, {'$set': {'google_pages': body.google_pages, 'pyq': body.pyq, 'by': u['id']}}, upsert=True)
    _cache.clear()
    _pictures.clear()
    await audit(u['id'], 'SEO switches', 'seo', f'google_pages={body.google_pages} pyq={body.pyq}')
    on = body.google_pages and body.pyq
    return {**await switches(), 'message': 'PYQ Google pages On: agle publish par pages banenge.' if on else 'PYQ Google pages Off: agle publish par koi PYQ page nahi banega.'}
