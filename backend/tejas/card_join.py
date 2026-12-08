"""Matched Phase 3 · "Ek sawaal, do bhasha": the owner joins two cards that are one question (its Hindi and its English copy, or the same
question written twice) into one card. The joined card keeps everything it had (text, reading, fields, history) and is never deleted; its
places move to the card it joined and stay there on every later "Card banao" (yaad_sync.joined). "Alag karo" undoes it. Owner only;
nothing here reaches students by itself (the card's places do, through today's switches)."""
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import Field
from pymongo.errors import DuplicateKeyError

from . import yaad_fill as YF
from . import yaad_sync as YS
from .auth import owner
from .db import audit, db, now
from .request_contracts import Payload

router = APIRouter(prefix='/api/admin/matched', tags=['Matched card join'])
cards = db.tejas_yaad_cards
JOINS = db.tejas_yaad_joins
YID = r'^Y[0-9a-f]{20}$'
KINDS = {'language': 'Doosri bhasha', 'same': 'Wahi sawaal'}
_OWN = 'owner_only_matched_yaad'
CONTRACTS = {'card_join.joins_view': (_OWN, 'normal', 'read'),
             'card_join.join_route': (_OWN, 'control', 'compare_and_set_audited'),
             'card_join.unjoin_route': (_OWN, 'control', 'compare_and_set_audited')}
ACTIVE = {'undone': {'$ne': True}}
_P = {'subject': 1, 'type': 1, 'answer': 1, 'gone': 1, 'exam': 1}


class JoinIn(Payload):
    other: str = Field(pattern=YID)
    kind: Literal['language', 'same']


class UnjoinIn(Payload):
    other: str = Field(pattern=YID)


MODELS = {'card_join.join_route': JoinIn, 'card_join.unjoin_route': UnjoinIn}


def _short(text):
    return ' '.join(str(text or '').split())[:240]


def why_not(a, b, has_pairs):
    """Why card b may not join card a (None: it may)."""
    if a['_id'] == b['_id']:
        return 'Card khud se nahi jud sakta.'
    if (a.get('exam') or 'jee-main') != (b.get('exam') or 'jee-main'):
        return 'Doosre exam ka card nahi jud sakta.'
    if a.get('subject') != b.get('subject'):
        return 'Dono ka subject alag hai.'
    if a.get('type') != b.get('type'):
        return 'Dono ke sawaal ka prakaar alag hai (MCQ / Numerical).'
    if sorted(a.get('answer') or []) != sorted(b.get('answer') or []):
        return 'Dono ka answer alag hai: ye ek sawaal nahi lagta.'
    if a.get('gone') or b.get('gone'):
        return 'Ek card ab kisi section mein nahi hai.'
    if has_pairs:
        return 'Us card ke match pehle se bane hain; use is card mein nahi joda ja sakta.'
    return None


async def view(yid):
    into = await JOINS.find_one({'_id': yid, **ACTIVE})
    copies = [j async for j in JOINS.find({'into': yid, **ACTIVE}).sort('at', 1)]
    ids = [j['_id'] for j in copies] + ([into['into']] if into else [])
    text = {c['_id']: c.get('text') async for c in cards.find({'_id': {'$in': ids}}, {'text': 1})}

    def one(j, cid):
        return {'id': cid, 'kind': j['kind'], 'name': KINDS[j['kind']], 'at': j.get('at'), 'text': _short(text.get(cid))}
    return {'id': yid, 'into': one(into, into['into']) if into else None, 'copies': [one(j, j['_id']) for j in copies], 'kinds': KINDS}


async def _refresh(*ids):
    await YS.sync()
    await YF.fill(ids=list(ids))


async def join(yid, other, kind, actor):
    a, b = await cards.find_one({'_id': yid}, _P), await cards.find_one({'_id': other}, _P)
    if not a or not b:
        raise HTTPException(404, 'Card nahi mila.')
    if await JOINS.find_one({'_id': yid, **ACTIVE}):
        raise HTTPException(409, 'Ye card khud kisi aur card mein juda hai. Wahan jodiye.')
    if await JOINS.find_one({'into': other, **ACTIVE}):
        raise HTTPException(409, 'Us card mein pehle se copies judi hain. Ise usi mein jodiye.')
    why = why_not(a, b, await db.tejas_bank_pairs.count_documents({'card': other}, limit=1))
    if why:
        raise HTTPException(409, why)
    try:   # one active join per card: a second "Jodo" of the same card at the same moment is refused, never written over
        await JOINS.update_one({'_id': other, 'undone': True}, {'$set': {'into': yid, 'kind': kind, 'by': actor, 'at': now(), 'undone': False},
                                                               '$unset': {'undone_at': 1, 'undone_by': 1}}, upsert=True)
    except DuplicateKeyError:
        raise HTTPException(409, 'Wo card pehle se kisi card mein juda hai.') from None
    await _refresh(yid, other)
    await audit(actor, 'Matched card joined', yid, f'{other} ({kind})')
    return {**await view(yid), 'message': f'Jud gaya: {other} ab {yid} ki {KINDS[kind].lower()} hai. "Alag karo" se wapas.'}


async def unjoin(yid, other, actor):
    r = await JOINS.update_one({'_id': other, 'into': yid, **ACTIVE}, {'$set': {'undone': True, 'undone_at': now(), 'undone_by': actor}})
    if not r.modified_count:
        raise HTTPException(404, 'Ye jod nahi mila.')
    await _refresh(yid, other)
    await audit(actor, 'Matched card unjoined', yid, other)
    return {**await view(yid), 'message': f'Alag ho gaya: {other} phir apna card hai.'}


@router.get('/yaad/cards/{yid}/joins')
async def joins_view(yid: str = Path(pattern=YID), u=Depends(owner)):
    return await view(yid)


@router.post('/yaad/cards/{yid}/join')
async def join_route(body: JoinIn, yid: str = Path(pattern=YID), u=Depends(owner)):
    return await join(yid, body.other, body.kind, u['id'])


@router.post('/yaad/cards/{yid}/unjoin')
async def unjoin_route(body: UnjoinIn, yid: str = Path(pattern=YID), u=Depends(owner)):
    return await unjoin(yid, body.other, u['id'])
