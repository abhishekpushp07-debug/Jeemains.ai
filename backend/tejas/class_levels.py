"""Class 11 / 12 of each JEE Main chapter-wise test (charan 5): by the app's list (chapter_name.CLASS), the owner may change one chapter
in Super Admin › Level aur Tags. Kept in its own collection: the test itself is never written."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path

from . import chapter_name as CN
from .auth import owner
from .db import audit, db, now, sets
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/levels', tags=['Level aur Tags'])
chosen = db.tejas_chapter_class
_OWN = 'owner_only_chapter_class_label_own_collection'
CONTRACTS = {'class_levels.listing': (_OWN, 'normal', 'read'), 'class_levels.change': (_OWN, 'control', 'audited_upsert'),
             'class_levels.home_listing': (_OWN, 'normal', 'read'), 'class_levels.home_change': (_OWN, 'control', 'audited_upsert')}
from .exam_profile import key as _home_key, slug as _home_slug
LIVE = {'exam': _home_key(), 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$nin': ['choice', 'misfire', 'pyq']}, 'series_id': {'$exists': False},
        '$or': [{'chapter_book_id': {'$exists': True, '$nin': [None, '']}}, {'test_kind': 'chapter'}]}


class ClassChange(Payload):
    class_level: Literal[11, 12] | None


MODELS = {'class_levels.change': ClassChange, 'class_levels.home_change': ClassChange}


async def for_sets(rows):
    """{test id: 11 | 12 | None}: the owner's choice, else the app's list."""
    own = {c['_id']: c.get('class_level') async for c in chosen.find({'_id': {'$in': [s['id'] for s in rows]}}, {'class_level': 1})}
    return {s['id']: own[s['id']] if s['id'] in own else CN.default_class(s) for s in rows}


def _home(slug):
    if slug != _home_slug():
        raise HTTPException(404, f'Level aur Tags abhi sirf {_home_key()} ke liye hai.')


@router.get('/jee-main/classes')
async def listing(u=Depends(owner)):
    _home('jee-main')   # the JeeLive path: refused on NeetLive whatever the route order
    return await _listing()


async def _listing():
    rows = await sets.find(LIVE, {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'chapter_subject': 1, 'chapter_number': 1, 'chapter_mix': 1}).sort([('chapter_subject', 1), ('chapter_number', 1)]).limit(500).to_list(500)
    own = {c['_id'] async for c in chosen.find({'_id': {'$in': [s['id'] for s in rows]}}, {'_id': 1})}
    level = await for_sets(rows)
    from .syllabus import chapters
    named = {(c['subject'], c['number']): c['name'] for c in chapters()}
    subj = {s: i for i, s in enumerate(c['subject'] for c in chapters())}
    rows.sort(key=lambda s: (subj.get(s.get('chapter_subject'), 99), s.get('chapter_subject') or '', s.get('chapter_number') or 0))
    return {'items': [{'id': s['id'], 'title': CN.plain(s.get('display_title') or s.get('title')), 'subject': s.get('chapter_subject') or '', 'number': s.get('chapter_number'),
                       'chapter': named.get((s.get('chapter_subject'), s.get('chapter_number')), ''),
                       'class_level': level[s['id']], 'default': CN.default_class(s), 'changed': s['id'] in own} for s in rows]}


@router.put('/jee-main/classes/{set_id}')
async def change(body: ClassChange, set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$'), u=Depends(owner)):
    _home('jee-main')
    return await _change(body, set_id, u)


async def _change(body, set_id, u):
    s = await sets.find_one({**LIVE, 'id': set_id}, {'_id': 0, 'id': 1, 'chapter_subject': 1, 'chapter_number': 1, 'chapter_mix': 1})
    if not s:
        raise HTTPException(404, 'Yeh chapter-wise test nahi mila. List refresh kijiye.')
    await chosen.update_one({'_id': set_id}, {'$set': {'class_level': body.class_level, 'at': now(), 'by': u['id']}}, upsert=True)
    await audit(u['id'], f'Chapter class: {body.class_level or "khaali"}', set_id, 'Sirf Class 11 / 12 ka label. Test, attempt aur score nahi badalte.')
    return {'id': set_id, 'class_level': body.class_level, 'default': CN.default_class(s), 'changed': True}


@router.get('/{slug}/classes')
async def home_listing(slug: str, u=Depends(owner)):
    _home(slug)
    return await _listing()


@router.put('/{slug}/classes/{set_id}')
async def home_change(body: ClassChange, slug: str, set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$'), u=Depends(owner)):
    _home(slug)
    return await _change(body, set_id, u)
