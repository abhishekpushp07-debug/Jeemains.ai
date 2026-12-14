"""Test pass (owner, 1 Dec): a phone account the owner marked "Test account" and then "Aage ke AITS" may take an upcoming All India day
before its date, as its own private copy ("TEST · ..."). The real paper, its day and window, other students, ranks and class figures stay
exactly as they are: nothing here writes to a real paper; a copy is a new set that only this account's phone can open, practice mode."""
import hashlib

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from pymongo.errors import DuplicateKeyError

from .site import public as site   # the owner's Hinglish text says {site.host()}: here that is the site's public identity (site_url)
from .auth import current, owner
from .canonical import database_now
from .db import attempts, audit, db, now, sets
from .live_series import SERIES_ID, phase, window
from .series_admin import dates, series_cfg

router = APIRouter(prefix='/api', tags=['Test pass'])
profiles = db.tejas_phone_profiles
NOPE = 'Yeh page sirf owner ke test account ke liye hai.'
DAY = Path(pattern=r'^\d{4}-\d{2}-\d{2}$')
# Everything that ties a paper to its day, its window, its audience or a list: never copied.
DROP = {'_id', 'id', 'series_id', 'series_date', 'series_window', 'series_import', 'series_pattern', 'start_at', 'end_at', 'last_start_at',
        'archive_at', 'competition', 'import_id', 'chapter_book_id', 'catalog_section_id', 'catalog_order', 'owner_unlive', 'archived',
        'is_deleted', 'audience', 'allowed_emails', 'allowed_phones', 'picture_wait', 'publish_requested', 'release_at', 'live_enabled',
        'display_title', 'revision', 'created_at', 'updated_at', 'published_at', 'book_import_id', 'book_mock_id'}
_OWN, _PASS = 'owner_only_test_pass_mark', 'own_test_pass_account_only_private_copies'
CONTRACTS = {'test_pass.mark': (_OWN, 'control', 'idempotent_set_audited'), 'test_pass.unmark': (_OWN, 'control', 'idempotent_unset_audited'),
             'test_pass.days': (_PASS, 'normal', 'read'), 'test_pass.make_copy': (_PASS, 'control', 'same_day_same_revision_same_copy')}
MODELS = {}


async def holder(u):
    """The signed-in phone account while the owner keeps both marks on it (read fresh on every call). Anyone else gets 404."""
    if u.get('access_type') != 'unverified_phone' or not u.get('phone'):
        raise HTTPException(404, NOPE)
    p = await profiles.find_one({'id': u['id'], 'phone': u['phone'], 'test_account': True, 'test_pass': True, 'deleted_at': None,
                                 'blocked_at': None}, {'_id': 0, 'id': 1, 'phone': 1})
    if not p:
        raise HTTPException(404, NOPE)
    return p


async def still_holds(s, u):
    """A copy opens only for the account it was made for, and only while the owner keeps both marks on it."""
    return bool(u and u.get('id') == s['test_pass']['user_id'] and await profiles.find_one(
        {'id': u['id'], 'test_account': True, 'test_pass': True, 'deleted_at': None, 'blocked_at': None}, {'_id': 1}))


def copy_id(user_id, s):
    return 'testpass-' + hashlib.sha256(f"{user_id}:{s['id']}:{s.get('revision', 0)}".encode()).hexdigest()[:24]


async def day_papers(cfg):
    q = {'series_id': cfg['id'], 'series_date': {'$exists': True}, 'archived': {'$ne': True}}
    fields = {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'series_date': 1, 'series_window': 1, 'status': 1, 'revision': 1, 'owner_unlive': 1}
    return {s['series_date']: s async for s in sets.find(q, fields)}


async def my_copies(user_id):
    rows = [c async for c in sets.find({'test_pass.user_id': user_id}, {'_id': 0, 'id': 1, 'test_pass': 1})]
    last = {}
    async for a in attempts.find({'user_id': user_id, 'set_id': {'$in': [c['id'] for c in rows]}},
                                 {'_id': 0, 'id': 1, 'set_id': 1, 'status': 1, 'summary': 1, 'deadline': 1}).sort('started_at', -1):
        last.setdefault(a['set_id'], a)
    return {c['id']: {**c, 'attempt': last.get(c['id'])} for c in rows}


def attempt_view(a):
    if not a:
        return None
    sm = a.get('summary') or {}
    return {'id': a['id'], 'status': a['status'], 'deadline': a.get('deadline'), 'score': sm.get('score'), 'maximum': sm.get('maximum')}


@router.get('/test-pass/aits')
async def days(response: Response, u=Depends(current)):
    """Every All India day with its paper; a day not yet opened can be taken as this account's private copy."""
    response.headers['Cache-Control'] = 'private, no-store'
    p = await holder(u)
    cfg, t = await series_cfg(SERIES_ID), await database_now()
    papers, mine = await day_papers(cfg), await my_copies(p['id'])
    out = []
    for i, day in enumerate(dates(cfg)):
        s = papers.get(day)
        w = (s or {}).get('series_window') or window(day, cfg)
        ready = bool(s and s['status'] == 'published' and not s.get('owner_unlive'))
        copy = mine.get(copy_id(p['id'], s)) if s else None
        older = [c for c in mine.values() if s and c['test_pass']['source_id'] == s['id'] and c['id'] != (copy or {}).get('id')]
        a = (copy or {}).get('attempt') or next((c['attempt'] for c in older if c['attempt']), None)
        out.append({'day': i + 1, 'date': day, 'state': phase(day, t, w), 'opens_at': w['opens_at'], 'ready': ready,
                    'title': (s.get('display_title') or s['title']) if s else f"{cfg['title']} · Test {i + 1:02d}",
                    'copy_id': copy['id'] if copy else None, 'attempt': attempt_view(a)})
    return {'series': cfg['title'], 'server_now': t, 'days': out}


@router.post('/test-pass/aits/{day}')
async def make_copy(response: Response, day: str = DAY, u=Depends(current)):
    """This account's private copy of an upcoming day's paper (the same copy again while the paper is unchanged)."""
    response.headers['Cache-Control'] = 'private, no-store'
    p = await holder(u)
    cfg, t = await series_cfg(SERIES_ID), await database_now()
    if day not in dates(cfg):
        raise HTTPException(404, 'Yeh din All India series mein nahi hai.')
    s = await sets.find_one({'series_id': cfg['id'], 'series_date': day, 'archived': {'$ne': True}}, {'_id': 0})
    if not s or s['status'] != 'published' or s.get('owner_unlive'):
        raise HTTPException(409, 'Is din ka paper abhi taiyaar nahi hai.')
    if phase(day, t, s.get('series_window') or window(day, cfg)) != 'upcoming':
        raise HTTPException(409, 'Yeh din khul chuka hai: asli paper series page se dijiye.')
    cid = copy_id(p['id'], s)
    if not await sets.find_one({'id': cid}, {'_id': 1}):
        doc = {k: v for k, v in s.items() if k not in DROP}
        doc.update(id=cid, title='TEST · ' + (s.get('display_title') or s['title']), status='published', audience='restricted', allowed_phones=[p['phone']],
                   allowed_emails=[], qa_only=True, revision=1, created_at=now(),
                   test_pass={'user_id': p['id'], 'source_id': s['id'], 'source_revision': s.get('revision', 0), 'date': day, 'made_at': now()})
        try:
            await sets.insert_one(doc)
            await audit(p['id'], 'test_pass_copy_made', cid, f"{s['id']} revision {s.get('revision', 0)} · {day}")
        except DuplicateKeyError:
            pass
    return {'set_id': cid, 'date': day}


async def _mark(id, on, u):
    if on:
        done = await profiles.update_one({'id': id, 'test_account': True, 'test_pass': {'$ne': True}},
                                         {'$set': {'test_pass': True, 'test_pass_at': now(), 'test_pass_by': u['id']}})
        if not done.matched_count:
            p = await profiles.find_one({'id': id}, {'_id': 0, 'id': 1, 'test_account': 1})
            if not p:
                raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
            if not p.get('test_account'):
                raise HTTPException(409, 'Pehle "Test account lagao" dabaiye.')
    else:
        done = await profiles.update_one({'id': id, 'test_pass': True}, {'$unset': {'test_pass': '', 'test_pass_at': '', 'test_pass_by': ''}})
        if not done.matched_count and not await profiles.find_one({'id': id}, {'_id': 1}):
            raise HTTPException(404, 'Yeh student nahi mila. List refresh karke dobara dekhiye.')
    if done.modified_count:
        await audit(u['id'], 'owner_test_pass_' + ('on' if on else 'off'), id)


@router.post('/admin/students/{id}/test-pass')
async def mark(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _mark(id, True, u)
    return {'ok': True, 'test_pass': True, 'message': f'Aage ke AITS laga. Yeh account {site.host()}/test-pass par aane wale din ki private copy de sakta hai; asli paper aur schedule nahi badlega.'}


@router.delete('/admin/students/{id}/test-pass')
async def unmark(id: str, response: Response, u=Depends(owner)):
    response.headers['Cache-Control'] = 'private, no-store'
    await _mark(id, False, u)
    return {'ok': True, 'test_pass': False, 'message': 'Aage ke AITS hataya. Yeh account ab aage ke AITS ki copy na bana sakega, na khol sakega. Pehle diye attempt record mein rahenge.'}
