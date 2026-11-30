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
CONTRACTS = {'class_levels.listing': (_OWN, 'normal', 'read'), 'class_levels.change': (_OWN, 'control', 'audited_upsert')}
LIVE = {'exam': 'JEE Main', 'status': 'published', 'archived': {'$ne': True}, 'test_kind': {'$nin': ['choice', 'misfire', 'pyq']}, 'series_id': {'$exists': False},
        '$or': [{'chapter_book_id': {'$exists': True, '$nin': [None, '']}}, {'test_kind': 'chapter'}]}


class ClassChange(Payload):
    class_level: Literal[11, 12] | None


MODELS = {'class_levels.change': ClassChange}


async def for_sets(rows):
    """{test id: 11 | 12 | None}: the owner's choice, else the app's list."""
    own = {c['_id']: c.get('class_level') async for c in chosen.find({'_id': {'$in': [s['id'] for s in rows]}}, {'class_level': 1})}
    return {s['id']: own[s['id']] if s['id'] in own else CN.default_class(s) for s in rows}


@router.get('/jee-main/classes')
async def listing(u=Depends(owner)):
    rows = await sets.find(LIVE, {'_id': 0, 'id': 1, 'title': 1, 'display_title': 1, 'chapter_subject': 1, 'chapter_number': 1, 'chapter_mix': 1}).sort([('chapter_subject', 1), ('chapter_number', 1)]).limit(500).to_list(500)
    own = {c['_id'] async for c in chosen.find({'_id': {'$in': [s['id'] for s in rows]}}, {'_id': 1})}
    level = await for_sets(rows)
    return {'items': [{'id': s['id'], 'title': CN.plain(s.get('display_title') or s.get('title')), 'subject': s.get('chapter_subject') or '', 'number': s.get('chapter_number'),
                       'class_level': level[s['id']], 'default': CN.default_class(s), 'changed': s['id'] in own} for s in rows]}


@router.put('/jee-main/classes/{set_id}')
async def change(body: ClassChange, set_id: str = Path(pattern=r'^[A-Za-z0-9_-]{3,80}$'), u=Depends(owner)):
    s = await sets.find_one({**LIVE, 'id': set_id}, {'_id': 0, 'id': 1, 'chapter_subject': 1, 'chapter_number': 1, 'chapter_mix': 1})
    if not s:
        raise HTTPException(404, 'Yeh chapter-wise test nahi mila. List refresh kijiye.')
    await chosen.update_one({'_id': set_id}, {'$set': {'class_level': body.class_level, 'at': now(), 'by': u['id']}}, upsert=True)
    await audit(u['id'], f'Chapter class: {body.class_level or "khaali"}', set_id, 'Sirf Class 11 / 12 ka label. Test, attempt aur score nahi badalte.')
    return {'id': set_id, 'class_level': body.class_level, 'default': CN.default_class(s), 'changed': True}
