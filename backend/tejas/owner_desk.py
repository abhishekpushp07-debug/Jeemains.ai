"""Phase 102 N / O / U: the owner's desk on the Super Admin home. "Ab kya karna hai" (built from real state, each line links to its screen),
a fast search (papers by name or id, students by masked phone or name; never a full phone), and the read-only Handbook
(assets/handbook/*.md, the same words as memory/neetlive/handbook/). Read only, owner only, no AI."""
import os, re
from pathlib import Path
from fastapi import APIRouter, Depends, Query
from .auth import owner
from .db import db, sets

router = APIRouter(prefix='/api/admin', tags=['Owner desk (read only)'])
CONTRACTS = {'owner_desk.next_steps': ('owner_only_read_only_next_steps', 'normal', 'read'),
             'owner_desk.search': ('owner_only_read_only_search_masked_phone', 'normal', 'read'),
             'owner_desk.handbook': ('owner_only_read_only_handbook', 'normal', 'read')}
MODELS = {}
HANDBOOK = Path(__file__).resolve().parent.parent / 'assets' / 'handbook'
EXAM = 'NEET UG'


def item(key, line, go, done=False):
    return {'key': key, 'line': line, 'go': go, 'done': done}


def masked(phone):
    d = re.sub(r'\D', '', phone or '')
    return '•••••• ' + d[-4:] if len(d) >= 4 else '••••'


@router.get('/next-steps')
async def next_steps(u=Depends(owner)):
    from . import content_check as CC
    from .structure import live_query
    live = await sets.count_documents({'exam': EXAM, 'status': 'published', 'qa_only': {'$ne': True}, 'chapter_book_id': None})
    held = await db.tejas_book_mocks.count_documents({'archived': {'$ne': True}, 'set_id': None, 'state': 'held'})
    no_key, failing = 0, 0
    async for m in db.tejas_book_mocks.find({'archived': {'$ne': True}, 'set_id': None, 'rules.exam': EXAM}, {'_id': 0, 'questions': 1, 'rules': 1}).limit(100):
        v = CC.verdict(CC.paper_checks(m.get('questions'), m.get('rules')))
        no_key += 'key' in v['failing']
        failing += not v['ok']
    from .series_admin import series_cfg, dates
    from . import series_const as SC
    try:
        days = dates(await series_cfg(SC.ID))
    except Exception:
        days = []
    filled = await sets.count_documents({'series_id': {'$in': [None, SC.ID]}, 'series_date': {'$in': days}, 'status': 'published'}) if days else 0
    pool = await CC.chapter_pool(u)
    short = [s['subject'] for s in pool['subjects'] if s['short']]
    wc, card = bool(os.environ.get('WITCIRCLE_FEED_KEY', '').strip()), bool(os.environ.get('WITCARD_FEED_KEY', '').strip())
    rows = [item('published', f'{live} paper Live hain' if live else '0 paper Live hain: pehla NEET paper upload karo', '/super-admin/exam/neet-ug', live > 0),
            item('fix', f'{held} upload mein sawaal theek karne hain' if held else 'Koi upload fix ke liye nahi ruka', '/super-admin/fix', held == 0),
            item('key', f'{no_key} paper mein answer key adhoori hai' if no_key else 'Har paper ki answer key poori hai', '/super-admin/content-check', no_key == 0),
            item('check', f'{failing} paper content check mein fail hain' if failing else 'Content check: koi paper fail nahi', '/super-admin/content-check', failing == 0),
            item('series', f'Series ke {len(days)} din mein se {filled} din ka paper laga hai' if days else 'Series ki dates set nahi hain', '/super-admin/exam/neet-ug', bool(days) and filled >= len(days)),
            item('choice', 'Student Choice ke liye kam sawaal: ' + ', '.join(short) if short else 'Student Choice ke liye sawaal kaafi hain', '/super-admin/choice', not short),
            item('witcircle', 'Witcircle key set hai' if wc else 'Witcircle key set nahi hai', '/super-admin/witcircle', wc),
            item('witcard', 'Wit Card key set hai' if card else 'Wit Card key set nahi hai', '/super-admin/witcircle', card),
            item('handbook', 'Handbook padho: upload se regrade tak har kadam', '/super-admin/handbook', False)]
    return {'items': rows, 'todo': sum(not r['done'] for r in rows)}


@router.get('/search')
async def search(q: str = Query('', max_length=40), u=Depends(owner)):
    q = q.strip()
    if len(q) < 2:
        return {'papers': [], 'students': []}
    rx = {'$regex': re.escape(q), '$options': 'i'}
    papers = []
    async for s in sets.find({'$or': [{'id': q}, {'title': rx}, {'display_title': rx}], 'status': {'$in': ['draft', 'published']}},
                             {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'status': 1, 'exam': 1, 'catalog_section_id': 1}).limit(10):
        go = f"/super-admin/exam/{(s.get('catalog_section_id') or 'neet-ug:').split(':')[0]}/{s['catalog_section_id']}" if s.get('catalog_section_id') else f"/super-admin/key/{s['id']}"
        papers.append({'id': s['id'], 'title': s.get('display_title') or s.get('title'), 'state': s.get('status'), 'go': go})
    async for m in db.tejas_book_mocks.find({'$or': [{'_id': q}, {'label': rx}], 'archived': {'$ne': True}, 'set_id': None}, {'_id': 1, 'label': 1, 'book_id': 1, 'state': 1}).limit(10):
        papers.append({'id': m['_id'], 'title': m.get('label'), 'state': m.get('state'), 'go': f"/super-admin/fix/{m['book_id']}/{m['_id']}"})
    digits = re.sub(r'\D', '', q)
    who = [{'display_name': rx}, {'name': rx}] + ([{'phone': {'$regex': re.escape(digits) + '$'}}] if len(digits) >= 4 and len(digits) == len(q.replace(' ', '').lstrip('+')) else [])
    students = []
    async for p in db.tejas_phone_profiles.find({'$or': who, 'deleted_at': None}, {'_id': 0, 'id': 1, 'phone': 1, 'display_name': 1, 'name': 1}).limit(10):
        last = re.sub(r'\D', '', p.get('phone') or '')[-4:]
        students.append({'id': p.get('id'), 'name': p.get('display_name') or p.get('name') or 'Student', 'phone': masked(p.get('phone')), 'go': f'/super-admin/students?q={last}'})
    return {'papers': papers[:15], 'students': students}


@router.get('/handbook')
async def handbook(u=Depends(owner)):
    out = []
    for f in sorted(HANDBOOK.glob('*.md')):
        text = f.read_text(encoding='utf-8')
        title = next((ln.lstrip('# ').strip() for ln in text.splitlines() if ln.startswith('#')), f.stem)
        out.append({'id': f.stem, 'title': title, 'text': text})
    return {'sections': out}
