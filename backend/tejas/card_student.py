"""Phase 2 · "AI wale level aur tags students ko": the one gate every student-facing use of a card goes through. A field the AI filled (its
source "ai:...", or a level worked out by the formula from at least one AI score) reaches students only while the owner's switch is On
(Off at first). The owner's and sheet values are not held here: they follow today's switches of each section."""
import time

from fastapi import APIRouter, Depends

from . import exam_pack as EP
from .auth import owner
from .db import audit as log_audit
from .db import db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/matched', tags=['Card for students'])
FLAGS = db.tejas_site_flags
KEY = 'card_ai_students'
CONTRACTS = {'card_student.owner_view': ('owner_only_matched_yaad', 'normal', 'read'),
             'card_student.owner_switch': ('owner_only_matched_yaad', 'control', 'idempotent_set_audited')}
PARTS = ('chapter', 'topic', 'subtopic')
_cache = {}


class Switch(Payload):
    on: bool


MODELS = {'card_student.owner_switch': Switch}


def ai(src):
    return str(src or '').startswith('ai:')


def _level_ai(card, pack):
    lv = card.get('level') or {}
    if lv.get('from') != 'formula':
        return ai(lv.get('from'))
    where = (card.get('scores') or {}).get('from') or {}
    return any(ai(where.get(f)) for f in pack.inputs)


def view(card, on, pack=None):
    """What a student may see of one card's fields: {chapter, topic, subtopic, tags, level}; an AI-filled one is None while the switch is Off."""
    pack = pack or EP.load((card or {}).get('exam') or 'jee-main')
    card = card or {}
    path = card.get('path') or {}
    value, src = path.get('value') or {}, path.get('from') or {}
    out = {p: (value.get(p) or None) if on or not ai(src.get(p)) else None for p in PARTS}
    tags = card.get('tags') or {}
    out['tags'] = tags.get('value') if tags and (on or not ai(tags.get('from'))) else None
    lv = card.get('level') or {}
    out['level'] = lv.get('value') if lv and (on or not _level_ai(card, pack)) else None
    return out


async def on():
    hit = _cache.get('on')
    if hit and hit[0] > time.monotonic():
        return hit[1]
    value = bool(((await FLAGS.find_one({'_id': KEY}, {'on': 1})) or {}).get('on'))
    _cache['on'] = (time.monotonic() + 5, value)
    return value


async def counts():
    """How many cards have an AI-filled level, chapter or tags today (what the switch would let through)."""
    n = {'level': 0, 'path': 0, 'tags': 0, 'cards': 0}
    pack = EP.load('jee-main')
    async for c in db.tejas_yaad_cards.find({'gone': {'$ne': True}, 'card': {'$ne': None}}, {'card': 1}):
        card = c.get('card') or {}
        n['cards'] += 1
        n['level'] += bool(card.get('level')) and _level_ai(card, pack)
        n['path'] += any(ai(s) for s in ((card.get('path') or {}).get('from') or {}).values())
        n['tags'] += ai((card.get('tags') or {}).get('from'))
    return n


@router.get('/card-ai-students')
async def owner_view(u=Depends(owner)):
    d = await FLAGS.find_one({'_id': KEY}) or {}
    return {'on': bool(d.get('on')), 'at': d.get('at'), 'ai_filled': await counts(),
            'note': 'Aapki sheet aur aapke edit wale level aur tags is switch se nahi rukte; woh har section ke aaj ke switches se chalte hain.'}


@router.put('/card-ai-students')
async def owner_switch(body: Switch, u=Depends(owner)):
    await FLAGS.update_one({'_id': KEY}, {'$set': {'on': body.on, 'at': now(), 'by': u['id']}}, upsert=True)
    _cache.clear()
    await log_audit(u['id'], 'Card AI fields to students', KEY, 'on' if body.on else 'off')
    return {'on': body.on, 'message': 'On: AI ke bhare level aur tags students tak ja sakte hain.' if body.on else 'Off: AI ke bhare level aur tags students tak nahi jaate.'}
